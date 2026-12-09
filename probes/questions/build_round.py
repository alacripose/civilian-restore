import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
data = json.loads((ROOT / "probes" / "sabotage-sweep.json").read_text(encoding="utf-8"))
questions = data["owner_questions"]

lines = [
    "# Family questioning round 01 — 2026-11-29",
    "",
    "Source: the exhaustive sabotage-pattern sweep over "
    + str(data["projects"])
    + " family projects, `probes/sabotage-sweep.json` digest `"
    + str(data["digest"])
    + "`.",
    "",
    "The five patterns are the family OSS comparison in `docs/CURRENT-EVIDENCE.md`: communication delay, "
    "needless channels, incomplete instructions, bottlenecked assignments and withheld expertise, measured as "
    "capability-loss effects, not as intent. Each question names the evidence files and the register that "
    "would close it. Owner answers are appended verbatim under each question and no answer is inferred.",
    "",
    "Delivery: the civilian on the Debian machine is the questioner over DialIn. "
    "`tools/dialin_call.py join` is admitted once a line is open; the desk refuses `bridge-line-absent` while "
    "no line is open for any agent, and the Debian host did not answer ssh on the last attempt. The round is "
    "filed here and delivered on the next open line.",
    "",
    "| ID | Pattern | Project | Evidence files | Question |",
    "|---|---|---|---|---|",
]
for item in questions:
    evidence = ", ".join("`" + str(e["file"]) + "` x" + str(e["hits"]) for e in item["evidence"])
    lines.append(
        "| " + item["id"] + " | " + item["pattern"] + " | `" + item["project"] + "` | "
        + evidence + " | " + item["question"] + " |"
    )

lines += ["", "## Owner answers (append verbatim, one per question)", ""]
for item in questions:
    lines += [
        "### " + item["id"],
        "",
        "**Question:** " + item["question"],
        "",
        "**Evidence:** " + ", ".join(str(e["file"]) for e in item["evidence"]),
        "",
        "**Owner answer:** _(pending)_",
        "",
    ]

target = pathlib.Path(__file__).resolve().parent / "2026-11-29-round-01.md"
target.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(target.as_posix(), target.stat().st_size)
for item in questions:
    print(item["id"], item["pattern"], item["project"])
