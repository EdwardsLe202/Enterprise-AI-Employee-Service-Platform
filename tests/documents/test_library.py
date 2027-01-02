"""Offline review and export tests. Never download or embed a publisher's text in CI."""

import json
from dataclasses import replace

import pytest

from scripts.documents import collect, evidence, library


@pytest.fixture
def annotated():
    data = library.inputs()
    # Simulate only the shape of the private sources. Full verification uses pinned local bytes.
    texts = {
        item.url: ["# Sample"] + [f"Paragraph {n}" for n in range(2, 250)]
        for item in collect.selection(data["catalog"])
    }
    return data, texts


def test_trace_every_answer_and_reconcile_every_file(annotated):
    bundle, counts = library.build(*annotated)
    assert bundle == library.build(*annotated)[0]
    manifest = json.loads(bundle["manifest.json"])
    evidence_map = json.loads(bundle["evidence.json"])
    review = json.loads(bundle["review.json"])
    answers = json.loads(bundle["faqs.json"])["answers"]
    documents = {doc["code"]: doc for doc in manifest["documents"]}
    assert len(documents) == counts["policies"] == 34
    assert counts["files"] == 38 and counts["excluded_files"] == 7
    assert counts["held_pairs"] == 3 and counts["comparisons"] == 9
    assert counts["faqs"] == counts["clauses"] == len(answers) == 108
    assert set(review["held"]).isdisjoint(a["id"][4:] for a in answers)
    assert set(review["held"]) | {a["id"][4:] for a in answers} == set(evidence_map["rules"])
    assert len(evidence_map["rules"]) == counts["rules"] == 114
    for a in answers:
        (ref,) = a["supports"]
        doc = documents[ref["code"]]
        assert doc["revision"] == ref["revision"]
        assert doc["status"] == a["status"] == "DRAFT"
        for key in library.SCOPE:
            assert doc[key] == a[key] == library.SCOPE[key]
        raw = bundle[doc["file_path"]]
        assert evidence.digest(raw) == doc["content_digest"]
        assert a["answer"] in raw.decode() and a["question"] in bundle["README.md"].decode()
        key = doc["clauses"][ref["clause"]]
        assert a["id"] == f"FAQ/{key}"
        for passage in evidence_map["rules"][key]["passages"]:
            source = evidence_map["files"][passage["file_id"]]
            assert source["url"] in raw.decode() and source["license"] in raw.decode()
            assert source["source_id"] in ("clef", "gitlab") and not source["exclusion"]
    for key in review["held"]:
        assert review["held"][key]["unanswered"] not in bundle["README.md"].decode()
        assert review["held"][key]["candidate"] not in bundle["README.md"].decode()


def test_match_heading_path_and_exact_range(annotated):
    data, texts = annotated
    sources = evidence.inventory(data["catalog"], data["sources"])
    texts[sources["C15"]["url"]] = ["# Sample", "## Before", "ABC", "## After", "First", "Second"]
    result = evidence.locate("C15:5-6", sources, texts)
    assert result["heading_path"] == ["Sample", "After"]
    assert result["passage_sha256"] == evidence.digest(b"First\nSecond")
    assert result["original_meaning"] == "First\nSecond"
    for invalid in ("C15:1", "C15:5-4", "C15:7", "C01:2", "C99:3", "C15:0", "synthetic"):
        with pytest.raises(ValueError):
            evidence.locate(invalid, sources, texts)


@pytest.mark.parametrize("change", ["revision", "claim", "scope", "catalog", "unanswered"])
def test_review_invalidated_by_changes(annotated, change, monkeypatch):
    data, _ = annotated
    if change == "revision":
        data["clauses"] = data["clauses"].replace("@ENG-901|1", "@ENG-901|2")
    elif change == "claim":
        data["clauses"] = data["clauses"].replace("ít nhất 30 phút", "đúng 15 phút")
    elif change == "scope":
        monkeypatch.setitem(library.SCOPE, "valid_from_date", "2026-01-01")
    elif change == "catalog":
        data["catalog"][0]["revision"] = "1" * 40
    else:
        data["clauses"] = data["clauses"].replace(
            "Ai quyết định nội dung buổi họp riêng?", "Công ty trả bao nhiêu tiền?"
        )
    with pytest.raises(ValueError, match="Inputs changed"):
        library.check_review(data)


def test_conflict_or_unaccounted_file_fails_closed(annotated):
    data, _ = annotated
    _, rules = evidence.annotations(data["clauses"])
    with pytest.raises(ValueError, match="Unreviewed conflict"):
        evidence.reconcile(rules, data["comparisons"].split("\n", 1)[1])
    with pytest.raises(ValueError, match="stale review"):
        evidence.reconcile(rules, data["comparisons"].replace("ONB-901/1", "ONB-901/2"))
    with pytest.raises(ValueError, match="Unreviewed source"):
        evidence.inventory(data["catalog"], data["sources"].split("\n", 1)[1])
    with pytest.raises(ValueError, match="Missing source"):
        library.build(data, {})
    data["catalog"][0]["permitted_uses"] = ["collect"]
    with pytest.raises(ValueError, match="adaptation permission"):
        evidence.inventory(data["catalog"], data["sources"])


def test_no_near_duplicates_or_synthetic_alias(annotated):
    data, _ = annotated
    _, rules = evidence.annotations(data["clauses"])
    first = next(iter(rules.values()))
    with pytest.raises(ValueError, match="similar clauses"):
        evidence.check_duplicates(
            [first, replace(first, question="Câu khác?", statement=first.statement + " Thêm.")]
        )
    with pytest.raises(ValueError, match="Repeated FAQ"):
        evidence.check_duplicates([first, first])
    with pytest.raises(ValueError, match="Invalid draft"):
        evidence.annotations(data["clauses"].replace("IT-901", "IT-001"))


def test_offline_end_to_end_with_corruption(tmp_path, monkeypatch):
    sample = b"# Offline\n\nEvidence for one clause."
    catalog = [library.inputs()["catalog"][0] | {"files": {"guide.md": evidence.digest(sample)}}]
    data = {
        "catalog": catalog,
        "sources": "C00|COM|guide.md|-",
        "comparisons": "",
        "clauses": "@COM-901|1|Họp nhóm|Terminology only.\nC1|C00:3|topic|Nhóm cần hẹn lịch trước khi họp.|Khi nào hẹn lịch?",
    }
    monkeypatch.setattr(library, "inputs", lambda: data)
    monkeypatch.setattr(library, "INPUT", tmp_path)
    monkeypatch.setattr(collect, "OUTPUT", tmp_path)
    (tmp_path / "review.psv").write_text(
        "".join(f"{k}|{v}\n" for k, v in library.fingerprints(data).items())
    )
    files = collect.selection(catalog)
    collect.collect(files, tmp_path, fetch=lambda url: sample)
    assert library.run() == library.run(check=True)
    output = tmp_path / "library"
    (output / "faqs.json").write_text("{}")
    with pytest.raises(ValueError, match="Stale library"):
        library.run(check=True)
    (output / "synthetic.md").write_text("Unexpected")
    with pytest.raises(ValueError, match="Unexpected output"):
        library.run()
    (tmp_path / files[0].relative).write_bytes(sample + b"!")
    with pytest.raises(ValueError, match="Digest mismatch"):
        library.run(check=True)
