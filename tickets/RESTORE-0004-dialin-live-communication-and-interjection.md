# RESTORE-0004, Dialin live communication and owner interjection

**State:** dependent campaign workstream

## Objective

Make Dialin a truthful live communication surface for actual persistent civilians, not a simulated roster attached to a queued TTS/chat widget.

## Required participant model

Represent civilian identity, authenticated live session, harness, model provider, CUA driver/worker, body adapter, voice profile and client surface separately.

A seeded/registered/offline identity is not an active speaker.

Driver/model names must never be rendered as civilians merely because a voice profile exists.

## Required media and argument behavior

- live audio events/chunks with speaker identity and timestamps.
- transcript segments tied to the same audio event stream.
- spectrogram data synchronized to the actual audio, not decorative animation.
- natural language turns from the resident's own memory/history/state.
- multi-resident discussion with actual disagreement and attributable turns.
- owner interjection as an ordered durable event.
- an interjection can affect the argument without force-cutting current speech or cancelling an underlying task.
- reconnection resumes the same conversation and work state without manufacturing a new resident.

## Exit evidence

Real source/stream path, actual audio capture/playback, measured synchronization, speaker attribution, transcript alignment, event persistence, reconnect test and a recorded owner-interjection scenario demonstrating that existing work survives.

A queued WAV artifact, placeholder speaker list or static waveform is not a pass.
