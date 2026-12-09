# Bonsai 2 27B + Cactus Needle 3 Local Agent System

## Purpose

Build a local Windows 11 agent stack in which:

- **Bonsai 2 27B** is the primary reasoning/planning model.
- **Cactus Needle 3** is the structured tool-routing / tool-call model.
- A **custom Python harness** owns tool execution, state, permissions, retries, loop limits, logging, and the contract between the two models.
- **llama-server** serves Bonsai over localhost.
- Needle 3 runs through its native Python runtime, not through llama-server.
- The system must be designed so the primary model cannot accidentally trap itself in an uncontrolled tool loop.
- The system should be usable from VS Code and from a CLI, with browser/GUI tools added later.

This document is intended to be handed to another frontier coding agent as the implementation specification.

---

## 1. Target machine

### Primary workstation

- OS: Windows 11
- GPU: NVIDIA RTX 2070 Super, 8 GB VRAM
- CPU: AMD Ryzen 5 5600G
- RAM: 16 GB
- Working directory: `C:\Users\ala\Bonsai-demo`

### Secondary server

- Dell PowerEdge R710
- 32 GB RAM
- No GPU

Do not assume the R710 has more than 32 GB RAM or that it has a usable CUDA GPU.

The R710 can later host low-priority services, databases, queues, document indexing, or other CPU-oriented infrastructure.

The 2070 Super is the machine that should carry the heavy local LLM workload.

---

## 2. Existing Bonsai installation

### llama-server

Expected executable:

```text
C:\Users\ala\Bonsai-demo\llama.cpp\build\bin\Release\llama-server.exe
```

### Bonsai model

```text
C:\Users\ala\Bonsai-demo\Bonsai-2-27B-PTQ1_0-CRACK.gguf
```

### Optional vision projector

```text
C:\Users\ala\Bonsai-demo\Ternary-Bonsai-2-27B-mmproj-Q8_0.gguf
```

The initial architecture should run Bonsai without the vision projector.

Vision can be attached later as a separate capability/model so it does not complicate the tool-routing path.

### Network endpoint

```text
http://127.0.0.1:8080
```

The harness should communicate with Bonsai through localhost only.

---

## 3. Required Bonsai server behavior

Launch Bonsai from a PowerShell script.

Do **not** require the operator to paste a giant command manually.

Important current settings:

```text
context: 65536
KV cache K: q4_0
KV cache V: q4_0
gpu layers: 99
flash attn: on
parallel: 1
jinja: on
thinking: disabled
```

A known-good direct invocation uses:

```powershell
$model = "C:\Users\ala\Bonsai-demo\Bonsai-2-27B-PTQ1_0-CRACK.gguf".\build\bin\Release\llama-server.exe `
 -m $model `
 --host 127.0.0.1 `
 --port 8080 `
 -ngl 99 `
 -fa on `
 -c 65536 `
 --cache-type-k q4_0 `
 --cache-type-v q4_0 `
 --parallel 1 `
 --temp 0.7 `
 --top-p 0.95 `
 --top-k 20 `
 --min-p 0 `
 --jinja `
 --reasoning-budget 0 `
 --reasoning-format none `
 --chat-template-kwargs '{"enable_thinking": false}'
