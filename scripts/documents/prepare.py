"""Build deterministic draft policy bundles for fixtures or full-scale experiments."""

import argparse
import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from itertools import pairwise

from scripts.documents import collect, guides, research

FIXTURES = collect.CATALOG.parent
FULL = collect.OUTPUT / "prepared"
THRESHOLD = 0.55


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()


def tokens(text):
    return tuple(re.findall(r"\w+", text.casefold()))


def similarity(a, b):
    return 2 * len(a & b) / (len(a) + len(b))


def references(catalog):
    sources = {s["id"]: s for s in catalog}
    return {
        f"{item.source}:{item.path}": {
            "source_id": item.source,
            "url": item.url,
            "revision": item.revision,
            "sha256": item.digest,
            "license": sources[item.source]["license"],
            "license_url": sources[item.source]["license_url"],
            "attribution": sources[item.source]["attribution"],
        }
        for item in collect.selection(catalog)
    }


def validate(entries, refs):
    """Reject ambiguous inputs before writing any files or counting distinct titles."""
    identities = set()
    titles = {}
    periods = defaultdict(list)
    digests = set()
    answers = {}
    features = {}
    near = []
    for row, text in entries:
        company, code, version = row["company_code"], row["code"], row["revision"]
        key = (company, code, version)
        if key in identities:
            raise ValueError(f"Repeated revision {key}")
        identities.add(key)
        if "research_ref" in row and row["research_ref"] not in refs:
            raise ValueError(f"Unverified reference for {key}")
        if not row["audiences"] or company not in ("COMPANY_A", "COMPANY_B"):
            raise ValueError(f"Missing scope for {key}")
        start = date.fromisoformat(row["valid_from_date"])
        end = date.fromisoformat(row["valid_to_date"]) if row["valid_to_date"] else date.max
        if end <= start:
            raise ValueError(f"Empty date range for {key}")
        for pair in row["audiences"]:
            city, role = pair["office_code"], pair["audience_code"]
            if city not in guides.OFFICES[company[-1]] or role not in ("EMPLOYEE", "INVITEE"):
                raise ValueError(f"Unknown scope for {key}")
            windows = periods[(company, code, city, role)]
            if any(start < old_end and old_start < end for old_start, old_end in windows):
                raise ValueError(f"Overlapping dates for {key}")
            windows.append((start, end))

        # Draft templates allow plain text only. Source URLs live in the reference map.
        main, separator, note = text.partition("\n## Lưu ý\n")
        if not main.startswith(f"# {row['title']}\n") or not re.search(
            r"^## \S", main, re.MULTILINE
        ):
            raise ValueError(f"Missing heading for {key}")
        if re.search(
            r"https?://|[<>\[]", text.replace("\n> Dữ liệu giả lập", "\n")
        ) or collect.EXCLUDE.search(text):
            raise ValueError(f"Unexpected link, markup or contact for {key}")
        title = tokens(row["title"])
        if not title or titles.setdefault((company, title), code) != code:
            raise ValueError(f"Conflicting title for {key}")
        digest = hashlib.sha256(text.encode()).hexdigest()
        if digest in digests:
            raise ValueError(f"Duplicate content for {key}")
        digests.add(digest)
        # Ignore the synthetic banner, headings and shared follow-up for comparison.
        body = " ".join(line for line in main.splitlines() if not line.startswith(("#", ">")))
        words = tokens(body)
        if len(words) < 6 or not separator or not note.strip():
            raise ValueError(f"Empty or incomplete guidance for {key}")
        if words in answers:
            raise ValueError(f"Repeated instructions for {key} and {answers[words]}")
        answers[words] = key
        pairs = set(pairwise(words))
        for other, previous in features.items():
            if other[:2] == key[:2]:
                continue
            score = similarity(pairs, previous)
            if score >= THRESHOLD:
                near.append({"left": other, "right": key, "score": round(score, 3)})
        features[key] = pairs
    return near


def build(entries, catalog, folder, root, *, check=False):
    refs = references(catalog)
    entries = [(row.copy(), unicodedata.normalize("NFC", text)) for row, text in entries]
    near = validate(entries, refs)
    if near:
        raise ValueError(f"Review near-duplicate instructions before export: {near}")
    docs = []
    files = {}
    used = set()
    for row, text in entries:
        if "research_ref" in row:
            used.add(row["research_ref"])
        path = f"{folder}/{row['company_code']}/{row['code']}-v{row['revision']}.md"
        data = text.encode()
        files[path] = data
        docs.append({**row, "file_path": path, "content_digest": hashlib.sha256(data).hexdigest()})
    manifest = {
        "schema_version": 1,
        "sources": {
            "synthetic": {
                "description": "Original Vietnamese sample content for fictional companies."
            }
        },
        "research": {key: refs[key] for key in sorted(used)},
        "documents": docs,
    }
    files["manifest.json"] = encode(manifest)
    unique = {r["code"]: r for r in docs if r["company_code"] == "COMPANY_A"}
    report = {
        "company_a_guides": len(unique),
        "company_a_by_topic": dict(sorted(Counter(r["topic"] for r in unique.values()).items())),
        "company_a_by_kind": dict(Counter(r["kind"] for r in unique.values())),
        "company_a_by_source": dict(Counter(s for r in unique.values() for s in r["source_ids"])),
        "research_by_publisher": dict(Counter(refs[k]["source_id"] for k in sorted(used))),
        "revisions_by_company": dict(Counter(r["company_code"] for r in docs)),
        "exact_duplicates": len(docs) - len({r["content_digest"] for r in docs}),
        "near_duplicate_threshold": THRESHOLD,
        "near_duplicates": near,
        "manifest_sha256": hashlib.sha256(files["manifest.json"]).hexdigest(),
    }
    if folder == "samples" and len(unique) != 20:
        raise ValueError(f"Expected 20 Company A fixtures, found {len(unique)}")
    if folder == "guides" and len(unique) < 500:
        raise ValueError(f"Expected at least 500 Company A guides, found {len(unique)}")
    for name, data in files.items():
        dest = root / name
        if dest.resolve() != dest.absolute():
            raise ValueError("Symlink in output path")
        if check:
            if dest.read_bytes() != data:
                raise ValueError(f"Stale generated file {name}")
        else:
            collect.atomic_write(dest, data)
    return report


def fixtures(check=False):
    catalog = json.loads(collect.CATALOG.read_text(encoding="utf-8"))
    return build(guides.procedures(), catalog, "samples", FIXTURES, check=check)


def full():
    catalog = json.loads(collect.CATALOG.read_text(encoding="utf-8"))
    fixtures(check=True)
    copies = research.prepare_research(catalog, collect.OUTPUT, collect.OUTPUT / "research")
    report = build([*guides.procedures(), *guides.cases()], catalog, "guides", FULL)
    report["research_files"] = len(copies)
    report["gap_to_1000"] = max(0, 1000 - report["company_a_guides"])
    collect.atomic_write(FULL / "validation-report.json", encode(report))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["fixtures", "check", "full"])
    mode = parser.parse_args().mode
    result = full() if mode == "full" else fixtures(check=mode == "check")
    print(encode(result).decode(), end="")
