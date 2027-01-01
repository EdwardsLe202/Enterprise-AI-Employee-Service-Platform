"""Resolve editorial annotations against private, pinned handbook passages."""

import hashlib
import re
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations, pairwise

from scripts.documents import collect, guides, prepare, research

PUBLISHERS = {"C": "clef", "G": "gitlab"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def rows(text, size):
    for n, line in enumerate(text.splitlines(), 1):
        fields = line.split("|")
        if len(fields) != size or any(not f.strip() or f != f.strip() for f in fields):
            raise ValueError(f"Malformed annotation at line {n}")
        yield fields


def inventory(catalog, annotations):
    sources = {s["id"]: s for s in catalog}
    remaining = {(f.source, f.path): f for f in collect.selection(catalog)}
    entries = {}
    for alias, topic, path, reason in rows(annotations, 4):
        if (
            not re.fullmatch("[CG][0-9]{2}", alias)
            or alias in entries
            or topic not in guides.TOPICS
        ):
            raise ValueError(f"Invalid file alias or topic {alias}")
        key = PUBLISHERS[alias[0]]
        item = remaining.pop((key, path), None)
        source = sources[key]
        required = "adapt" if key == "clef" else "adapt_with_attribution_and_sharealike"
        if not item or required not in source["permitted_uses"]:
            raise ValueError(f"Missing reviewed file or adaptation permission for {alias}")
        entries[alias] = {
            "source_id": key,
            "publisher": source["publisher"],
            "path": path,
            "revision": item.revision,
            "sha256": item.digest,
            "url": item.url,
            "license": source["license"],
            "license_url": source["license_url"],
            "attribution": source["attribution"],
            "topic": guides.TOPICS[topic],
            "exclusion": None if reason == "-" else reason,
        }
    if remaining:
        raise ValueError("Unreviewed source files")
    return entries


def locate(locator, sources, texts):
    match = re.fullmatch(r"([CG]\d{2}):(\d+)(?:-(\d+))?", locator)
    if not match or match[1] not in sources or sources[match[1]]["exclusion"]:
        raise ValueError(f"Unknown or excluded passage {locator}")
    alias = match[1]
    first, last = int(match[2]), int(match[3] or match[2])
    lines = texts.get(sources[alias]["url"])
    if not lines:
        raise ValueError(f"Missing source for {locator}")
    if not 1 <= first <= last <= len(lines):
        raise ValueError(f"Out of range {locator}")
    headings = {}
    for line in lines[:first]:
        if title := re.match(r"^title:\s*(.*)", line):
            headings[0] = title[1].strip('"')
        if h := re.match(r"^(#{1,6})\s*(.+)", line):
            level = len(h[1])
            headings = {k: v for k, v in headings.items() if k < level}
            headings[level] = re.sub(r"<[^>]+>", "", h[2]).strip()
    if not headings:
        raise ValueError(f"Missing source heading {locator}")
    fragment = "\n".join(lines[first - 1 : last])
    cleaned = research.normalize(fragment, "Passage")
    return {
        "file_id": alias,
        "line_start": first,
        "line_end": last,
        "heading_path": list(headings.values()),
        "passage_sha256": digest(fragment.encode()),
        "original_meaning": cleaned.removeprefix("# Passage\n\n").strip(),
    }


@dataclass(frozen=True)
class Rule:
    code: str
    revision: int
    clause: str
    subject: str
    locators: tuple[str, ...]
    statement: str
    question: str

    @property
    def key(self):
        return f"{self.code}/{self.revision}/{self.clause}"


def annotations(text):
    policies, rules = {}, {}
    code = None
    for line in text.splitlines():
        if line.startswith("@"):
            label, version, title, decision = next(rows(line, 4))
            code = label[1:]
            topic = code.split("-")[0]
            if (
                not re.fullmatch(r"[A-Z]+-9\d\d", code)
                or code in policies
                or topic not in guides.TOPICS
                or topic == "FAQ"
                or int(version) < 1
                or re.search(r"[<>#\[\]]", title)
                or collect.EXCLUDE.search(title)
            ):
                raise ValueError(f"Invalid draft {code}")
            policies[code] = {
                "title": title,
                "topic": guides.TOPICS[topic],
                "revision": int(version),
                "adaptation": decision,
            }
            continue
        if not code or not line:
            raise ValueError("Expected a policy header and clauses")
        clause, ref, subject, statement, question = next(rows(line, 5))
        rule = Rule(
            code,
            policies[code]["revision"],
            clause,
            subject,
            tuple(ref.split(",")),
            statement,
            question,
        )
        if (
            not re.fullmatch(r"C[1-9]\d*", clause)
            or rule.key in rules
            or not question.endswith("?")
            or len(prepare.tokens(statement)) < 6
            or re.search(r"[<>#\[\]]", statement + question)
            or collect.EXCLUDE.search(statement + question)
        ):
            raise ValueError(f"Invalid clause or question {rule.key}")
        rules[rule.key] = rule
    if not rules or {r.code for r in rules.values()} != policies.keys():
        raise ValueError("Missing policy body")
    return policies, rules


def reconcile(rules, comparisons):
    """The first dataset has a single shared scope. Every same-subject pair overlaps."""
    groups = defaultdict(list)
    for rule in rules.values():
        groups[rule.subject].append(rule.key)
    pending = {
        (subject, a, b)
        for subject, keys in groups.items()
        for a, b in combinations(sorted(keys), 2)
    }
    held, decisions = set(), []
    for subject, a, b, action, reason in rows(comparisons, 5):
        key = (subject, *sorted((a, b)))
        if key not in pending or action not in ("hold", "distinct"):
            raise ValueError(f"Invalid or stale review for {subject}")
        pending.remove(key)
        if action == "hold":
            held.update([a, b])
        decisions.append(
            {"subject": subject, "affected": [a, b], "action": action, "reason": reason}
        )
    if pending:
        raise ValueError(f"Unreviewed conflict {sorted(pending)}")
    return held, decisions


def check_duplicates(rules):
    pairs, questions = {}, set()
    for rule in rules:
        words = prepare.tokens(rule.question)
        if words in questions:
            raise ValueError(f"Repeated FAQ {rule.key}")
        questions.add(words)
        tokens = prepare.tokens(rule.statement)
        features = set(pairwise(tokens))
        for key, previous in pairs.items():
            if prepare.similarity(features, previous) >= prepare.THRESHOLD:
                raise ValueError(f"Review similar clauses {key} and {rule.key}")
        pairs[rule.key] = features
