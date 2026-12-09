# Drive coverage, from the evidence the family already has

Written 2026-11-28, after the owner asked why projects on the drives were missing from the dictionary audit.

The answer is not that the projects are absent.

It is that neither evidence source names them.

## The three sources

Three sources exist today.

None of them is a filesystem sweep by this campaign.

| Source | What it records | Reading |
|---|---|---|
| The archive index | one walk per drive, with its own budgets | 173567 directories, 8 projects, `timed_out` true |
| The prose inventories | one copy reading per project | 11 projects |
| `restore-manifest.json` | the repos this campaign names | 11 repos |

## The archive reports zero projects on the two drives that hold most of them

The archive's own `roots_detail` says it plainly.

| Drive | Directories | Projects | Result |
|---|---|---|---|
| C | 25190 | 0 | read, no refusal |
| D | 94413 | 0 | read, no refusal |
| E | 3 | 0 | read |
| F | 53391 | 8 | `archive-walk-timed-out` after 300.7 s |
| H | 529 | 0 | read |
| J | 41 | 0 | read |

Four of the family repos sit on C.

They are `secure-shell`, `shploingus-clean`, `ala_civ_bots_prototype` and `ala-cities`.

A zero on that drive is a detector limit, and.

It is not an empty drive.

## The union of the three sources

`probes/family_union.py` reads all three and unions them by name.

It reports 67 names, 11 with a prose reading, 11 with a manifest row, and.

9 with a manifest row and no reading.

| Repo | Found on | Head when found | Prose reading |
|---|---|---|---|
| `secure-shell` | C | not read this unit | none |
| `shploingus-clean` | C | `4681e1808eea` | none |
| `ala_civ_bots_prototype` | C | `897dcda05aa6` | none |
| `ala-cities` | C | not read this unit | none |
| `secure-shell-restore` | not at the checked roots | none | none |
| `popit-call` | not at the checked roots | none | none |
| `swf-cell-runtime` | not at the checked roots | none | none |
| `dl-openshell` | not at the checked roots | none | none |
| `hyperskill` | not at the checked roots | none | none |

Four of the nine are under a folder the prose program already walks.

The program never names them, so it never reads them.

Five are not one folder under any root the program or the archive walks.

## What this settles

The missing projects are the owner's projects.

They are not external, and they are not absent from the drives.

Two separate limits produced the gap.

The prose roster is a literal list of eleven names.

The archive walk reports zero projects on C and D and it timed out on F.

## The repair

Three source changes, all owned by popit-shell.

Add the missing names to the roster.

Add the home folder as a third root, so `ala-cities` resolves.

Fix the archive detector, so a drive that yields zero projects while.

Holding checkouts is named as a limit.

Today it is recorded as a reading.

Each of those is a source change in that project.

This record applies none of them, and none of them is a documentation task.

## Correction, 2026-11-29: the archive class

The earlier reading stopped at three source lists.

It did not sweep the archive class the owner named.

The archive probe now reads 1,035 archives across the same drives.

It classifies 33 as family archives, 625 as third-party references, 362 as unreadable and 13 as unknown projects.

Two are empty.

The family archives include ala-system backups, AWA3D, Bonsai-demo, AWSO_BSPT-main, reference.zip and portal_rust.

The full rows are `docs/family-archives.json`.

The canonical roster is `docs/FAMILY-PROJECT-AUDIT.md`.

It records 55 owner projects and six excluded third-party checkouts.

The archive-only projects are separate rows in every AGENTS block.

`<legacy-home>` is the owner's older account, not another person's profile.

The family CSDK checkouts are not the official CSDK.

Primelock addons are staged in the Project8Staging Reduced_CSDK_10 tree.

The earlier counts remain as history.

The new counts replace the roster reading.

A path under `<drive-F>` or `<home>` is a drive placeholder, not a literal Windows path.
