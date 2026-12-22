# Mantra ecosystem and dependency reference

This guide maps the repositories and supporting technology currently present in the Mantra
workspace. "Runtime" means used by the user-facing application or Live integration. "Development"
and "testing" components help build or verify it but are not required when using the hosted app.

Repository links below currently point to `jbflow` because that is where the public component
repositories are hosted. The central documentation repository and any organization migration are
not implied by those links.

## Runtime components

| Component | Type and repository | What it does and how it fits | Setup / dependency notes |
| --- | --- | --- | --- |
| [Musical Intent Protocol (MIP)](https://github.com/jbflow/musical-intent-protocol) | Runtime contract and TypeScript package | Versioned schema, types, and validators for structured musical intents. The Engine validates against MIP v0.3; the frontend also imports the package. The Python Remote Script implements its own receiver and does not import this TypeScript package. | Package runtime dependency: Zod. TypeScript/npm build and test dependencies are development-only. See the [MIP README](https://github.com/jbflow/musical-intent-protocol/blob/main/README.md). |
| [Mantra Engine](https://github.com/jbflow/mantra-engine) | Runtime library imported by the frontend | Rule-based text interpretation, Live-state synchronization, Last Musical Object (LMO) context, intent validation/normalization, and execution context. It runs in the browser app process and creates MIP intents; it is not a server. | Node.js/npm for development; the library depends on MIP. Its tests use Node's test runner and `tsx`; build with `npm ci`, `npm test`, `npm run build`. See the [Engine README](https://github.com/jbflow/mantra-engine/blob/main/README.md) and [architecture](https://github.com/jbflow/mantra-engine/blob/main/Architecture.md). |
| [Mantra frontend](https://github.com/jbflow/mantra-fe) | Runtime browser app | Hosted UI, text/speech input, MIDI workflows, state display, and WebSocket client. Imports Engine and sends intents directly to the Remote Script. | Hosted at [mantra.taoflowaudio.com](https://mantra.taoflowaudio.com); users do not need to build it. Local development uses Node.js 20+ and npm. Direct dependencies include Next.js, React, React DOM, Engine, MIP, the optional Whisper library, the wake-word package, and `pako` (declared directly; no use was identified in the inspected application source). See the [frontend README](https://github.com/jbflow/mantra-fe/blob/main/README.md). |
| [Mantra Ableton Remote Script](https://github.com/jbflow/mantra-remote-script) | Runtime integration inside Ableton Live | Python control surface; reads session state, receives intents, runs handlers, and replies over a localhost WebSocket. Uses Live's bundled `_Framework`, `ableton.v2`, and `Live` APIs. | Install to `User Library/Remote Scripts/Mantra`, select it as Live's Control Surface, then connect the browser app. Its socket binds to `127.0.0.1` on ports 39031-39038. No separate Python or WebSocket package is declared for its runtime. See the [Remote Script README](https://github.com/jbflow/mantra-remote-script/blob/main/README.md). |
| Browser speech recognition | Optional runtime browser API | The frontend's Web Speech option uses `SpeechRecognition` / `webkitSpeechRecognition`; it captures microphone input and returns transcript segments/alternatives. | Built into supported browsers, not a Mantra package. Provider behavior and audio handling are browser-dependent and may involve external recognition services. Requires HTTPS for the hosted app and microphone permission. |
| Browser Whisper | Optional runtime package/model | The frontend can load `@huggingface/transformers` on demand and run the pinned English Whisper model locally in the browser. The Engine uses its transcript like other recognition input. | Model assets are fetched from Hugging Face and matching ONNX WebAssembly assets from jsDelivr when needed; browser cache/storage and local compute affect use. A model download is external network access; inference is in-browser. It is not a server-side/LLM API. |
| Bumblebee hotword package | Optional runtime package | `bumblebee-hotword` is dynamically imported by the frontend's `WakeWordDetector` for audio wake-word detection. It is distinct from speech-to-text and the Mantra wake-word research repo. | Declared as a Git dependency (`github:jaxcore/bumblebee-hotword`) and loads worker files from the frontend site. It uses microphone audio when enabled. Its own implementation and privacy behavior are governed by that dependency; review its source before relying on it. |
| [Hosted frontend](https://mantra.taoflowaudio.com) | Supporting service / deployment | Serves the browser app; the current runtime path does not show a Mantra application backend. | The frontend README describes static export and Cloudflare Pages settings, but no deployment workflow or Cloudflare config was found in the checked-out frontend. Hosting provider/configuration should therefore be treated as unverified. |

## NLP, speech, and privacy

### Production command interpretation

The current Engine uses local, rule-based NLP and MIP v0.3 validation. It does not call an LLM,
does not require a separate NLP API, and does not use the experimental classifier described below.
The Engine receives text/transcript and available Live state from the frontend.

### Speech input

- **Web Speech API:** Browser-native interface; available only where the browser implements it.
  Depending on browser/provider, speech audio may leave the device for recognition. Mantra does not
  control that service's data handling.
- **Whisper in the browser:** The frontend pins a Whisper model revision and runs the model using
  `@huggingface/transformers` plus ONNX WebAssembly. Model/runtime assets are downloaded from
  Hugging Face and jsDelivr when required. Transcription inference is local after download, but
  this option still has external download and browser-cache dependencies.
- **Wake-word detection:** The frontend uses the external `bumblebee-hotword` package, currently
  configured for supported bundled hotwords such as "bumblebee". It is not the wake-word model
  from the separate Mantra research project.
- **Feedback and text-to-speech:** Accessible result/error feedback has configurable none/minimal/
  detailed levels and off/ARIA/Web Speech delivery. Web Speech delivery uses the browser
  `speechSynthesis` API; ARIA delivery uses a live region that a screen reader may announce.

The project goal is local-first and privacy-conscious, but current speech alternatives are not
equivalent: Web Speech may use provider services; Whisper inference is local but needs model/runtime
downloads; wake-word behavior depends on an external package. Spoken feedback is delegated to the
browser/operating system, while ARIA feedback is exposed through the page's accessibility region.
Users should choose based on their browser, network, and privacy needs.

### Experimental NLP classifier

The local workspace contains a `mantra-nlp` 🐇 project with no configured Git remote or verified
public repository URL. It is a separate research experiment. It trains/evaluates a single-clause
classifier, currently limited to nine of 86 audited MIP actions. It predicts a `domain.action`
label, not slots or executable MIP. It is not imported by the production Engine/frontend and its
predictions do not enter the normal command path. It must not be presented as production NLP.

The experiment uses Python 3.11, PyTorch, Transformers, NumPy, ONNX, and ONNX Runtime. It downloads
a pinned public MiniLM checkpoint for training; training utterances are processed locally. Its
dataset retains source and review labels, and its own README documents known data limitations. See
the [experimental NLP README](https://github.com/jbflow/mantra-nlp) where access is available.

### Wake-word training project

[`mantra-wakeword` 🐇](https://github.com/jbflow/mantra-wakeword) is a separate **private** repository
for wake-word datasets, training/evaluation scripts, and a Python runtime detector. It is not a
dependency of the public app and is not the detector the current frontend invokes. Its files may
include audio/data that require careful privacy and licensing review; do not mirror or publish
those data without authorization.

## Development and testing infrastructure

| Component | Type and repository | Purpose / interactions | How to use |
| --- | --- | --- | --- |
| [mantra-docker](https://github.com/jbflow/mantra-docker) | Development and test orchestration | Docker Compose builds isolated test images from sibling checkouts. It runs suites for MIP, Engine, frontend, LiveAPI-mock, and the Remote Script. It is not a runtime topology and starts no Mantra services. | Requires Docker Engine, Docker Compose v2, and GNU Make. Put the required repos beside each other and run `make test`; see [test guide](https://github.com/jbflow/mantra-docker/blob/main/README.md). |
| [LiveAPI-mock](https://github.com/jbflow/LiveAPI-mock) | Test-only Ableton API mock | Importable Python `Live` package used by Remote Script tests. Generated API surface comes from third-party Live API stubs in [PhotonicVelocity/LiveAPI](https://github.com/PhotonicVelocity/LiveAPI); hand-written behavior covers common stateful objects. Generic methods/logs support the remaining API surface. It lets contributors test without launching Live; it is not Ableton Live. | `python -m pip install -r requirements.txt`, `python -m pip install -e .`, then `python -m pytest tests -v`. For mock test image: `docker build -t mantra-liveapi-mock . && docker run --rm mantra-liveapi-mock`. See [mock README](https://github.com/jbflow/LiveAPI-mock/blob/main/README.md). |
| Remote Script tests | Testing, in [mantra-remote-script](https://github.com/jbflow/mantra-remote-script) | `pytest` tests cover protocol handling, state reporting, socket limits, and action handlers against the `Live` mock. CI checks out a pinned LiveAPI-mock commit. | `make test-remote-script` from `mantra-docker/`, or run pytest with the mock on `PYTHONPATH`. Not a real Live integration test. |
| Component test suites | Testing, in each component repo | MIP uses Vitest/typecheck/lint/build; Engine uses Node tests/build; frontend uses Vitest/build; mock and Remote Script use pytest. GitHub Actions also run component CI. | See each component README and the commands in [Contributing](CONTRIBUTING.md). |
| Fixtures, examples, datasets | Testing/research, in component repos | MIP includes schema examples; Engine and frontend have unit/integration tests; the mock tests expose `Live.reset()`, call logs, and common Live objects; NLP has generated examples, source data, split metadata, and exclusions. These are not end-user runtime packages. | Read each repository's data/test documentation before extending fixtures. Do not treat synthetic NLP examples or mock behavior as evidence of real user/Live performance. |

## Dependency details by component

| Repository | Runtime dependencies | Development / test dependencies and tools |
| --- | --- | --- |
| `musical-intent-protocol` | `zod` for schema validation. | Node.js/npm, TypeScript, `tsup`, Vitest, ESLint, Prettier, type definitions. `npm run build`, `npm test`, `npm run lint`, `npm run typecheck`. |
| `mantra-engine` | MIP package; rule-based parsing and context otherwise run in TypeScript. | Node.js 18+, npm, `tsx`, TypeScript, Node test runner. `npm ci`, `npm test`, `npm run build`. |
| `mantra-fe` | Next.js, React/React DOM, Engine, MIP, optional `@huggingface/transformers`, `bumblebee-hotword`, plus declared `pako`. Browser APIs provide microphone, Web Speech, MIDI, audio, and speech synthesis where supported. | Node.js 20+, npm, TypeScript, Vitest, jsdom, ESLint, Tailwind/PostCSS and related build packages. `npm ci`, `npm run dev`, `npm test`, `npm run build`. |
| `mantra-remote-script` | Ableton Live's bundled Python APIs and Python standard library. The script implements its own WebSocket protocol. | Python 3.11 test container / `pytest` pins; LiveAPI-mock on `PYTHONPATH`. `make test-remote-script` via Docker or pytest locally. |
| `LiveAPI-mock` | Python package named `live-api-mock` provides a `Live` module for tests only. | Python package metadata supports Python 3.7+; pytest test dependencies; generated API stubs sourced from `PhotonicVelocity/LiveAPI`. |
| Workspace-local `mantra-nlp` 🐇 (no Git remote configured) | Not a production dependency. | Python 3.11, PyTorch/Transformers, NumPy, ONNX/ONNX Runtime, Node.js for dataset tools/Engine comparison. Exact packages are in `requirements.lock.txt`. |
| Private `mantra-wakeword` 🐇 | Not a dependency of the current frontend. | Separate Python dataset, training, and evaluation project. Its `requirements-train.txt` currently lists NumPy and PyYAML, but code also imports PyTorch, torchaudio, and (for microphone streaming) PyAudio; the checked-in requirements file alone is not a complete environment specification. |
| `mantra-docker` | None at application runtime. | Docker Engine, Compose v2, GNU Make; Node/Python and project dependencies live in container images. |

Direct JavaScript dependencies are listed in each repository's `package.json` and lockfile; Python
test/training pins are in requirements files. The frontend locks its Engine and MIP Git dependencies
to commits, not to the sibling source checkouts used by Docker. The Docker guide notes that base
image tags and OS package versions are not pinned to immutable digests.

## Scripts, release, and deployment notes

- `mantra-docker/Makefile` provides `test`, five focused test targets, and `clean`.
- `LiveAPI-mock/scripts/regenerate.sh` regenerates API modules from external Live API stubs; do not
  hand-edit generated files.
- The Remote Script exposes its own test suite and port-range code; its GitHub Actions workflow
  pins the mock checkout.
- The Engine includes a Live log reading utility; the frontend includes diagnostics and test
  fixtures; MIP includes schemas/examples; NLP and wakeword include dataset/training/evaluation
  tools. These tools are development/research resources, not required services for app use.
- The frontend config enables static export to `out/`, and its README describes Cloudflare Pages
  settings. No deployment config was present in the checked-out frontend, so this documentation
  does not claim that a specific provider currently deploys the hosted URL. The README also notes
  that builds need network access for Google Fonts and Git dependencies.
- No Mantra-hosted database, account system, LLM provider, or application API is represented in
  the inspected runtime architecture.

For exact commands and repository checkout layout, continue to the
[contributor guide](CONTRIBUTING.md). For the data/intent path, see the
[architecture overview](ARCHITECTURE.md).
