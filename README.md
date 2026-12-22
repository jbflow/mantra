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

## Quickstart (If you've done this sort of thing before)

- **Open Mantra** — [musicmantra.app](https://musicmantra.app)
- **Download the Remote Script** — [Latest release](https://github.com/jbflow/mantra-remote-script/releases/latest)

## Try Mantra

- **Open the hosted application:** [musicmantra.app](https://musicmantra.app)
- **Install the Ableton Remote Script:** the web app offers to install it for you; follow the
  [installation guide](docs/INSTALLATION.md).
- **Start using it:** follow the [getting-started guide](docs/GETTING_STARTED.md).
- **Connect Ableton Live:** follow the [Ableton Live connection guide](docs/ABLETON_LIVE.md).
- **Desktop-style entry point:** copy the matching shortcut from [`desktop/`](desktop/) to your
  Desktop, or install the website as an app from a browser that supports that feature. This opens
  the hosted website; it does not package a second frontend.

These are separate steps: install the Remote Script from the app, enable it in Live, open the web
app, and pair and connect the app to Live. Installing the script alone does not start the web app or
connect it.

## Install, run, test, and contribute

- **Install:** the [installation guide](docs/INSTALLATION.md) covers the install popup and pairing.
  The web app installs the Remote Script for you.
- **Run:** open the hosted app, pair it with Live, and see [getting started](docs/GETTING_STARTED.md).
  To run the frontend from source, see the [contributor guide](docs/CONTRIBUTING.md#run-the-application-locally).
- **Test:** this repository has no test suite of its own. Cross-repository tests run from the
  `mantra-docker` checkout with `make test`. See [running the Docker testing suite](docs/CONTRIBUTING.md#run-the-docker-testing-suite).
- **Contribute:** see the [contributor guide](docs/CONTRIBUTING.md) for repositories, local setup, and
  the contribution flow.

## Developers

Start with the [contributor guide](docs/CONTRIBUTING.md) for repository setup, local development,
and test commands. The main code repositories are:

- [Frontend](https://github.com/jbflow/mantra-fe) — hosted browser app
- [Engine](https://github.com/jbflow/mantra-engine) — text interpretation and context
- [Musical Intent Protocol](https://github.com/jbflow/musical-intent-protocol) — typed intent contract
- [Ableton Remote Script](https://github.com/jbflow/mantra-remote-script) — Live integration
- [Docker test pipeline](https://github.com/jbflow/mantra-docker) — cross-repository tests
- [LiveAPI-mock](https://github.com/jbflow/LiveAPI-mock) — offline test double for Live's API

The [architecture guide](docs/ARCHITECTURE.md) explains how these components fit together.
Curious about what goes on behind the scenes? Follow the
[White Rabbit 🐇](https://github.com/jbflow/mantra-fe).

## Documentation

The [documentation index](docs/README.md) separates user guides (installing, using, and
troubleshooting Mantra with Ableton Live) from developer guides (architecture, ecosystem,
contributing, versioning, and the roadmap).

## Project and privacy status

Mantra is under active, open development. The working frontend, Engine, MIP contract, Ableton
Remote Script, offline Live API mock, and Docker test pipeline exist. Recognition choices and
development experiments have different privacy and maturity levels; not every available option is
fully local. The experimental NLP classifier and private wake-word training project are not
production dependencies. Current limitations and network/data use are documented in the
[ecosystem reference](docs/ECOSYSTEM.md).

Music Mantra is an independent project. It is not affiliated with, endorsed by, or sponsored by
Ableton AG. Ableton and Ableton Live are trademarks of Ableton AG.

The project has not verified every Ableton Live release, operating system, or computer. Mantra supports
Ableton Live 12.3 or later on macOS. Windows has not been verified, and Live 13 has not been tested.
The offline mock is derived from third-party Live API stubs, which is not proof of compatibility with
any real Live version. Follow the [installation guide](docs/INSTALLATION.md) and integration guidance
as described, and report failures with your Live version and operating system.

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
