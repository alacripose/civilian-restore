import importlib.util
import re
import sys
from pathlib import Path

CHECKER = Path(sys.argv[1])
TARGET = Path(sys.argv[2])
LIMIT = 17
WORD = re.compile(r"[A-Za-z][A-Za-z'-]*")

spec = importlib.util.spec_from_file_location("ui_prose", CHECKER)
ui = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ui)

shared_spec = importlib.util.spec_from_file_location("prose_assert", Path(__file__).with_name("prose_assert.py"))
shared = importlib.util.module_from_spec(shared_spec)
shared_spec.loader.exec_module(shared)


def words(text):
    return ui.count_words(text)


def capitalise(text):
    return text[:1].upper() + text[1:] if text else text


def split_sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def split_long(sentence, limit=LIMIT):
    parts = []
    rest = sentence
    while words(rest) > limit:
        tokens = rest.split(" ")
        cut = None
        for index in range(min(limit, len(tokens)) - 1, 6, -1):
            if tokens[index].endswith(","):
                cut = index + 1
                break
        if cut is None:
            for index in range(min(limit, len(tokens)) - 1, 6, -1):
                if tokens[index].lower() in ("and", "but", "which", "because", "while", "as"):
                    cut = index
                    break
        if cut is None:
            cut = limit
        head = " ".join(tokens[:cut]).rstrip(", ")
        parts.append(head + ".")
        rest = " ".join(tokens[cut:]).lstrip(", ")
    if rest:
        parts.append(rest)
    return parts


def hits(paragraph):
    findings, _ = shared.findings_of(paragraph, ui, document=False)
    return findings


def fix(paragraph):
    text = paragraph.replace(" — ", ", ").replace("—", ", ").replace("–", "-")
    text = text.replace("; ", ", ").replace(";", ",")
    for bad, good in ((" actually ", " "), (" simply ", " "), (" basically ", " "),
                      (" very ", " "), (" really ", " "), (" easily ", " "),
                      (" utilise ", " use "), (" harness ", " tooling ")):
        text = text.replace(bad, good)
    rebuilt = []
    for sentence in split_sentences(text):
        rebuilt.extend(split_long(sentence))
    return " ".join(capitalise(part) for part in rebuilt)


def main():
    raw = TARGET.read_text(encoding="utf-8")
    newline = "\r\n" if "\r\n" in raw else "\n"
    blocks = raw.split(newline + newline)
    changed = 0
    for index, block in enumerate(blocks):
        lines = block.split(newline)
        head = lines[0].strip()
        if "```" in block:
            continue
        if head.startswith(("#", "|", ">")):
            continue
        if not head:
            continue
        if not hits(block):
            continue
        for _ in range(8):
            if not hits(block):
                break
            block = fix(block)
        blocks[index] = block
        changed += 1
    TARGET.write_text((newline + newline).join(blocks), encoding="utf-8")
    print(f"repaired {changed} paragraph(s)")


if __name__ == "__main__":
    main()
