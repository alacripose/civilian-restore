import importlib.util
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass

CHECKER = Path(sys.argv[1])
TARGETS = [Path(p) for p in sys.argv[2:]]

spec = importlib.util.spec_from_file_location("ui_prose", CHECKER)
ui = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ui)

shared_spec = importlib.util.spec_from_file_location("prose_assert", Path(__file__).with_name("prose_assert.py"))
shared = importlib.util.module_from_spec(shared_spec)
shared_spec.loader.exec_module(shared)


def is_doc(path):
    return path.suffix.lower() == ".md"


def main():
    passed = failed = 0
    for target in TARGETS:
        document = is_doc(target)
        text = target.read_text(encoding="utf-8", errors="replace")
        findings, paragraphs = shared.findings_of(text, ui, document=document)
        scanned = shared.scanned_of(paragraphs)
        by_paragraph = {finding["paragraph"]: finding for finding in findings}
        for index, para in enumerate(paragraphs, 1):
            if para not in scanned:
                continue
            finding = by_paragraph.get(index)
            if finding:
                failed += 1
                print(f"{target.name}:{index} {', '.join(finding['rules'])}")
                print(f"    {para[:110]}")
            else:
                passed += 1
    print(f"{passed} passed, {failed} failed")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
