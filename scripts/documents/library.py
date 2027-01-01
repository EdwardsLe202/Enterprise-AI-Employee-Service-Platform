"""Build or verify the local Company A development library. No database or network."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from scripts.documents import collect, evidence, prepare, research

INPUT = Path(__file__).with_name("content")
SCOPE = {
    "company_code": "COMPANY_A",
    "language": "vi",
    "status": "DRAFT",
    "valid_from_date": "2027-01-01",
    "valid_to_date": None,
    "audiences": [{"office_code": office, "audience_code": "EMPLOYEE"} for office in ("HN", "HCM")],
}
CHANGES = "Chọn lọc, dịch sang tiếng Việt và điều chỉnh cho tình huống giả định tại Công ty A."
GAPS = {
    "hr-and-leave": "Local leave balances, accrual, salaries and pay during leave.",
    "benefits": "Insurance, learning allowances, jurisdiction and eligibility.",
    "office": "Local holiday calendar and building access.",
    "it-support": "Device pickup locations, appointment rules and service targets.",
    "onboarding": "Calendar or business days for opening a new onboarding record.",
    "learning": "How department hours interact with the weekly study limit.",
    "security": "Incident response deadlines beyond immediate reporting.",
    "expenses": "Local travel limits and receipt requirements.",
    "compliance": "Legal applicability and local review of disciplinary procedures.",
    "engineering": "Company-specific approval matrix and deployment permissions.",
    "collaboration": "Required meeting platform and local core hours.",
}


def inputs():
    data = {
        name: (INPUT / f"{name}.psv").read_text(encoding="utf-8")
        for name in ("sources", "clauses", "comparisons")
    }
    data["catalog"] = json.loads(collect.CATALOG.read_text(encoding="utf-8"))
    return data


def fingerprints(data):
    return {
        key: evidence.digest(prepare.encode(value))
        for key, value in {**data, "scope": SCOPE}.items()
    }


def check_review(data):
    expected = dict(evidence.rows((INPUT / "review.psv").read_text(encoding="utf-8"), 2))
    if fingerprints(data) != expected:
        raise ValueError(
            "Inputs changed. Review sources, scope, clauses and FAQ dependencies again."
        )


def provenance(rules, sources, texts):
    records = {}
    used = set()
    for rule in rules.values():
        evidence_rows = [evidence.locate(ref, sources, texts) for ref in rule.locators]
        used.update(r["file_id"] for r in evidence_rows)
        records[rule.key] = {"subject": rule.subject, "passages": evidence_rows}
    if used != {k for k, v in sources.items() if v["exclusion"] is None}:
        raise ValueError("Account for each source with rules or an exclusion reason")
    return records


def notices(aliases, sources):
    licenses = []
    for alias in sorted(aliases):
        src = sources[alias]
        licenses.append(
            f"- [{src['publisher']} · {src['path']}]({src['url']}) · "
            f"[{src['license']}]({src['license_url']})"
        )
    if any(sources[a]["source_id"] == "gitlab" for a in aliases):
        licenses.append("- Bản chuyển thể và phần hỏi đáp dùng giấy phép CC BY-SA 4.0.")
    return "\n".join(licenses)


def render(code, policy, active, records, sources):
    if not active:
        raise ValueError(f"No supported clauses in {code}")
    path = f"guides/COMPANY_A/{code}-v{policy['revision']}.md"
    parts = [
        f"# {policy['title']}",
        f"> Công ty A · Bản nháp dùng thử · {code} · Phiên bản {policy['revision']}",
    ]
    questions, mapping, aliases = [], {}, set()
    for rule in active:
        mapping[rule.clause] = rule.key
        parts.append(f"## Điều {rule.clause[1:]}\n\n{rule.statement}")
        files = sorted({r["file_id"] for r in records[rule.key]["passages"]})
        aliases.update(files)
        questions.append(
            {
                **SCOPE,
                "id": f"FAQ/{rule.key}",
                "question": rule.question,
                "answer": rule.statement,
                "file_ids": files,
                "supports": [{"code": code, "revision": rule.revision, "clause": rule.clause}],
            }
        )
    parts.extend(["---", "### Nguồn và giấy phép", CHANGES, notices(aliases, sources)])
    raw = ("\n\n".join(parts) + "\n").encode()
    doc = {
        **SCOPE,
        "code": code,
        "title": policy["title"],
        "topic": policy["topic"],
        "revision": policy["revision"],
        "file_path": path,
        "content_digest": evidence.digest(raw),
        "source_ids": sorted({sources[k]["source_id"] for k in aliases}),
        "file_ids": sorted(aliases),
        "clauses": mapping,
    }
    return doc, raw, questions


def statistics(sources, rules, records, policies, decisions, held):
    groups = {"by_publisher": defaultdict(Counter), "by_topic": defaultdict(Counter)}
    publishers = groups["by_publisher"]
    topics = groups["by_topic"]
    for src in sources.values():
        for counter in (publishers[src["publisher"]], topics[src["topic"]]):
            counter["files"] += 1
            counter["excluded_files"] += int(src["exclusion"] is not None)

    def counters(keys):
        for name in sorted(
            {sources[p["file_id"]]["publisher"] for key in keys for p in records[key]["passages"]}
        ):
            yield publishers[name]
        for topic in sorted({policies[rules[k].code]["topic"] for k in keys}):
            yield topics[topic]

    for key in rules:
        for counter in counters([key]):
            counter["rules"] += 1
            counter["held_rules"] += int(key in held)
            counter["faqs"] += int(key not in held)
    for code in policies:
        for counter in counters(
            [r.key for r in rules.values() if r.code == code and r.key not in held]
        ):
            counter["policies"] += 1
    for item in decisions:
        for counter in counters(item["affected"]):
            counter["comparisons"] += 1
            counter["held_pairs"] += int(item["action"] == "hold")
    return groups


def reading_guide(docs, faqs):
    answers = {a["id"]: a for a in faqs}
    parts = [
        "# Thư viện chính sách · Công ty A",
        "> Dữ liệu mẫu cho nhân viên tại Hà Nội và TP.HCM. Các bản nháp chưa được phê duyệt.",
        f"{len(docs)} chính sách · {len(faqs)} câu hỏi. Mở tên chính sách để xem nguồn và giấy phép.",
        CHANGES,
    ]
    ordered = sorted(docs, key=lambda d: d["code"])
    parts.append(
        "\n".join(f"- [{d['code']} · {d['title']}](#{d['code'].lower()})" for d in ordered)
    )
    for doc in ordered:
        parts.extend([f"## {doc['code']}", f"### [{doc['title']}]({doc['file_path']})"])
        for key in doc["clauses"].values():
            item = answers[f"FAQ/{key}"]
            number = item["supports"][0]["clause"][1:]
            parts.extend(
                [
                    f"**{item['question']}**",
                    f"{item['answer']} [Điều {number}]({doc['file_path']}#điều-{number})",
                ]
            )
    return ("\n\n".join(parts) + "\n").encode()


def build(data, texts):
    sources = evidence.inventory(data["catalog"], data["sources"])
    policies, rules = evidence.annotations(data["clauses"])
    records = provenance(rules, sources, texts)
    held, decisions = evidence.reconcile(rules, data["comparisons"])
    selected = defaultdict(list)
    for key, rule in rules.items():
        if key not in held:
            selected[rule.code].append(rule)
    evidence.check_duplicates(r for group in selected.values() for r in group)
    check_review(data)
    docs, faqs, bundle = [], [], {}
    for code, policy in policies.items():
        doc, raw, questions = render(code, policy, selected[code], records, sources)
        bundle[doc["file_path"]] = raw
        docs.append(doc)
        faqs.extend(questions)
    review = {
        "input_sha256": fingerprints(data),
        "method": "Editorial extraction and translation. Each FAQ repeats one reviewed clause verbatim.",
        "scope_decision": "Demo only. Employees in HN and HCM from 2027-01-01. No invitees or inferred local entitlements.",
        "adaptations": policies,
        "comparisons": decisions,
        "held": {
            k: {"candidate": rules[k].statement, "unanswered": rules[k].question}
            for k in sorted(held)
        },
        "gaps": GAPS,
    }
    bundle["README.md"] = reading_guide(docs, faqs)
    bundle["review.json"] = prepare.encode(review)
    bundle["evidence.json"] = prepare.encode({"files": sources, "rules": records})
    bundle["faqs.json"] = prepare.encode({"changes": CHANGES, "answers": faqs})
    totals = {
        "files": len(sources),
        "excluded_files": sum(bool(s["exclusion"]) for s in sources.values()),
        "rules": len(rules),
        "held_rules": len(held),
        "comparisons": len(decisions),
        "held_pairs": sum(d["action"] == "hold" for d in decisions),
        "policies": len(docs),
        "clauses": sum(len(d["clauses"]) for d in docs),
        "faqs": len(faqs),
    }
    bundle["validation-report.json"] = prepare.encode(
        {
            "counts": totals,
            **statistics(sources, rules, records, policies, decisions, held),
            "near_duplicate_threshold": prepare.THRESHOLD,
            "cross_source_counts": "Count each contributor. Publisher totals can overlap.",
        }
    )
    bundle["manifest.json"] = prepare.encode(
        {
            "schema_version": 1,
            "dataset": "company-a-development",
            "documents": docs,
            "supporting_sha256": {
                name: evidence.digest(raw)
                for name, raw in bundle.items()
                if not name.startswith("guides/")
            },
        }
    )
    return bundle, totals


def export(bundle, root, check):
    if root.resolve() != root.absolute():
        raise ValueError("Unsafe output directory")
    if root.exists():
        for p in root.rglob("*"):
            if p.is_symlink() or (p.is_file() and p.relative_to(root).as_posix() not in bundle):
                raise ValueError(f"Unexpected output {p.name}. Use a clean directory.")
    for name, raw in bundle.items():
        path = root / name
        if check:
            if not path.is_file() or path.read_bytes() != raw:
                raise ValueError(f"Stale library file {name}")
        else:
            collect.atomic_write(path, raw)


def run(check=False):
    data = inputs()
    check_review(data)
    root = collect.OUTPUT
    if not check:
        research.prepare_research(data["catalog"], root, root / "research")
    texts = {
        item.url: raw.decode("utf-8").splitlines()
        for item, raw in research.verified_files(data["catalog"], root)
    }
    bundle, totals = build(data, texts)
    export(bundle, root / "library", check)
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["build", "check"])
    print(prepare.encode(run(parser.parse_args().mode == "check")).decode(), end="")
