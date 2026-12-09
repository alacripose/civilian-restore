import sys
from pathlib import Path

PAIRS = (
    ("OWNER <--> DIALIN HARNESS", "OWNER <--> DIALIN INGRESS"),
    ("HARNESS", "INGRESS"),
    ("harness/client", "ingress/client"),
    ("another harness", "another ingress tool"),
    ("harness", "ingress"),
    ("Ruling", "Direction"),
    ("ruling", "direction"),
    ("not only", "not solely"),
    ("this document", "the record"),
    ("This document", "The record"),
)


def fence_arrows(lines):
    out = []
    inside = False
    for line in lines:
        arrow = "<-->" in line
        if arrow and not inside:
            out.append("```")
            inside = True
        elif not arrow and inside:
            out.append("```")
            inside = False
        out.append(line)
    if inside:
        out.append("```")
    return out


def main():
    changed = 0
    for name in sys.argv[1:]:
        path = Path(name)
        raw = path.read_text(encoding="utf-8")
        newline = "\r\n" if "\r\n" in raw else "\n"
        text = raw
        for old, new in PAIRS:
            text = text.replace(old, new)
        lines = fence_arrows(text.split(newline))
        text = newline.join(lines)
        if text != raw:
            path.write_text(text, encoding="utf-8")
            changed += 1
        print(f"{path.name} {'updated' if text != raw else 'unchanged'}")
    return 0 if changed >= 0 else 1


if __name__ == "__main__":
    sys.exit(main())