```

### PowerShell quoting requirement

The JSON passed to `--chat-template-kwargs` must arrive at `llama-server.exe` as a valid JSON object string.

Do not manually add backslashes as though PowerShell used `\` to escape quotes.

A robust approach is to let PowerShell generate the JSON:

```powershell
$ChatTemplateKwargs = @{ enable_thinking = $false } | ConvertTo-Json -Compress
```

Then pass it as an ordinary argument:

```powershell
"--chat-template-kwargs", $ChatTemplateKwargs
```

The resulting argument should be equivalent to:

```text
{"enable_thinking":false}
```

This avoids the previous failure where the server received malformed JSON and reported `json.exception.parse_error`.

The launcher should be tested by actually starting the server through the `.ps1` file, not by assuming the shell quoting is correct.

---

## 4. Do not put Needle 3 inside llama-server

Needle 3 is a separate runtime/model family.

It is not a llama.cpp GGUF that should be attached to the Bonsai llama-server process.

The intended topology is:

```text
 +----------------------+
 | VS Code UI |
 | / local CLI / future |
 | GUI frontend |
 +----------+-----------+
 |
 v
 +----------------------+
 | Python Harness |
 | state + permissions |
 | loop guard + logging |
 +----+-------------+---+
 | |
 reasoning| |tool-call schema
 | |
 v v
 +----------------+ +----------------+
 | Bonsai 2 27B | | Cactus Needle 3 |
 | primary model | | tool router |
 | localhost:8080 | | native runtime |
 +-------+--------+ +-------+--------+
 | |
 +--------+----------+
 |
 v
 +---------------+
 | Tool executor |
 | Python funcs |
 +-------+-------+
 |
 v
 files / shell /
 browser / apps /
 MongoDB / APIs
```

The harness is the authority.

Neither model is the authority.

---

## 5. Division of responsibility

### Bonsai 2 27B: reasoning / planning

Bonsai should answer questions such as:

- What is the user actually trying to accomplish?
- What information is missing?
- What sequence of actions should be performed?
- What should be inspected before changing anything?
- Which tool category is appropriate?
- What should be verified after a tool runs?
- When should the system stop and ask the user?

Bonsai should **not** directly execute arbitrary tools.

It should produce a compact, machine-readable intent for the harness.

Example internal intent:

```json
{
 "goal": "understand repository and modify the README-related code safely",
 "next_action": "inspect_file",
 "target": "README.md",
 "reason": "Need the actual current contents before planning the modification"
}
```

The exact internal schema can be changed, but the core rule remains.

Bonsai proposes intent.

the harness decides whether to route that intent to a tool.

### Needle 3: structured tool routing

Needle should translate the harness's tool-oriented request into a valid structured tool call.

Needle 3's native Python API supports:

```python
needle.Needle(
 tools=tools,
 system=system_facts,
 weights=weights,
 tool_index_path=tool_index_path,
 buffer_size=65536,
)
```

and its `run()` API performs a complete tool loop, while.

`complete()` exposes one structured turn at a time.

The implementation should initially use **`complete()` manually** so the outer harness owns the loop and safety controls.

citeturn583156search0turn267202search1

Needle 3 returns structured JSON including fields such as `function_calls`, `reasoning`, and.

`confidence`.

unsupported requests can return an empty call list rather than inventing a tool.

citeturn583156view0turn267202view0

### Harness: authority

The harness owns:

- session state
- tool registry
- tool permissions
- tool argument validation
- tool execution
- result normalization
- confirmation policy
- maximum tool-call iterations
- timeout policy
- cancellation
- logs
- persistence
- recovery after errors
- model routing

---

## 6. The critical anti-loop architecture

The previous failure mode was effectively:

```text
Bonsai -> "I should read README.md"
 -> tool call
 -> runtime info
 -> same intent again
 -> runtime info
 -> same intent again
 ->...
