"""Exercise the public-source collector offline with synthetic responses."""

import hashlib
import json
from datetime import date
from unittest.mock import Mock
from urllib.error import HTTPError

import pytest

from scripts.documents import collect

SAMPLE = b"# Working with teams. \n\nRead the guide before requesting equipment.\n"
DIGEST = hashlib.sha256(SAMPLE).hexdigest()


def sample(path="Example guide.md"):
    return collect.File("clef", "a" * 40, path, DIGEST)


def registry():
    return json.loads(collect.CATALOG.read_text(encoding="utf-8"))


def test_catalog_keeps_references_out_of_requests():
    catalog = registry()
    files = collect.selection(catalog)
    assert {f.source for f in files} == {"clef", "gitlab"}
    assert len(files) == len({f.relative for f in files})
    assert {s["id"] for s in catalog} >= {"novagroup", "37signals"}
    for source in catalog:
        assert source["publisher"] and source["terms_url"].startswith("https://")
        assert source["url"].startswith("https://")
        date.fromisoformat(source["reviewed_on"])
        if source["files"]:
            date.fromisoformat(source["retrieved_on"])
            assert source["attribution"] and source["license_url"].startswith("https://")
        else:
            assert source["permitted_uses"] == ["reference_only"]
            assert source["retrieved_on"] is None
    assert sample().url == (
        "https://raw.githubusercontent.com/clef/handbook/" + "a" * 40 + "/Example%20guide.md"
    )


@pytest.mark.parametrize(
    "change",
    [
        {"id": "unknown"},
        {"license": None},
        {"attribution": ""},
        {"revision": "main"},
        {"permitted_uses": ["reference_only"]},
        {"permitted_uses": ["reference_only", "collect"]},
        {"files": {"../escape.md": DIGEST}},
        {"files": {"https://example.test/file.md": DIGEST}},
        {"files": {"guide.md": "invalid"}},
    ],
)
def test_invalid_catalog_rejected_before_collection(change):
    source = next(s for s in registry() if s["id"] == "clef")
    with pytest.raises(ValueError):
        collect.selection([source | change])


def test_resume_retries_only_failures_and_redacts_errors(tmp_path):
    files = [sample(), sample("second.md"), sample("third.md")]
    failure = HTTPError(files[1].url, 503, "private response text", {}, None)
    first = collect.collect(files, tmp_path, fetch=Mock(side_effect=[SAMPLE, failure, SAMPLE]))
    assert [r["status"] for r in first] == ["downloaded", "failed", "downloaded"]
    assert first[1]["error"] == "HTTP 503"
    assert "private response text" not in (tmp_path / "collection.json").read_text()
    assert not (tmp_path / files[1].relative).exists()

    retry = Mock(return_value=SAMPLE)
    second = collect.collect(files, tmp_path, fetch=retry)
    retry.assert_called_once_with(files[1].url)
    assert second[0]["retrieved_at"] == first[0]["retrieved_at"]
    assert [r["status"] for r in second] == ["cached", "downloaded", "cached"]
    assert json.loads((tmp_path / "collection.json").read_text()) == second


def test_offline_check_and_corrupt_cache_recovery(tmp_path):
    file = sample()
    fetch = Mock(return_value=SAMPLE)
    missing = collect.collect([file], tmp_path, offline=True, fetch=fetch)
    assert missing[0]["status"] == "failed"
    fetch.assert_not_called()
    collect.collect([file], tmp_path, fetch=fetch)
    path = tmp_path / file.relative
    path.write_bytes(b"Edited file")
    damaged = collect.collect([file], tmp_path, offline=True, fetch=fetch)
    assert damaged[0]["error"] == "Digest mismatch"
    fetch.assert_called_once()
    repaired = collect.collect([file], tmp_path, fetch=fetch)
    assert repaired[0]["status"] == "downloaded" and path.read_bytes() == SAMPLE


@pytest.mark.parametrize(
    "content",
    [
        b" ",
        b"\xff",
        b"<html>Login</html>",
        b"hidden\x00file",
        b"# Contact Ms. Example",
        b"contact@example.test",
        b"https://internal.handbook.example.test",
        b"password: synthetic",
        b"All rights reserved",
        b"a" * (collect.MAX_BYTES + 1),
    ],
)
def test_rejected_text_never_reaches_output_even_if_digest_matches(tmp_path, content):
    file = collect.File("gitlab", "a" * 40, "guide.md", hashlib.sha256(content).hexdigest())
    row = collect.collect([file], tmp_path, fetch=Mock(return_value=content))[0]
    assert row["status"] == "failed"
    assert not (tmp_path / file.relative).exists()
    assert "synthetic" not in (tmp_path / "collection.json").read_text()


def test_download_must_match_reviewed_bytes(tmp_path):
    row = collect.collect([sample()], tmp_path, fetch=Mock(return_value=b"# Changed"))[0]
    assert row["error"] == "Digest mismatch"
    assert not (tmp_path / sample().relative).exists()


def test_reject_output_symlink(tmp_path):
    destination = tmp_path / "outside"
    destination.mkdir()
    (tmp_path / "raw").symlink_to(destination)
    fetch = Mock()
    row = collect.collect([sample()], tmp_path, fetch=fetch)[0]
    assert row["status"] == "failed"
    fetch.assert_not_called()
    assert not list(destination.iterdir())
