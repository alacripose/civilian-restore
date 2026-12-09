# Civilian scope sweep, 2026-11-29

Source: the live desk register `GET /api/toast/civilians/scope` (`popit.civilian-scope/1`).

Counts as served: {"blocked": 27, "designed": 2, "owed": 1, "partial": 11, "total": 54, "wired": 13}.

Rows read: 54.

| group | id | status | blocker |
|---|---|---|---|
| being | `being-record` | blocked | CIVILIANS §2 measures a being as only a free-text Grant name. no being record kind exists. |
| being | `durable-identity` | blocked | No AgentId/identity record is built. Popit's lane identity is a name string in civilians.json. |
| being | `affect-wheel` | partial | Popit implements six primaries, six secondaries each and one tertiary per secondary (36 paths). it stores no radius, drift, band or cause references. |
| being | `gender-species-lifecycle` | blocked | V4 §7.1 states the gender vocabulary and semantics are not defined by the inspected materials. no species or lifecycle record exists. |
| being | `incarnation` | blocked | No citizen record and no incarnation path exist. the god returns to the outside view only in prose. |
| being | `cells-and-lines` | designed | The desk already draws lines between lanes, but no record calls a lane a cell or a line a line. the vocabulary lives in the brief and not in the data. |
| life | `five-needs` | wired | |
| life | `needs-first-care` | wired | |
| life | `failure-ladder` | wired | |
| life | `extended-needs` | blocked | C9 declares only food, rest, warmth, health and shelter. no social or purpose provider exists. |
| life | `work-lifecycle` | wired | |
| life | `life-steps` | wired | |
| life | `death-corpus` | blocked | No death event, corpse record, court finding or deathcare service exists. C9 has a dead condition only. |
| life | `violence-court` | blocked | No act vocabulary, court, finding or relation record exists. the bridge tools only read and show. |
| life | `ensoulment` | blocked | CIVILIANS §2 says von exists as prose only. nothing is ensouled. Popit voice profiles are not a soul. |
| life | `soul-consent` | blocked | No soul record, release event, consent or rite exists. the ledger only audits soul-energy conceptually. |
| life | `corruption-effigies` | owed | The family explicitly marks corruption/effigies unmodelled and awaiting a later owner pass. |
| life | `gaia-ecology` | blocked | No Gaia process, decomposer, rot or ecology layer exists in Popit or the measured family slice. |
| life | `retirement` | partial | Retirement is recorded on the desk and an operation on a retired lane answers with work_allowed false, keeping grade and contracts. Nothing schedules a civilian's own retirement an |
| life | `cadence-ticks` | partial | `life_tick` decays needs when a call happens to arrive. nothing advances a civilian's record on its own cadence, so an idle lane simply stops living. |
| life | `materials` | blocked | Work counts planned, declined and completed jobs. no material is consumed, produced or tracked, so a deliverable costs nothing. |
| memory | `memory-working` | blocked | Popit has a conversation archive, not a typed working-memory record with intentions and conflicts. |
| memory | `memory-episodic` | blocked | Archive rows are not an episodic memory. no location, participant set, causal outcome or correction path exists. |
| memory | `memory-semantic` | blocked | No belief store or revision history exists. the decision ledger is not a world belief model. |
| memory | `memory-procedural` | blocked | C9 records work counts and completed ids, not validated motor schemas or skill preconditions. |
| memory | `memory-social` | blocked | No relationship, promise, debt, trust or reputation record exists. contacts are an address book. |
| memory | `memory-autobiographical` | blocked | No identity-relevant event sequence or episode reference exists. |
| memory | `per-lane-memory` | partial | Lane identity, decisions and needs are separate, but there is no per-lane episodic or semantic history. |
| memory | `learning-tree` | blocked | `apprenticeship` names the transfer. there is no tree of prerequisites, no node state and no verified completion that unlocks the next node. |
| social | `relations` | blocked | No relation record exists. violence and obligations are not modelled. |
| social | `commitments` | blocked | No promise or commitment record exists. a call wish is not a social obligation. |
| social | `social-contract` | partial | Popit has the seven governance fields but not parties/roles, region, action vocabulary, ownership, expiry/renewal, breach or termination. |
| social | `subcontract-narrowing` | blocked | No parent contract, child contract or narrowing check exists. the seven-field route has no hierarchy. |
| social | `office` | blocked | No office record, term, vacancy, suspension or retirement path exists. |
| social | `apprenticeship` | blocked | The family explicitly names apprenticeship and tutoring as missing. no task or verification exists. |
| social | `speech-acts` | blocked | Popit sends free text through voice/call. there is no closed GREET/INFORM/WARN/REQUEST/... act set with validation. |
| social | `organization` | blocked | `office` covers a single holder and term. there is no organization record with membership, rule, jurisdiction or a way for a group to act. |
| governance | `confidence-gate` | wired | |
| governance | `decision-ledger` | wired | |
| governance | `typed-choice` | wired | |
| governance | `noul-condition` | wired | |
| governance | `ordinal-score` | wired | |
| governance | `duration-chain` | wired | |
| governance | `closed-world` | wired | |
| governance | `deterministic-verification` | partial | verify accepts the owner's `passed` boolean. it does not run a machine check over an artifact. |
| governance | `mood-after-work` | designed | The feature row exists, but no route records a post-work affect transition or its causes. |
| governance | `ticket-evidence` | partial | Popit records a contract and call/archive rows, but has no ticket, validation or season hierarchy. |
| governance | `resume` | partial | Resume is derived from contracts that name their lane, with evidence, grade and retirement. No page draws it and no contract is refused for a lane that never named it. |
| governance | `graduation` | partial | A promotion is recorded only with named evidence and refuses to move backwards, and `graduated` is the last grade queue. What observations earn a grade is still undecided, so no th |
| call | `envelope` | wired | |
| call | `remote-transport` | partial | The page can name an HTTPS bridge, but the host must run the companion or expose CORS/TLS. GitHub Pages cannot execute serve.py. |
| call | `user-enrollment` | blocked | Trust requires the host operator to run `envelope.py trust`. The page can generate/load a package but cannot request enrollment. |
| call | `remote-audio` | blocked | Phone audio is a local HTTPS WAV upload. There is no remote WebRTC/relay audio path from the published page. |
| call | `agent-to-agent` | partial | The signed join and turn/say/leave protocol is wired. two remote machines and a public TLS origin are not yet tested. |
