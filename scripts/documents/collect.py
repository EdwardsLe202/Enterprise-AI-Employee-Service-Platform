"""Collect only reviewed, pinned handbook files for local policy research."""

import argparse
import hashlib
import json
import os
import re
import tempfile
from dataclasses import dataclass
from datetime import UTC, datetime
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import HTTPRedirectHandler, build_opener

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "fixtures/documents/sources.json"
OUTPUT = ROOT / "artifacts/documents"
MAX_BYTES = 512 * 1024
# The catalog selects files. It cannot supply a new network destination.
SOURCES = {
    "clef": ("CC0-1.0", "https://raw.githubusercontent.com/clef/handbook/{revision}/"),
    "gitlab": (
        "CC-BY-SA-4.0",
        "https://gitlab.com/gitlab-com/content-sites/handbook/-/raw/{revision}/content/handbook/",
    ),
}
# Extra screening for reviewed text. Never log a match or store rejected content.
EXCLUDE = re.compile(
    r"@[a-z0-9_]|mailto:|\b\d{3}[-. ]\d{3}[-. ]\d{4}\b|linkedin\.com/in/"
    r"|(?:docs|drive)\.google\.com|internal\.handbook|/team/[^/]+/[^/]+/"
    r"|^(?:authors?|maintainers?|owners?|contacts?):|\b(?:Mr|Dr|Ms|Mrs)\. "
    r"|-----BEGIN [A-Z ]*PRIVATE KEY|glpat-|ghp_|password\s*[:=]\s*\S|access_token="
    r"|[?&](?:key|token|secret)=|AKIA[A-Z0-9]{16}"
    r"|copyright|creative commons|all rights reserved|used with permission|reprinted|adapted from",
    re.IGNORECASE | re.MULTILINE,
)


@dataclass(frozen=True)
class File:
    source: str
    revision: str
    path: str
    digest: str

    @property
    def url(self):
        return SOURCES[self.source][1].format(revision=self.revision) + quote(self.path)

    @property
    def relative(self):
        return Path("raw", self.source, self.revision, self.path)


def selection(catalog):
    files = []
    seen = set()
    for source in catalog:
        key = source["id"]
        if key in seen:
            raise ValueError("Duplicate source ID")
        seen.add(key)
        uses = source["permitted_uses"]
        if uses == ["reference_only"] and not source["files"]:
            continue
        if (
            key not in SOURCES
            or source["license"] != SOURCES[key][0]
            or not isinstance(uses, list)
            or "reference_only" in uses
            or "collect" not in uses
            or not source["license_url"]
            or not source["attribution"]
            or not source["files"]
            or not re.fullmatch("[0-9a-f]{40}", source["revision"] or "")
        ):
            raise ValueError("Unapproved source, terms or revision")
        for path, digest in source["files"].items():
            if not re.fullmatch(r"(?:[A-Za-z0-9_-][A-Za-z0-9_ -]*/)*[A-Za-z0-9_ -]+\.md", path):
                raise ValueError("Invalid Markdown path")
            if not re.fullmatch("[0-9a-f]{64}", digest):
                raise ValueError("Missing or invalid SHA-256")
            files.append(File(key, source["revision"], path, digest))
    if not files:
        raise ValueError("No reviewed files")
    return files


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def download(url):
    with build_opener(NoRedirect()).open(url, timeout=20) as response:
        if response.status != 200 or response.headers.get_content_type() not in {
            "text/plain",
            "text/markdown",
        }:
            raise ValueError("Unexpected HTTP response")
        return response.read(MAX_BYTES + 1)


def validate(data, expected):
    if len(data) > MAX_BYTES:
        raise ValueError("Size limit exceeded")
    text = data.decode("utf-8")
    if (
        not text.strip()
        or "\x00" in text
        or re.search(r"<(?:!doctype|html\b)", text, re.IGNORECASE)
    ):
        raise ValueError("Invalid Markdown")
    if EXCLUDE.search(text):
        raise ValueError("Content needs review")
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("Digest mismatch")


def atomic_write(path, data):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        try:
            temp.write(data)
            temp.close()
            os.replace(temp.name, path)
        finally:
            Path(temp.name).unlink(missing_ok=True)


def collect(files, output, *, offline=False, fetch=download):
    # Each verified file is a checkpoint. Rebuild the inventory from the current allowlist.
    if output.resolve() != output.absolute():
        raise ValueError("Symlink in output path")
    rows = []
    for item in files:
        target = output / item.relative
        row = {
            "source_id": item.source,
            "revision": item.revision,
            "url": item.url,
            "path": item.relative.as_posix(),
            "sha256": item.digest,
        }
        try:
            if target.resolve() != target.absolute():
                raise ValueError("Symlink in output path")
            try:
                with target.open("rb") as stream:
                    data = stream.read(MAX_BYTES + 1)
                validate(data, item.digest)
                status = "cached"
            except (FileNotFoundError, ValueError):
                if offline:
                    raise
                data = fetch(item.url)
                validate(data, item.digest)
                atomic_write(target, data)
                status = "downloaded"
            row.update(
                status=status,
                bytes=len(data),
                retrieved_at=datetime.fromtimestamp(target.stat().st_mtime, UTC).isoformat(),
            )
        except HTTPError as exc:
            row.update(status="failed", error=f"HTTP {exc.code}")
        except (OSError, HTTPException, UnicodeError) as exc:
            row.update(status="failed", error=type(exc).__name__)
        except ValueError as exc:
            row.update(status="failed", error=str(exc))
        rows.append(row)
    atomic_write(output / "collection.json", (json.dumps(rows, indent=2) + "\n").encode())
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--offline", action="store_true", help="Verify local files without requests"
    )
    args = parser.parse_args()
    files = selection(json.loads(CATALOG.read_text(encoding="utf-8")))
    rows = collect(files, OUTPUT, offline=args.offline)
    for status in ("downloaded", "cached", "failed"):
        print(f"{status}: {sum(row['status'] == status for row in rows)}")
    print("Inventory: artifacts/documents/collection.json")
    return int(any(row["status"] == "failed" for row in rows))


if __name__ == "__main__":
    raise SystemExit(main())
