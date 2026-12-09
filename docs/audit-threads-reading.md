# Audit thread reading

The owner supplied one thread file that carries the account of the Popit drift and an external model audit of the same repositories.

This record states what the artifact is, what the dictionary audit measured on it, and.

Which of its claims the family evidence already supports.

## Artifact receipt

| Field | Value |
|---|---|
| Artifact | `audit-threads.md` |
| Bytes | 56481 |
| Physical lines | 922 |
| Encoding | UTF-8, no replacement characters |
| SHA-256 | `cfdd32d95fab2068163507193a7d4b0a6cd6b8b1df3e969ba4a9c7d9434c2153` |
| Line intervals read | 1 to 922, the whole file |
| Sentence count | 486 |
| Word count | 7989 |

A80 asks for a 922 line transcript to be recorded as a chat rendering rather than as a verified file.

This artifact is 922 lines.

That match is worth stating and it is not proof of identity.

The issue text names the line count of its own paste and no digest.

This record does not claim the two are the same artifact.

## The measured reading

`probes/dictionary_audit.py text` applies the family checker's own rules.

The paragraph splitting and the 24 word budget live in one shared module, `tools/prose_assert.py`.

So do the `prose_rules` and `bans` calls and the two document exemptions.

The gate, the repair tool and this probe all import it.

A rule change lands in one place, and the three readings cannot drift apart.

| Reading | Value |
|---|---|
| Paragraphs measured | 416 |
| Findings | 84 |
| Rule instances | 106 |
| Absolute paths | 0 |
| Screen | `held`, 0 failures |

The rules those findings name, with the number of findings that carry each one.

`em-dash` appears in 24.

`sentence-budget` appears in 61, at lengths from 25 words to 138.

Six word rules account for 13 findings, four phrase rules for 6, and.

Two structure rules for 2.

The probe output names each rule exactly.

This record does not reproduce the refused wording inside its own prose, because.

Doing that would raise the same findings here.

Two statements keep this honest.

The artifact is a transcript, so its findings are held by declaration.

They are totalled separately from failures, never mixed into them.

The probe prints `docs_checked=21 held_files=1 held_findings=84 failures=0 suppressed=0`.

Its exit status follows the failure count alone.

The earlier figure of 455 was a raw occurrence count from a coarser instrument, and.

It is superseded here.

That instrument counted every dictionary term inside every sentence, including headings and table rows the checker never inspects.

It was wrong in both directions, so 455 is not a current finding count.

What the reading establishes is that the file carries no absolute path and no secret, so.

It is safe in a public repository.

Its 84 findings are the measured cost of preserving an owner's words verbatim, and.

They are reported rather than edited away.

## What the thread says, and what the family evidence shows

The thread makes two kinds of statement.

The owner describes the behaviour they see.

The external audit maps that description to source.

Both are treated as claims and checked against the pins already recorded here.

| Thread claim | Family evidence at the pin | State |
|---|---|---|
| The Settings package is a configuration authority, not a component library | Each app manifest declares an empty dependency list, and the shared client applies a theme only | confirmed |
| The registry holds dialin, settings and springboard only | The registry holds exactly those three names | confirmed |
| The package probe exercises DialIn alone | `tools/app_package_probe.py` tests one app | confirmed |
| A package can be signed while its UI audit is pending | The publisher signs with `pending`, and the verifier does not require a pass | confirmed |
| The icon and manifest sit outside the signed file set | The file list omits the PWA icon and manifest | confirmed |
| The model sees three tools, one action per CUA call | `cua_task`, `read_archive`, `run_debian`, with a one-action adapter | confirmed |
| Four fixed Windows drivers, serialized owner turns | Four identities, and owner turns serialized by a lock | confirmed |
| Civilian life ticks are manual, the background loop does not advance them | The loop repairs archives and probes a window | confirmed |
| The life engine is loaded from an external path | The adapter loads a module outside the repository | confirmed |
| DialIn long-polls 18 s, then waits 900 ms | The call client does exactly that | confirmed |
| The Shploingus classifier chain ends at a server nothing consumes | The crate's own audit says the chain ends there | confirmed |
| The Java resident does not call Laya or Von | The inspected path states no model participates | confirmed |
| `ala-cities` marks its classifier output not quotable | Calibration sits below the majority baseline and the flag is false | confirmed |
| The scope register holds 46 rows, 13 wired, 7 partial, 1 designed, 24 blocked, 1 owed | The register at `9301ee1` holds exactly that vector, and the pin holds 54 rows | resolved below: 54 is authoritative |

## The scope register count, resolved

Both figures come from the same file at two revisions, and.

Both were counted from the source rather than from a summary.

| Revision | Rows | wired | partial | designed | blocked | owed |
|---|---|---|---|---|---|---|
| `9301ee1` | 46 | 13 | 7 | 1 | 24 | 1 |
| `23dfd01`, the pinned `d02acf3` | 54 | 13 | 11 | 2 | 27 | 1 |

The 46 row vector at `9301ee1` matches the quoted split in all five positions.

So the transcript carried a true reading of an earlier revision.

It did not invent a number and it did not drift one.

The move from 46 rows at `9301ee1` to 54 rows at `d02acf3` is one commit, `23dfd01`.

Eight rows were added, none was removed and none changed status.

The additions are `resume`, `retirement`, `graduation` and `cadence-ticks` as `partial`.

They also include `organization`, `learning-tree` and `materials` as `blocked`, and `cells-and-lines` as `designed`.

The register cannot hide duplicates.

Its `_unique()` raises on a repeated id, and it returned 54 rows without raising.

Its `validate()` returned an empty error list.

So every blocked row names a blocker, every partial row carries a research question and every wired row names a surface.

The authoritative work list is 54 rows at `d02acf3`, schema `popit.civilian-scope/1`.

The 46 stays as the reading of `9301ee1` and it is not the current count.

`docs/contradictions-and-supersessions.md` row 5 carries the same resolution.

## What the thread adds that this campaign had not recorded

Three findings were not on the map before this read.

The first is that the icon and manifest stand outside the package integrity boundary.

That is a small fact with a large consequence.

A signed payload can ship a different launcher identity than the one its bytes cover.

The second is the external load of the life engine.

The adapter is versioned in Popit.

The engine it calls is not, so.

A receipt from that path cannot name the code that produced it.

The third is the thread's own statement of its limits.

It inspected source and did not run the suites, query the host or obtain an Axis receipt.

That is the same boundary this campaign records, and.

It means the thread and this map agree on what remains unwitnessed.

## Where the thread and this campaign differ on the order

The thread puts the app factory first, then the validation gate, then.

Orchestration, then streaming transport, then civilian cadence.

This campaign puts driver registration first.

The reason is measured rather than preferred.

A factory, a gate and an orchestrator all produce acts.

Every act in this family currently refuses by name, because no driver is registered.

Building those three first would produce three more mechanisms that pass their own tests and cannot be witnessed.

The two orders agree from the fourth item onward.

The thread's first three items are the same three changes this campaign files as T3, T1 and T6.

## What this does not establish

The thread is a model reading of source.

It is not a runtime witness.

No row in `docs/integration-status.jsonl` moves because.

Of it, and the count of witnessed layers stays at zero.
