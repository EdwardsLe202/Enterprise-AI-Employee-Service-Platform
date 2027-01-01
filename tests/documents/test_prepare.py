"""Offline checks for Vietnamese drafts, scope metadata and private reading copies."""

import hashlib
import json

import pytest

from scripts.documents import collect, guides, prepare, research


def test_offline_fixtures_match_including_manifest():
    result = prepare.fixtures(check=True)
    assert result["company_a_guides"] == 20
    assert result["revisions_by_company"] == {"COMPANY_A": 21, "COMPANY_B": 1}
    assert set(result["company_a_by_topic"]) == set(guides.TOPICS.values())
    manifest = json.loads((prepare.FIXTURES / "manifest.json").read_text())
    for row in manifest["documents"]:
        assert row["status"] == "DRAFT" and row["language"] == "vi" and row["synthetic"]
        assert row["source_ids"] == ["synthetic"]
        path = prepare.FIXTURES / row["file_path"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == row["content_digest"]


def test_full_authoring_inputs_without_source_downloads():
    rows = [*guides.procedures(), *guides.cases()]
    catalog = json.loads(collect.CATALOG.read_text(encoding="utf-8"))
    assert prepare.validate(rows, prepare.references(catalog)) == []
    primary = [r for r, _ in rows if r["company_code"] == "COMPANY_A"]
    assert len({r["code"] for r in primary}) >= 500
    assert all(r["status"] == "DRAFT" and r["synthetic"] for r in primary)
    assert {r["topic"] for r in primary if r["kind"] == "case"} == set(guides.TOPICS.values())


def test_pickup_scope_is_separate_across_revisions_and_companies():
    rows = [(r, text) for r, text in guides.procedures() if r["code"] == "IT-001"]
    assert len({r["title"] for r, _ in rows}) == 1

    def applicable(company, office, role, day):
        return [
            (r["revision"], text)
            for r, text in rows
            if r["company_code"] == company
            and {"office_code": office, "audience_code": role} in r["audiences"]
            and r["valid_from_date"] <= day < (r["valid_to_date"] or "9999-12-31")
        ]

    assert applicable("COMPANY_A", "HN", "INVITEE", "2026-12-31") == []
    assert applicable("COMPANY_A", "HN", "EMPLOYEE", "2026-12-31")[0][0] == 1
    current = applicable("COMPANY_A", "HN", "INVITEE", "2027-01-01")
    assert len(current) == 1 and current[0][0] == 2 and "tầng 2" in current[0][1]
    assert not applicable("COMPANY_A", "HCM", "INVITEE", "2027-01-01")
    assert "tầng 5" in applicable("COMPANY_B", "HCM", "INVITEE", "2027-01-01")[0][1]


def test_conflicting_dates_or_unknown_research_reference():
    (first, old), (second, new) = list(guides.procedures())[:2]
    with pytest.raises(ValueError, match="Overlapping"):
        prepare.validate([(first | {"valid_to_date": None}, old), (second, new)], {})
    with pytest.raises(ValueError, match="Unverified reference"):
        prepare.validate([(first | {"research_ref": "novagroup:unlicensed.md"}, old)], {})


def test_check_corrupt_fixture(tmp_path, monkeypatch):
    monkeypatch.setattr(prepare, "FIXTURES", tmp_path)
    baseline = prepare.fixtures()
    assert prepare.fixtures() == baseline
    next(tmp_path.rglob("*.md")).write_text("Broken", encoding="utf-8")
    with pytest.raises(ValueError, match="Stale generated file"):
        prepare.fixtures(check=True)


def test_cases_check_the_answer_even_when_the_title_changes(tmp_path, monkeypatch):
    monkeypatch.setattr(guides, "CONTENT", tmp_path)
    data = (
        "@IT-10|Chọn lịch|Gửi yêu cầu cho nhóm hỗ trợ khi hết chỗ.\n"
        "IT-101|Chọn ngày|Chọn ca làm việc phù hợp với lịch cá nhân.\n"
        "IT-102|Chọn giờ|Chọn ca làm việc phù hợp với lịch hiện tại.\n"
    )
    path = tmp_path / "cases.psv"
    path.write_text(data, encoding="utf-8")
    pair = prepare.validate(guides.cases(), {})[0]
    assert pair["score"] >= prepare.THRESHOLD
    path.write_text(data.replace("hiện tại", "cá nhân"), encoding="utf-8")
    with pytest.raises(ValueError, match="Repeated instructions"):
        prepare.validate(guides.cases(), {})
    path.write_text(data.replace("IT-102", "IT-111"), encoding="utf-8")
    with pytest.raises(ValueError, match="Wrong case group"):
        list(guides.cases())


def test_unsafe_or_incomplete_drafts_fail_before_export():
    row, text = next(guides.procedures())
    for bad in (
        text.replace("# ", "", 1),
        text.replace("## ", "", 1),
        text + "[x](missing.md)",
        text + "<img>",
        text + " a@example.test",
    ):
        with pytest.raises(ValueError):
            prepare.validate([(row, bad)], {})
    with pytest.raises(ValueError, match="Repeated revision"):
        prepare.validate([(row, text), (row, text)], {})


def test_normalize_mixed_markdown():
    result = research.normalize(
        '---\ntitle: "Sổ tay"\n---\n<nav>Menu</nav>\n##Kỳ nghỉ\n'
        "<ol><li>Xin phép</li><li>Chờ duyệt</li></ol>"
        "<table><tr><th>Ca</th><th>Giờ</th></tr><tr><td>Sáng</td><td>08:00</td></tr></table>"
        "<script>private</script>\n[Hỗ trợ](https://example.test/a)\nBack to top\n",
        "sample",
    )
    assert result.startswith("# Sổ tay\n") and "## Kỳ nghỉ" in result
    assert "1. Xin phép\n2. Chờ duyệt" in result
    assert "| Ca | Giờ |\n| --- | --- |\n| Sáng | 08:00 |" in result
    assert "Hỗ trợ" in result
    assert all(s not in result for s in ["Menu", "private", "https:", "Back to top"])
    assert research.normalize(result, "sample") == result


def test_inventory_and_credits_checked_before_reuse(tmp_path):
    sample = b"# Verified sample\n\nSample body."
    source = next(s for s in json.loads(collect.CATALOG.read_text()) if s["id"] == "gitlab")
    catalog = [source | {"files": {"example.md": hashlib.sha256(sample).hexdigest()}}]
    files = collect.selection(catalog)
    rows = collect.collect(files, tmp_path, fetch=lambda url: sample)
    output = tmp_path / "research"
    index = research.prepare_research(catalog, tmp_path, output)
    text = (output / index[0]["file_path"]).read_text()
    assert files[0].url in text and "CC-BY-SA-4.0" in text and "Changes" in text
    (tmp_path / files[0].relative).write_bytes(b"# Changed")
    with pytest.raises(ValueError, match="Digest mismatch"):
        research.prepare_research(catalog, tmp_path, output)
    for bad in ([], rows + rows, [rows[0] | {"status": "failed"}], [rows[0] | {"url": "file:/"}]):
        (tmp_path / "collection.json").write_text(json.dumps(bad))
        with pytest.raises(ValueError):
            research.prepare_research(catalog, tmp_path, output)
