import html
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
OUT = Path(sys.argv[2])

TAG = re.compile(r"<[^>]+>")
SCRIPT = re.compile(r"<(script|style)\b.*?</\1>", re.S | re.I)
BLANK = re.compile(r"[ \t]*\n\s*\n+")


def text_of(path):
    raw = path.read_text(encoding="utf-8", errors="replace")
    raw = SCRIPT.sub(" ", raw)
    raw = re.sub(r"<br\s*/?>", "\n", raw, flags=re.I)
    raw = re.sub(r"</(p|div|li|tr|h[1-6]|section|article)>", "\n", raw, flags=re.I)
    raw = TAG.sub(" ", raw)
    raw = html.unescape(raw)
    raw = re.sub(r"[ \t]+", " ", raw)
    return BLANK.sub("\n", raw).strip()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    pages = sorted(ROOT.rglob("*.html"))
    rows = []
    for page in pages:
        body = text_of(page)
        slug = page.relative_to(ROOT).as_posix().replace("/", "__")
        (OUT / (slug + ".txt")).write_text(body, encoding="utf-8")
        rows.append((slug, len(body), page.stat().st_size))
    rows.sort(key=lambda r: -r[1])
    print(f"pages={len(pages)}")
    for slug, chars, rawsize in rows:
        print(f"{chars:7d} chars  {rawsize:8d} B  {slug}")


if __name__ == "__main__":
    main()
