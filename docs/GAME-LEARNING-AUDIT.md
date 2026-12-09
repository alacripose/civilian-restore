# Game learning audit

Generated 2026-11-29T03:13:08+00:00.

| Reading | State | Detail |
|---|---|---|
| inventory | present | 17 row(s), 0 missing |
| cleanliness | clean | 0 finding(s) |
| freshness | current | 0.0 h |
| driver | connected | Axis/Mongo caller |
| hygiene | clean | 0 path(s), 0 secret(s) |
| episodes | absent | 0 valid, 0 invalid |
| store | held | 0 episode(s), receipt sha256:8fd30a41b248b66e32f8dae1cbabb9ae802d6b2106c2883a90efa683df57579e, age 0.3 s |

## Metrics

| Metric | Value | Sample | State |
|---|---|---|---|
| `task_success` | None | 0 | unmeasured |
| `decision_calibration` | None | 0 | unmeasured |
| `learning_gain` | None | 0 | unmeasured |
| `data_quality` | None | 0 | unmeasured |
| `action_cost` | None | 0 | not-computable |
| `safety_refusal` | None | 0 | not-computable |
| `continuity` | None | 0 | not-computable |

## Source lineage

| Label | Owner | State | Pin |
|---|---|---|---|
| `laya-cua-agent` | `laya-cua-agent` | present | `none` |
| `laya-typed` | `shploingus-clean` | present | `4681e1808eeaaab16359779df3724999807c9f2f` |
| `von-classifier` | `shploingus-clean` | present | `4681e1808eeaaab16359779df3724999807c9f2f` |
| `von-directory` | `von-directory` | present | `none` |
| `deadlock-model-forge` | `deadlock-model-forge` | present | `3675b791c865d6685cadd35aab8ed993915dd018` |
| `mc3-client13` | `mc3-client13` | present | `4c01b774594b5abb7835082e4874f4e2fa88bb89` |
| `mongo-store` | `secure_shell_v2` | present | `e401698344b417877bb6b905fce5104d5175d747` |
| `axis` | `secure-shell` | present | `6191703720de610d105c923f1613ec58464a6273` |

## Refusals

- `deadlock-body-caller-absent`
- `deadlock-cua-caller-absent`
- `episode-admission-absent`
- `episode-export-absent`
- `heredoc-enforcement-absent`
- `von-cua-link-absent`
- `von-server-not-classifier`

## Store

State `held` with Axis receipt `sha256:8fd30a41b248b66e32f8dae1cbabb9ae802d6b2106c2883a90efa683df57579e` at age 0.3 s.

| Collection | Documents |
|---|---|
| `game_episodes` | 0 |
| `game_measurements` | 0 |
| `game_lessons` | 0 |

## Limits

This probe reads the integration rows, an optional episode export and the family source labels.

It does not open Mongo, call Axis, run a CUA driver or measure a live Deadlock episode.

A planned measurement is not an admitted Mongo document.