```

Do not solve this by disabling tools.

That only makes the agent unable to accomplish tool-using tasks.

Instead, make tool execution **stateful, bounded, and idempotence-aware**.

### Required loop guard

Every agent run must have:

```text
max_model_turns
max_tool_calls
max_repeated_action
max_same_tool_same_args
per_tool_timeout
whole_run_timeout
```

Recommended starting values:

```text
max_model_turns = 24
max_tool_calls = 24
max_repeated_action = 2
max_same_tool_same_args = 2
per_tool_timeout = 60 seconds
whole_run_timeout = 15 minutes
```

These are starting safety values, not sacred constants.

### Action fingerprinting

Before executing a tool, compute a canonical fingerprint from:

```text
tool name + normalized arguments
```

Example:

```text
read_file:{"path":"README.md"}
```

If the same fingerprint repeats without a materially different state transition, do not execute it indefinitely.

Return a structured result such as:

```json
{
 "ok": false,
 "error": "loop_guard",
 "message": "The same tool call was requested repeatedly without a new state change."
}
```

Then route back to Bonsai with the loop-guard event and require it to choose a different action or stop.

---

## 7. Tool result contract

Every tool should return a normalized structure.

Minimum shape:

```json
{
 "ok": true,
 "tool": "read_file",
 "data": {},
 "summary": "README.md contains 812 lines",
 "state_change": false,
 "artifacts": [],
 "error": null
}
```

On failure:

```json
{
 "ok": false,
 "tool": "read_file",
 "data": null,
 "summary": null,
 "state_change": false,
 "artifacts": [],
 "error": {
 "code": "FILE_NOT_FOUND",
 "message": "README.md does not exist"
 }
}
```

The harness must never feed raw terminal spam directly into the models when a concise structured result will do.

---

## 8. First tool set

Start small.

Do not expose the entire computer immediately.

### Phase 1 tools

1.

`list_directory(path)`

2.

`read_file(path)`

3.

`write_file(path, content)`

4.

`patch_file(path, patch)`

5.

`run_command(command, cwd, timeout)`

6.

`git_status(cwd)`

7.

`git_diff(cwd)`

8.

`git_log(cwd, limit)`

Each tool must:

- use strict argument schemas
- normalize paths
- enforce an allowed workspace root
- return compact structured results
- log start/end/failure
- have a timeout
- avoid hidden side effects

Do not give a generic unrestricted `execute_anything()` tool to Needle.

Prefer one tool per concrete action because.

Needle's documentation explicitly recommends narrow tools with clear descriptions rather than broad catch-all tools.

citeturn583156view0

---

## 9. Workspace sandboxing

Initial allowed workspace:

```text
C:\Users\ala\Bonsai-demo
```

A tool attempting to access another location should be rejected unless a future explicit permission mechanism authorizes it.

Path normalization requirements:

- convert to absolute path
- resolve `..`
- reject paths outside allowed roots
- reject UNC/network paths initially
- reject device paths initially
- log normalized and original path

For shell commands, use a separate command policy rather than assuming path sandboxing is enough.

---

## 10. Command execution policy

The first implementation should distinguish:

### Safe-ish development commands

Examples:

```text
git status
git diff
git log
dir
python --version
pip --version
where python
pytest
```

### Potentially destructive commands

Examples include:

```text
del
rmdir
Remove-Item
format
git reset --hard
git clean
reg.exe
shutdown
```

These should require explicit confirmation or be disabled until a permission layer exists.

Do not attempt to infer that a dangerous command is safe merely because.

Bonsai requested it.

---

## 11. Needle 3 installation

Needle's current Python package is:

```powershell
python -m pip install cactus-needle
```

The package currently declares Python `>=3.9`.

The inference engine is fetched and cached on first use.

Windows x64 is among the supported native platform tags.

citeturn583156search3turn267202search0

Create an isolated environment for the harness rather than polluting the global Python installation:

```powershell
cd C:\Users\ala\Bonsai-demo
python -m venv.venv-agent.\.venv-agent\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install cactus-needle
```

Do not install the training dependencies unless fine-tuning Needle is actually required.

---

## 12. Needle 3 session management

Reuse one Needle agent instance for a conversation.

Recreating a new Needle object every turn destroys the intended conversational state.

Current documentation explicitly says repeated `complete()` calls on the same agent continue the conversation and that `reset()` clears history while.

Retaining the toolset.

citeturn267202search1turn267202search0

Therefore:

```text
one conversation
 -> one Needle instance
 -> many complete() calls
```

Create a new Needle instance when the toolset itself changes.

---

## 13. Needle tool routing strategy

For the first version, keep the toolset small.

Needle 3 can retrieve the best subset of tools when a larger catalogue is declared.

its current docs describe selecting the top five tools for a turn and persisting tool embeddings with `tool_index_path`.

citeturn583156search0turn267202search0

Use this later for a large catalogue, not as an excuse to expose hundreds of tools on day one.

Recommended future layout:

```text
tool catalogue
 |
 +-- filesystem
 +-- git
 +-- shell
 +-- browser
 +-- VS Code
 +-- MongoDB
 +-- media
 +-- game/dev tools
 +-- desktop GUI
