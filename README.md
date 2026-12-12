**To create voice-controlled virtual assistant technology for music production, with minimal external dependencies, low overheads and a strong commitment to privacy and accessibility.**

# Mantra

Mantra is an open development project exploring a natural, context-aware way to work with music
software. Its current working integration connects a browser app to Ableton Live; its architecture
and longer-term ideas are broader than that first integration.

Mantra aims to be:

- Free and accessible to everyone, with no account, subscription, payment, or LLM credits required.
- Open to development, experimentation, and extension.
- Useful without a commercial LLM, proprietary AI API, or paid AI infrastructure.
- Lightweight, with minimal runtime dependencies and resource overhead.
- Privacy-conscious: process locally wherever practical, and be clear when a browser or model
  download uses an external service.
- Transparent about how commands are interpreted, what data is used, and what is still experimental.

The central idea is that musicians and producers should be able to use, build on, and develop
Mantra without becoming dependent on commercial AI services or paid infrastructure. These are
project goals, not a claim that every current feature is fully local or that every ambition is
already implemented.

## What works today

The current application is a browser frontend that imports Mantra Engine in the same process.
The Engine interprets text and speech transcripts using rule-based parsing and produces validated
Musical Intent Protocol (MIP) intents. The frontend sends those intents over a loopback WebSocket
to the Mantra Remote Script running inside Ableton Live. The Remote Script reads Live state and
executes supported actions.

The frontend includes Web Speech API recognition, optional in-browser Whisper transcription,
audio wake-word detection, MIDI input/output, and a workflow builder. Browser Web Speech recognition
may use a browser-selected recognition service; its handling of audio depends on the browser and
provider. Whisper runs inference in the browser after downloading its model assets. See the
[privacy and network notes](docs/ECOSYSTEM.md#speech-nlp-and-privacy).

The current implementation is not an LLM assistant: the production Engine NLP is rules-based.
There is no standalone Mantra backend service in the runtime path. The current Ableton integration
is the Remote Script; passing its mock tests does not establish that it behaves correctly in a real
Live installation.

## Download and install

[![Latest release](https://img.shields.io/github/v/release/jbflow/mantra?label=latest%20release)](https://github.com/jbflow/mantra/releases/latest)

| Platform | Installer |
| --- | --- |
| macOS Apple Silicon | [Download for ARM64](https://github.com/jbflow/mantra/releases/latest/download/Mantra-macos-arm64.dmg) |
| macOS Intel | [Download for Intel](https://github.com/jbflow/mantra/releases/latest/download/Mantra-macos-x86_64.dmg) |
| Windows 64-bit | [Download for Windows](https://github.com/jbflow/mantra/releases/latest/download/Mantra-Windows-x86_64.exe) |

Close Ableton Live, download and run the installer, then select **Mantra** as a Control Surface in
Live's MIDI settings. Open [Mantra](https://mantra.taoflowaudio.com) and connect. The installer can
optionally add a desktop shortcut. [Installation notes](docs/INSTALLATION.md)

## Developers

Start with the [contributor guide](docs/CONTRIBUTING.md) for repository setup, local development,
and test commands. The main code repositories are:

Installer builds can be run with the **Build installers** GitHub Actions workflow. Pushing a
stable `vMAJOR.MINOR.PATCH` tag builds all three installers and publishes them together in a
GitHub Release. A manual workflow run builds downloadable CI artifacts without publishing.
To run installer tests locally, install `installer/requirements-build.txt` in a Python environment
and run `python -m unittest discover -s installer -p "test_*.py"`.

- [Frontend](https://github.com/jbflow/mantra-fe) — hosted browser app
- [Engine](https://github.com/jbflow/mantra-engine) — text interpretation and context
- [Musical Intent Protocol](https://github.com/jbflow/musical-intent-protocol) — typed intent contract
- [Ableton Remote Script](https://github.com/jbflow/mantra-remote-script) — Live integration
- [Docker test pipeline](https://github.com/jbflow/mantra-docker) — cross-repository tests
- [LiveAPI-mock](https://github.com/jbflow/LiveAPI-mock) — offline test double for Live's API

The [architecture guide](docs/ARCHITECTURE.md) explains how these components fit together.
Curious about what goes on behind the scenes? Follow the
[White Rabbit 🐇](https://github.com/jbflow/mantra-fe).

## Guides

| Guide | For |
| --- | --- |
| [Installation](docs/INSTALLATION.md) | Installing/updating the Remote Script and platform notes |
| [Getting started](docs/GETTING_STARTED.md) | First-time setup, speech, and basic command flow |
| [Ableton Live connection](docs/ABLETON_LIVE.md) | Enabling the script and connecting over localhost |
| [Troubleshooting](docs/TROUBLESHOOTING.md) | Common installation, browser, and connection problems |
| [Architecture](docs/ARCHITECTURE.md) | How data and commands flow through Mantra |
| [Ecosystem and dependency reference](docs/ECOSYSTEM.md) | All core, optional, development, and test components |
| [Contributing](docs/CONTRIBUTING.md) | Repositories, local setup, tests, and contribution flow |
| [Roadmap](docs/ROADMAP.md) | Areas of exploration, not delivery commitments |

## Project and privacy status

Mantra is under active, open development. The working frontend, Engine, MIP contract, Ableton
Remote Script, offline Live API mock, and Docker test pipeline exist. Recognition choices and
development experiments have different privacy and maturity levels; not every available option is
fully local. The experimental NLP classifier and private wake-word training project are not
production dependencies. Current limitations and network/data use are documented in the
[ecosystem reference](docs/ECOSYSTEM.md).

The project has not verified every Ableton Live release, operating system, or computer. The mock is
derived from Live 12.3.6 API stubs, but that is not proof of compatibility with Live 12.3.6 or any
other real Live version. Use the installer and integration guidance as described, and report
failures with your Live version and operating system.

## Future goals and areas of exploration

The following are ideas consistent with the architecture and privacy goals. They are not features
currently available or delivery commitments.

- **Mobile tethering:** Explore connections to Ableton Live through a mobile device or tethered
  connection, potentially allowing greater flexibility in how users access the system.
- **Lightweight on-device models:** Investigate whether a small, locally running LLM or classifier
  could improve natural-language understanding without relying on external AI services.
- **Alternative NLP approaches:** Explore different NLP techniques, classifiers, and lightweight
  language models to improve intent recognition and command interpretation.
- **Speech recognition improvements:** Investigate additional local speech-recognition options and
  improve recognition of musical terminology, Ableton terminology, and user-defined names.
- **Broader DAW support:** Explore whether the MIP and Engine architecture can support other DAWs
  through separate host integrations.
- **Hardware integration:** Explore dedicated hardware interfaces or MIDI-based control
  possibilities.
