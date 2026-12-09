# Production path map

The graph below is the family path RESTORE-0001 must trace.

Each edge carries the state it holds today.

No edge is drawn as working unless a call site and a consumer were both read.

```
 ingress session (Freebuff)
 | unknown: not a residency, not an authority
 v
 resident identity................................. not-implemented
 | a name string in civilians.json
 v
 System-1 decide and gate.......................... present-partial
 | civilian_features.py, call driven
 +--> Laya question and ballot................ present-disconnected
 | voxel-von -> voxel-mcp -> no consumer
 +--> Von or classifier reading............... refused
 | calibration 0.8235 against 0.8824
 v
 Axis authority.................................... present-partial
 | requestTicket in server/axis.mjs
 v
 CUA driver execution.............................. blocked
 | no driver registered, source-edit refused driver-unknown
 v
 body adapter...................................... present-partial
 | AgentMind tick, Node body operation layer
 v
 postcondition readback............................ present-disconnected
 | verify accepts an owner boolean
 v
 evidence ledger................................... present-partial
 | append only rows in both trees
 v
 package, stream and client admission.............. designed-only
 | identity, signature, admission, mount, witness
 v
 client witness on the desk........................ blocked
```

## The edges that decide the campaign

`resident identity` is the first edge and it is absent.

Every later edge is therefore reached by a name string, not by a durable resident.

Campaign invariant 2 cannot be tested past this point.

`Axis authority` to `CUA driver execution` is the second.

The ticket path exists and refuses cleanly.

The live Axis reports drivers empty, tickets zero and receipts zero.

A refusal is a real reading, and.

It is the reason no source edit in this campaign has a receipt.

`postcondition readback` is the third.

`verify` takes a boolean from the owner instead of reading the artifact.

A stage that cannot measure cannot grade the stage before it.

`client witness` is the fourth, and it depends on the desk.

The desk was not listening on its loopback ports when this record was written.

That is `absent`, not `refused`.

## What the map is not

It is not a runtime trace.

Every edge above was read in one of three ways.

It came from source at a pin, from a probe reading, or from a campaign baseline record that names its own source.

No edge was observed executing.

It is not complete.

Seven projects in `docs/source-and-owner-map.md` sit outside the prose roster, and their edges are `unknown`.

The next discriminating action for each is named in its status row.