```

Only activate the relevant domain-specific subset for a session.

Persist the Needle tool index at something like:

```text
C:\Users\ala\Bonsai-demo\agent_state\needle_tools.idx
```

---

## 14. Confidence handling

Needle 3 exposes a confidence field.

The documentation describes a threshold-based pattern where high-confidence calls may execute and uncertain calls can be escalated or confirmed.

citeturn583156view0turn267202search0

Initial policy:

```text
confidence >= 0.85
 execute automatically for low-risk read-only tools

0.60 <= confidence < 0.85
 send to harness confirmation policy

confidence < 0.60
 do not execute automatically
 return to Bonsai for clarification/replanning

no function_calls
 treat as "no tool selected", not as an error
```

These thresholds must be configurable.

Important.

Tuned Needle weights can have different confidence behavior.

the current documentation notes that confidence calibration is for the base model and tuned weights may report `None`.

Do not hard-code logic that assumes confidence is always numeric.

citeturn267202search0

---

## 15. Manual Needle loop implementation

Prefer `complete()` over `run()` initially.

Reason: Needle's `run()` can execute the full loop internally, but.

The goal here is to have the **outer harness** control the loop so it can enforce the same global limits on Bonsai planning and tool execution.

Needle's API explicitly supports one-turn `complete()` operation, including feeding tool results back through later turns.

citeturn583156search0turn267202search1

Conceptual loop:

```python
while not finished:
 intent = ask_bonsai_for_next_action(state)

 if intent says no action:
 finish

 needle_response = needle_agent.complete(tool_routing_prompt)

 calls = needle_response.get("function_calls") or []

 if not calls:
 return to_bonsai_as_no_tool_selected()

 for call in calls:
 validate_tool(call)
 enforce_permissions(call)
 enforce_loop_guard(call)
 result = execute_tool(call)
 record_result(result)
 feed_result_back_to_needles_session(result)

 update_state()

 if limits_exceeded:
 stop and surface a structured loop-limit event
```

The actual code should be written as a state machine rather than a giant recursive function.

---

## 16. Better contract between Bonsai and Needle

Do not send Bonsai arbitrary UI prose and then ask it to repeatedly rediscover what it was doing.

Use a compact action envelope:

```json
{
 "task_id": "uuid",
 "goal": "Inspect README.md and determine how the project is supposed to be launched",
 "current_state": {
 "cwd": "C:\\Users\\ala\\Bonsai-demo",
 "known_files": [],
 "recent_tools": []
 },
 "requested_action": {
 "type": "read_file",
 "target": "README.md"
 }
}
```

The harness can transform this into the narrowest possible Needle routing prompt.

After execution, feed back:

```json
{
 "task_id": "uuid",
 "action_result": {
 "tool": "read_file",
 "ok": true,
 "summary": "README.md read successfully",
 "data": {
 "path": "README.md",
 "content": "..."
 }
 },
 "state": {
 "cwd": "C:\\Users\\ala\\Bonsai-demo"
 }
}
```

Bonsai should then decide the next action based on the changed state.

---

## 17. README loop specifically

The known failure case was repeated attempts to access README/context.

The harness must mark successful reads as state facts.

Example:

```text
Before:
README.md = unknown

Tool:
read_file("README.md")

After:
README.md = known
README.sha256 = abc123...
README.bytes = 18421
```

If Bonsai requests the identical read immediately again, the harness should recognize that the requested state is already satisfied.

It can either:

1.

return the cached contents, or

2.

deny the duplicate call and report that README.md is already known.

Do not invoke the actual tool repeatedly merely because the model repeats itself.

---

## 18. State store

Use a local state directory:

```text
C:\Users\ala\Bonsai-demo\agent_state\
```

Suggested files:

```text
agent_state/
 sessions/
 logs/
 caches/
 permissions.json
 tool_registry.json
 needle_tools.idx
