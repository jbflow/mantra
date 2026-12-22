# Architecture overview

## Current runtime flow

```text
Microphone / text / MIDI
          |
          v
Mantra frontend (browser; hosted static web app)
  - input, UI, speech choice, workflows
  - imports Mantra Engine in-process
  - owns WebSocket client
          |
          | transcript + synchronized Live state
          v
Mantra Engine (TypeScript library)
  - rule-based natural-language parsing
  - context / Last Musical Object (LMO)
  - MIP validation and normalization
          |
          | validated MIP intents over WebSocket
          v
Mantra Remote Script (inside Ableton Live)
  - reads Live state
  - dispatches implemented handlers
  - returns acknowledgements, results, and state
          |
          v
Ableton Live session
```

The Engine does not run as a separate server and does not own network transport. The frontend
directly connects to the Remote Script. The Remote Script binds its socket to all IPv4 interfaces
(`0.0.0.0`) on the first available port from `39031` to `39038`, so devices on the local network can
reach it. It checks the request origin as defense in depth, but origin is not authentication. The
frontend is authenticated by pairing (a six-digit code) or by a remembered browser's key.

## Responsibilities

- **MIP** is the typed, versioned, DAW-agnostic contract for expressing what should happen.
- **Mantra Engine** interprets text, resolves context using Live snapshots, and creates validated
  MIP intents. Its production natural-language parser is rule-based.
- **Frontend** handles presentation, voice/text input, MIDI, and workflow UI. It synchronizes Live
  state with the Engine and sends intents directly to the Remote Script.
- **Remote Script** runs inside Live, collects session state and executes supported intents through
  Ableton's API.
- **LiveAPI-mock** and the Docker suite exist only for development/testing; they are not in the
  runtime path.

## Data flow and boundaries

Speech recognition produces a transcript for the Engine; neither Web Speech nor Whisper is an LLM
dependency of the Engine. The Engine's parser validates intent structures against MIP v0.3. The
frontend sends validated intents through its existing WebSocket integration. The Remote Script
handles its Python-side protocol and Ableton execution; it does not import the TypeScript MIP
package.

The browser receives session snapshots from Live. The Engine uses them for object resolution and
context; these snapshots are not a separate database or cloud service. The Remote Script's socket
listener is reachable by devices on the local network, and it is not a cloud service.

## Testing boundary

The automated pipeline runs the MIP, Engine, frontend, mock, and Remote Script test suites. The
Remote Script tests import `LiveAPI-mock`, an offline API approximation. The mock has hand-written
behavior for common objects and generic behavior elsewhere. It cannot verify Live's actual API
behavior, UI preferences, callback timing, or command results. An end-to-end check must still be
performed in Ableton Live.

See the [ecosystem and dependency reference](ECOSYSTEM.md) for repositories, test infrastructure,
speech choices, data sources, and network dependencies.
