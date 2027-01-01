"""Build a private reading copy of the approved research inventory."""

import json
import re
import unicodedata
from html.parser import HTMLParser

from scripts.documents import collect


class Markdown(HTMLParser):
    """Convert handbook HTML fragments without following links or loading assets."""

    ignored = frozenset({"script", "style", "nav", "footer", "aside", "head", "iframe", "form"})

    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden = []
        self.table = []
        self.has_header = False
        self.row = []
        self.lists = []

    def handle_starttag(self, tag, attrs):
        if tag in self.ignored:
            self.hidden.append(tag)
        if self.hidden:
            return
        if re.fullmatch("h[1-6]", tag):
            self.parts.append("\n\n" + "#" * int(tag[1]) + " ")
        elif tag in ("p", "br", "div", "summary"):
            self.parts.append("\n")
        elif tag in ("ol", "ul"):
            self.lists.append(1 if tag == "ol" else 0)
        elif tag == "li" and self.lists:
            n = self.lists[-1]
            self.parts.append("\n" + "  " * (len(self.lists) - 1) + (f"{n}. " if n else "- "))
            if n:
                self.lists[-1] += 1
        elif tag == "tr":
            self.row = []
        elif tag in ("th", "td"):
            if tag == "th" and not self.table:
                self.has_header = True
            self.row.append("")

    def handle_endtag(self, tag):
        if self.hidden:
            if self.hidden[-1] == tag:
                self.hidden.pop()
            return
        if tag in ("ol", "ul") and self.lists:
            self.lists.pop()
            self.parts.append("\n")
        elif tag in ("p", "summary") or re.fullmatch("h[1-6]", tag):
            self.parts.append("\n\n")
        elif tag == "tr" and self.row:
            self.table.append(self.row)
            self.row = []
        elif tag == "table" and self.table:
            width = max(map(len, self.table))
            if not self.has_header:
                self.table.insert(0, [""] * width)
            self.table.insert(1, ["---"] * width)
            self.parts.append("\n\n")
            for row in self.table:
                values = [" ".join(cell.split()).replace("|", r"\|") for cell in row]
                self.parts.append("| " + " | ".join(values + [""] * (width - len(row))) + " |\n")
            self.parts.append("\n")
            self.table = []
            self.has_header = False

    def handle_data(self, data):
        if not self.hidden:
            if self.row:
                self.row[-1] += data
            else:
                self.parts.append(data)


def normalize(text, fallback):
    text = unicodedata.normalize("NFC", text.strip("\ufeff").replace("\r\n", "\n"))
    front = re.match(r"\A---\n(.*?)\n---(?:\n|$)", text, re.DOTALL)
    if front:
        title = re.search(r"^title:\s*(.+)$", front[1], re.MULTILINE)
        if title:
            fallback = title[1].strip(" '\"")
        text = text[front.end() :]
    text = re.sub(r"\{\{[<%].*?[>%]\}\}", "", text, flags=re.DOTALL)
    text = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", text)
    # Keep link labels in the reading copy. Original URLs remain in private raw files.
    text = re.sub(r"\[([^\]]+)\]\((?:[^()]|\([^()]*\))*\)", r"\1", text)
    parser = Markdown()
    parser.feed(text)
    parser.close()
    text = "".join(parser.parts)
    text = re.sub(r"^(#{1,6})(?=[^\s#])", r"\1 ", text, flags=re.MULTILINE)
    text = re.sub(r"(?im)^[ \t]*(?:back to top|edit this page|table of contents)[ \t]*$", "", text)
    text = re.sub(r"\n{3,}", "\n\n", "\n".join(line.rstrip() for line in text.splitlines())).strip()
    if not re.sub(r"(?m)^#+ .*$", "", text).strip():
        raise ValueError("Empty source body")
    if not text.startswith("# "):
        text = f"# {fallback}\n\n{text}"
    return text + "\n"


def verified_files(catalog, inventory):
    if inventory.resolve() != inventory.absolute():
        raise ValueError("Symlink in research directory")
    files = collect.selection(catalog)
    records = json.loads((inventory / "collection.json").read_text(encoding="utf-8"))
    by_path = {r["path"]: r for r in records}
    if len(records) != len(files) or set(by_path) != {f.relative.as_posix() for f in files}:
        raise ValueError("Inventory differs from reviewed selection")
    for item in files:
        row = by_path[item.relative.as_posix()]
        if (
            row["status"] not in ("cached", "downloaded")
            or row["source_id"] != item.source
            or row["revision"] != item.revision
            or row["url"] != item.url
            or row["sha256"] != item.digest
        ):
            raise ValueError(f"Unverified inventory row for {item.path}")
        path = inventory / item.relative
        if path.resolve() != path.absolute():
            raise ValueError("Symlink in source path")
        with path.open("rb") as stream:
            data = stream.read(collect.MAX_BYTES + 1)
        collect.validate(data, item.digest)
        yield item, data


def prepare_research(catalog, inventory, output):
    if output.resolve() != output.absolute():
        raise ValueError("Symlink in research output")
    sources = {s["id"]: s for s in catalog}
    index = []
    for item, data in verified_files(catalog, inventory):
        source = sources[item.source]
        path = item.relative
        title = path.parent.name if path.stem == "_index" else path.stem
        copy = normalize(data.decode(), title)
        notice = (
            f"\n---\n\nSource · [{source['publisher']}]({item.url}) · "
            f"[{source['license']}]({source['license_url']})\n\n"
            f"{source['attribution']}\n\nChanges · Normalized markup and removed navigation and links.\n"
        )
        relative = item.relative.relative_to("raw")
        if (output / relative).resolve() != (output / relative).absolute():
            raise ValueError("Symlink in research output")
        collect.atomic_write(output / relative, (copy + notice).encode())
        index.append(
            {
                "source_id": item.source,
                "revision": item.revision,
                "url": item.url,
                "original_sha256": item.digest,
                "file_path": relative.as_posix(),
                "license": source["license"],
                "license_url": source["license_url"],
                "attribution": source["attribution"],
            }
        )
    collect.atomic_write(output / "index.json", (json.dumps(index, indent=2) + "\n").encode())
    return index