```

Store tool-call history in JSONL for easy inspection.

Example:

```text
2026-09-17T20:00:01Z tool_call read_file {"path":"README.md"}
2026-09-17T20:00:01Z tool_result read_file ok=true
```

Do not store secrets in ordinary debug logs.

---

## 19. Caching architecture

### What should be cached

Cache these separately:

```text
Bonsai model weights
Bonsai KV/prefix cache
Needle model weights
Needle native runtime cache
Needle tool embeddings/index
tool results that are explicitly safe to reuse
filesystem fingerprints
session metadata
```

### What must NOT be assumed shareable

Do not assume Bonsai's raw KV cache can be injected into Needle 3, or vice versa.

They are different model/runtime architectures.

Their internal states are model-specific.

The safe shared layer is:

```text
semantic state
structured tool results
stable prompt/state prefixes where the same model/runtime supports them
```

Do not design a cross-model raw-KV-sharing protocol unless the relevant runtime documents an explicit compatible interchange format.

### About “Cache 2 / cache 2”

The exact mechanism referenced by the two X posts was not independently recoverable from the linked posts during preparation of this document.

**Do not claim that a specific “Cache 2” mechanism is compatible until the frontier agent reads the actual post text or documentation.**

The implementation should therefore treat “Cache 2” as an optional optimization layer, not as a dependency.

The architecture remains valid without it.

If the referenced technique is a second model-specific cache, dual-layer cache, prefix cache, or another accelerator mechanism, evaluate it against these criteria:

```text
1. Is the cache tied to the same model weights?
2. Is it tied to the same tokenizer/chat template?
3. Is it tied to the same runtime/engine?
4. Can entries be invalidated deterministically?
5. Does it preserve correctness after tool-result changes?
6. Does it increase VRAM beyond the 8 GB budget?
7. Can it survive process restarts?
```

Any optimization that fails the correctness test stays disabled.

---

## 20. 8 GB VRAM budget strategy

The 2070 Super is the constrained resource.

Do not launch multiple heavy GPU LLMs just because they technically start.

Desired arrangement:

```text
RTX 2070 Super
 |
 +-- Bonsai 2 27B llama-server
 | heavy GPU workload
 |
 +-- optional small vision model only when memory allows

CPU/RAM
 |
 +-- Needle 3
 +-- Python harness
 +-- MongoDB/client
 +-- logs/state
```

Needle 3 is deliberately tiny compared with Bonsai and is intended for local tool calling/automation.

current project documentation describes it as an 8, 29 MB binary with multiple depth variants.

citeturn583156view0

Do not move Needle onto the GPU unless benchmarking shows a real benefit and VRAM headroom is verified.

---

## 21. Future vision model

Vision is intentionally separate.

Future topology can be:

```text
GUI/image input
 |
 v
small vision model
 |
 v
structured visual facts
 |
 v
Bonsai planner
 |
 v
Needle tool router
```

The vision model should not become another independent planner.

This keeps the system from having three competing agents deciding what the computer should do.

---

## 22. VS Code integration target

The first usable interface should expose:

```text
Chat / Task pane
----------------
User request
 |
 v
Bonsai planner
 |
 v
Needle router
 |
 v
Tool execution
 |
 v
Results
 |
 v
