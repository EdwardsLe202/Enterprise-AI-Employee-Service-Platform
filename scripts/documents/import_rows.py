"""Translate a verified Company A bundle into the HR import format. No database writes."""

import hashlib
import json
from collections import defaultdict
from pathlib import Path


def rows(root: Path, offices: dict, *, volume=False):
    def load(name, expected=None):
        path = root / name
        if path.resolve() != path.absolute():
            raise ValueError("Unexpected symlink")
        data = path.read_bytes()
        if expected and hashlib.sha256(data).hexdigest() != expected:
            raise ValueError("Modified input")
        return data

    manifest = json.loads(load("manifest.json"))
    answers = defaultdict(list)
    if volume:
        if set(manifest.get("sources", {})) != {"synthetic"} or "dataset" in manifest:
            raise ValueError("Expected synthetic volume test")
    else:
        if manifest.get("dataset") != "company-a-development":
            raise ValueError("Expected reviewed library")

        def support(name):
            return json.loads(load(name, manifest["supporting_sha256"][name]))

        evidence = support("evidence.json")
        review = support("review.json")
        for faq in support("faqs.json")["answers"]:
            (ref,) = faq["supports"]
            answers[ref["code"], ref["revision"]].append(faq)
    selected = {}
    for doc in manifest["documents"]:
        if doc["company_code"] != "COMPANY_A" or doc["status"] != "DRAFT":
            if volume and doc["company_code"] == "COMPANY_B":
                continue
            raise ValueError("Unexpected company or status")
        if bool(doc.get("synthetic")) != volume:
            raise ValueError("Wrong dataset")
        code = doc["code"]
        if code in selected:
            if not volume:
                raise ValueError("Duplicate library policy")
            if doc["revision"] <= selected[code]["revision"]:
                continue
        selected[code] = doc
    for code, doc in selected.items():
        path = Path(doc["file_path"])
        if path.is_absolute() or ".." in path.parts or path.parts[:2] != ("guides", "COMPANY_A"):
            raise ValueError("Unexpected policy path")
        proof = {}
        faqs = []
        if not volume:
            proof = {
                "files": {k: evidence["files"][k] for k in doc["file_ids"]},
                "rules": {k: evidence["rules"][k] for k in doc["clauses"].values()},
                "changes": review["adaptations"][code],
                "scope": review["scope_decision"],
                "input_sha256": review["input_sha256"],
                "comparisons": [
                    r
                    for r in review["comparisons"]
                    if r["action"] == "distinct"
                    and set(r["affected"]).intersection(doc["clauses"].values())
                ],
            }
            for faq in answers.pop((code, doc["revision"]), []):
                clause = faq["supports"][0]["clause"]
                if (
                    doc["clauses"].get(clause) in review["held"]
                    or doc["clauses"].get(clause) != f"{code}/{doc['revision']}/{clause}"
                    or any(
                        faq[k] != doc[k]
                        for k in (
                            "company_code",
                            "audiences",
                            "valid_from_date",
                            "valid_to_date",
                            "status",
                        )
                    )
                ):
                    raise ValueError("Stale or mismatched FAQ")
                faqs.append(
                    {"clause": clause, "answer": faq["answer"], "question": faq["question"]}
                )
        yield {
            **{
                k: doc[k] for k in ("code", "title", "revision", "valid_from_date", "valid_to_date")
            },
            "audiences": [
                {"office_id": str(offices[a["office_code"]]), "audience_code": a["audience_code"]}
                for a in doc["audiences"]
            ],
            "filename": path.name,
            "markdown": load(path, doc["content_digest"]).decode(),
            "faqs": faqs,
            "evidence": proof,
        }
    if answers:
        raise ValueError("Orphan answers")
