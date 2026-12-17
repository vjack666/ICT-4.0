"""Enforce the canonical documentation location, index and local links."""
from pathlib import Path
import re
import subprocess
import unittest
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "DOCUMENTACION"
INDEX = DOCS / "INDICE.md"
LINK = re.compile(r"\]\((<[^>]+>|[^)\s]+)\)")


def local_links(doc):
    for match in LINK.finditer(doc.read_text(encoding="utf-8")):
        raw = match.group(1)
        raw = raw[1:-1] if raw.startswith("<") else raw
        url = urlsplit(raw)
        if not url.scheme and not url.netloc and url.path:
            yield (doc.parent / unquote(url.path)).resolve()


class Documentacion(unittest.TestCase):
    def test_markdown_is_centralized(self):
        tracked = subprocess.check_output(["git", "ls-files", "-z", "--cached", "--others",
                                           "--exclude-standard", "--", "*.md"], cwd=ROOT)
        suspect = sorted(path for path in (x.decode() for x in tracked.split(b"\0") if x)
                         if (ROOT / path).is_file() and path not in {"README.md", "AGENTS.md"}
                         and not path.startswith("DOCUMENTACION/"))
        self.assertEqual(suspect, [])

    def test_index_lists_each_document(self):
        expected = {p.resolve() for p in DOCS.rglob("*.md")} - {INDEX}
        entries = list(local_links(INDEX))
        self.assertEqual(len(entries), len(set(entries)), "El índice duplica documentos")
        self.assertEqual(set(entries), expected)

    def test_relative_links_resolve(self):
        pages = list(DOCS.rglob("*.md")) + [ROOT / "README.md", ROOT / "AGENTS.md"]
        broken = [(p.relative_to(ROOT).as_posix(), str(t)) for p in pages
                  for t in local_links(p) if not t.is_relative_to(ROOT) or not t.exists()]
        self.assertEqual(broken, [])


if __name__ == "__main__":
    unittest.main()