Bonsai verification
```

The VS Code extension/frontend should be a client of the harness, not the owner of the AI loop.

That makes it possible to later use the same backend from:

- VS Code
- terminal
- browser UI
- desktop GUI
- remote/local API

---

## 23. API boundary

Recommended local harness API:

```text
POST /v1/tasks
POST /v1/tasks/{id}/cancel
GET /v1/tasks/{id}
GET /v1/tasks/{id}/events
POST /v1/chat
GET /v1/health
```

For streaming, use Server-Sent Events or WebSocket later.

Initial task object:

```json
{
 "task_id": "uuid",
 "prompt": "Read README.md and tell me how this project should be started.",
 "cwd": "C:\\Users\\ala\\Bonsai-demo",
 "mode": "development"
}
```

---

## 24. Suggested repository structure

```text
C:\Users\ala\Bonsai-demo\
|
+-- llama.cpp\
+-- Bonsai-2-27B-PTQ1_0-CRACK.gguf
+-- Ternary-Bonsai-2-27B-mmproj-Q8_0.gguf
+-- launch-bonsai-agent.ps1
+|
+\-- agent\
 +-- pyproject.toml
 +--.venv\
 +-- src\
 | +-- app.py
 | +-- config.py
 | +-- state.py
 | +-- bonsai_client.py
 | +-- needle_router.py
 | +-- orchestrator.py
 | +-- loop_guard.py
 | +-- permissions.py
 | +-- tool_registry.py
 | +-- logging_utils.py
 | +-- tools\
 | +-- filesystem.py
 | +-- shell.py
 | +-- git.py
 | +-- browser.py
 | +-- vscode.py
 | +-- mongodb.py
 +-- tests\
 | +-- test_loop_guard.py
 | +-- test_filesystem_tools.py
 | +-- test_needle_router.py
 | +-- test_orchestrator.py
 | +-- test_permissions.py
 +-- agent_state\
 +-- sessions\
 +-- logs\
 +-- caches\
```

The server launcher can remain at the project root.

---

## 25. Configuration

Use one configuration file, for example:

```yaml
bonsai:
 base_url: http://127.0.0.1:8080
 timeout_seconds: 600
 temperature: 0.3

needle:
 generation: 3
 max_new_tokens: 512
 buffer_size: 65536
 tool_index_path: C:\\Users\\ala\\Bonsai-demo\\agent_state\\needle_tools.idx

limits:
 max_model_turns: 24
 max_tool_calls: 24
 max_same_action: 2
 per_tool_timeout_seconds: 60
 run_timeout_seconds: 900

workspace:
 roots:
 - C:\\Users\\ala\\Bonsai-demo

security:
 destructive_commands_require_confirmation: true
```

Use environment variables for secrets.

---

## 26. Required logging

At minimum log:

```text
timestamp
session ID
task ID
model
turn number
tool name
arguments hash
confidence
execution time
result status
state-change flag
loop-guard decision
```

Example human-readable event:

```text
[20:31:14] task=7af... turn=3 model=needle3
tool=read_file path=README.md confidence=0.97
ACTION=EXECUTE
RESULT=ok duration=0.12s state_change=true
```

For debugging, also provide a machine-readable JSONL log.

---

## 27. First implementation milestone

Do not build browser automation, GUI clicking, MongoDB control, or a giant tool registry first.

Milestone 1 must prove exactly this:

```text
User:
"Read README.md and summarize how to launch the project."

Bonsai:
identifies that README must be inspected

Needle:
produces a valid read_file call

Harness:
executes read_file exactly once

Bonsai:
receives the actual contents

Bonsai:
produces a final answer

Harness:
terminates
```

Acceptance criterion:

```text
No repeated README reads.
No repeated Runtime info calls.
No recursive uncontrolled tool loop.
The actual file contents reach Bonsai.
The final response is produced from real file contents.
```

---

## 28. Second milestone

Add file modification:

```text
"Change X in README.md."
```

Required sequence:

```text
read_file
 |
 v
Bonsai analyzes existing content
 |
 v
patch_file
 |
 v
git_diff
 |
 v
Bonsai verifies diff
 |
 v
final response
```

The agent should not write first and inspect afterward when inspection is required for safe editing.

---

## 29. Third milestone

Add controlled shell execution.

Example:

```text
"Run the project's tests and fix the failing test."
```

Expected behavior:

```text
inspect repo
 -> inspect test setup
 -> run tests
 -> parse failure
 -> modify code
 -> run targeted test
 -> run full tests
 -> inspect diff
 -> summarize
```

Every step remains visible in the event log.

---

## 30. Fourth milestone: browser/GUI

Only after filesystem and shell tools are reliable should browser/GUI tools be exposed.

Treat browser actions as stateful external-world operations, with stronger confirmation and idempotence rules than read-only filesystem calls.

Examples:

```text
open_url
find_text
click
type
upload_file
submit
```

Do not give the model a monolithic "control browser" tool.

---

## 31. MongoDB integration

MongoDB should be a tool domain, not a hidden dependency inside the reasoning prompt.

Future tools:

```text
mongodb_find
mongodb_find_one
mongodb_insert_one
mongodb_update_one
mongodb_delete_one
mongodb_aggregate
mongodb_create_index
```

Read operations can be automatic.

Writes/deletes should require explicit permission policy.

Never pass database credentials into Bonsai prompts.

The harness should own the MongoDB connection string and credentials.

---

## 32. Startup/resume-data project compatibility

This architecture is intended to support the larger project of building a structured personal/startup intelligence system.

Potential future domains:

```text
public web information
account data
code repositories
projects
social/creator activity
portfolio artifacts
resume evidence
skills inventory
startup ideas
business research
```

Do not scrape or ingest everything blindly.

Create explicit source connectors and provenance records.

Every extracted fact should retain:

```text
source
retrieved_at
source_type
confidence/provenance
raw reference
normalized value
```

Use MongoDB to store structured records later.

---

## 33. Safety / permission model

Use three permission classes:

```text
READ
WRITE
EXTERNAL_ACTION
```

Examples:

```text
read_file READ
list_directory READ
git_diff READ
write_file WRITE
run_tests WRITE-ish / execution
send_message EXTERNAL_ACTION
publish_post EXTERNAL_ACTION
delete_file WRITE / destructive
```

The harness decides whether an action is allowed.

The model cannot upgrade its own permission level by wording the prompt differently.

---

## 34. No agent-within-agent recursion

Do not let Bonsai call a tool whose implementation launches another autonomous frontier model unless that nested model has a documented reason to exist.

Avoid this pattern:

```text
Bonsai
 -> generic agent tool
 -> another agent
 -> another agent
 -> tool
```

Prefer:

```text
Bonsai
 -> concrete intent
 -> Needle structured call
 -> deterministic tool
```

A second reasoning model can be introduced later only for a specific bounded role.

---

## 35. What to do when a tool fails

Do not immediately retry blindly.

Return:

```json
{
 "ok": false,
 "retryable": false,
 "error_code": "...",
 "message": "...",
 "suggested_next_action": "..."
}
```

Examples:

- File missing: usually non-retryable. inspect directory or ask user.
- Temporary network failure: retryable with backoff.
- Permission denied: non-retryable until permission changes.
- Invalid argument: route back to Bonsai/Needle with validation feedback.
- Loop guard: non-retryable for the same exact action.

---

## 36. Cancellation

The user must always be able to stop the run.

Cancellation must propagate through:

```text
UI
 -> harness
 -> current tool
 -> model request
```

Long shell processes need subprocess termination logic.

Do not wait until a 15-minute timeout to recover from an accidental loop.

---

## 37. Health endpoint

Provide:

```text
GET /v1/health
```

Return something like:

```json
{
 "ok": true,
 "bonsai": {
 "reachable": true,
 "url": "http://127.0.0.1:8080"
 },
 "needle": {
 "loaded": true,
 "generation": 3
 },
 "workspace": {
 "root": "C:\\Users\\ala\\Bonsai-demo"
 }
}
```

---

## 38. Testing strategy

Write unit tests before exposing the agent to destructive tools.

### Loop tests

Test:

```text
same tool + same args twice
same tool + same args three times
successful state transition then same tool
failed tool repeated
model emits no tool
model emits unknown tool
model emits malformed args
```

### Permission tests

Test:

```text
read allowed
write blocked when policy disabled
destructive shell blocked
external action requires confirmation
path outside workspace rejected
```

### Integration test

Use a temporary test directory with:

```text
README.md
src/example.py
```

Ask the agent to inspect, modify, and verify them.

Never use the production workspace for automated destructive tests.

---

## 39. Performance instrumentation

Measure separately:

```text
Bonsai request latency
Bonsai prefill
Bonsai decode
Needle routing latency
Needle tool execution time
filesystem time
shell time
whole-task wall time
VRAM usage
system RAM usage
```

Do not optimize based on perceived speed alone.

The main question is whether the extra model routing actually reduces repeated work and improves tool reliability.

---

## 40. Implementation order for the frontier coding agent

Execute in this order:

### Step 1

Inspect the existing `Bonsai-demo` directory and existing launcher.

Do not delete working components.

### Step 2

Repair/replace `launch-bonsai-agent.ps1` so it starts the known-good Bonsai configuration through PowerShell and has robust JSON argument handling.

### Step 3

Create the isolated Python environment under `agent\.venv` and install `cactus-needle`.

### Step 4

Create a minimal Needle 3 test that demonstrates:

```text
read_file tool
-> valid function call
-> deterministic function execution
-> result fed back with complete()
```

### Step 5

Implement the tool registry and normalized result schema.

### Step 6

Implement the loop guard and state store before connecting Bonsai to the real filesystem tools.

### Step 7

Implement the Bonsai client.

### Step 8

Implement the orchestrator state machine:

```text
USER_INPUT
 -> PLAN
 -> ROUTE_TOOL
 -> VALIDATE
 -> EXECUTE
 -> RECORD
 -> VERIFY/REPLAN
 -> COMPLETE
```

### Step 9

Implement the README integration test.

### Step 10

Add VS Code-facing API.

### Step 11

Add git tools.

### Step 12

Add controlled shell.

### Step 13

Add browser/GUI tools.

### Step 14

Add MongoDB.

### Step 15

Only after the above works, investigate optional caching/acceleration techniques, including the exact "Cache 2" mechanism referenced by the external posts.

---

## 41. Hard requirements for the resulting system

The frontier agent must not declare the project complete unless all of these are true:

- [ ] Bonsai launches from PowerShell script.
- [ ] Bonsai remains the primary reasoning model.
- [ ] Needle 3 runs through its native runtime.
- [ ] Needle 3 is not incorrectly shoved into llama-server.
- [ ] The harness owns tool execution.
- [ ] Tools remain enabled.
- [ ] The actual README contents can reach Bonsai.
- [ ] Repeated identical tool calls are bounded.
- [ ] Tool results are structured.
- [ ] Workspace access is sandboxed.
- [ ] Dangerous shell/file operations have permission gates.
- [ ] A user can cancel a run.
- [ ] Logs expose every model/tool step.
- [ ] Needle sessions are reused across a conversation.
- [ ] Tool embeddings can later be persisted with `tool_index_path`.
- [ ] No cross-model raw-KV sharing is assumed.
- [ ] The first integration test completes without an agent loop.
- [ ] The architecture remains usable without any optional "Cache 2" optimization.

---

## 42. Official references

Needle 3 product/docs:

- https://cactuscompute.com/needle

Needle Python API documentation:

- https://github.com/cactus-compute/needle/blob/main/doc/apis.md

Needle project repository:

- https://github.com/cactus-compute/needle

Needle Python package metadata:

- https://github.com/cactus-compute/needle/blob/main/pyproject.toml

Needle current reference documentation:

- https://www.cactuscompute.com/blog/needle-python-docs

Use the upstream documentation as the authority for current API names and runtime behavior.

Re-check it before changing implementation assumptions because this project is actively evolving.

---

## 43. Final instruction to the frontier coding agent

You are implementing this system on the user's actual Windows machine.

Do not replace working components with abstract examples.

Do not respond with pseudo-code when a real file/script is required.

Do not disable tools merely to hide agent loops.

Do not create an uncontrolled autonomous recursion loop.

Do not assume undocumented KV-cache sharing between Bonsai and Needle.

Do not expose arbitrary unrestricted computer control as one giant tool.

Build the smallest reliable end-to-end path first:

```text
User
 |
 v
Bonsai 2 27B
 |
 v
Harness intent/state
 |
 v
Needle 3 structured tool call
 |
 v
Validated tool
 |
 v
Real result
 |
 v
Bonsai verification
 |
 v
Final response
```

The system should fail safely, make progress visibly, and.

Stop when progress is no longer occurring.
