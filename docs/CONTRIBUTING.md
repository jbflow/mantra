# Contributing to Mantra

Mantra is split into repositories so the intent contract, interpreter, UI, Live integration, and
test infrastructure can evolve independently. Before changing behavior, check
[Architecture](ARCHITECTURE.md) and the [ecosystem map](ECOSYSTEM.md).

## Obtain the repositories

Clone the repositories as sibling folders. The Docker suite expects these paths:

```text
mantra/
├── LiveAPI-mock/
├── mantra-docker/
├── mantra-engine/
├── mantra-fe/
├── mantra-remote-script/
└── musical-intent-protocol/
```

For example:

```sh
mkdir mantra && cd mantra
git clone https://github.com/jbflow/musical-intent-protocol.git
git clone https://github.com/jbflow/mantra-engine.git
git clone https://github.com/jbflow/mantra-fe.git
git clone https://github.com/jbflow/mantra-remote-script.git
git clone https://github.com/jbflow/LiveAPI-mock.git
git clone https://github.com/jbflow/mantra-docker.git
```

`mantra-nlp` is an optional research project. `mantra-wakeword` is private and is not needed for
core development.

## Development prerequisites

- For the frontend: Node.js 22 (the version CI uses) and npm (`npm ci`, `npm run dev` in `mantra-fe/`).
- For Engine development: Node.js 18+ and npm (`npm ci` in `mantra-engine/`).
- For MIP development: Node.js/npm.
- For local Python tests: Python 3 and the component's requirements file.
- For the full test pipeline: Docker Engine, Docker Compose v2, and GNU Make. The pipeline installs
  Node/Python dependencies in test images; host Node, host project packages, and `.env` files are
  not required.
- For the private NLP experiment: Python 3.11 and Node.js; see its own README and locked
  requirements.

The frontend's lockfile pins its Engine and MIP Git dependencies to commits. Changes in a sibling
checkout are not automatically used by `npm ci`; update the dependency reference/lockfile
deliberately when testing an unpublished component revision.

## Run the application locally

From `mantra-fe/`:

```sh
npm ci
npm run dev
```

Open `http://localhost:3000`. To test with real Live, install the Remote Script from the app's install
popup (see the [installation guide](../docs/INSTALLATION.md)), enable it in Live, then pair the app
with the six-digit code shown in Live's message bar. HTTPS is required for microphone access on the
hosted site; localhost is treated as a secure context by modern browsers.

## Run component checks

| Component | Commands |
| --- | --- |
| MIP | `npm ci`; `npm run typecheck`; `npm run lint`; `npm test`; `npm run build` |
| Engine | `npm ci`; `npm test`; `npm run build` |
| Frontend | `npm ci`; `npm test`; `npm run build` |
| LiveAPI-mock | `python -m pip install -r requirements.txt`; `python -m pip install -e .`; `python -m pytest tests -v` |
| Remote Script | Put LiveAPI-mock on `PYTHONPATH`, install `requirements-test.txt`, then run `python -m pytest --import-mode=importlib --rootdir=tests tests -v`. Without the mock, the Live-dependent tests are skipped, not failed, so check the summary for skips. |
| NLP experiment | Follow its README; data generation, unit tests, training, export, and evaluation are separate steps. |

## Run the Docker testing suite

From `mantra-docker/` with the sibling layout above:

```sh
make test
```

Focused targets:

```sh
make test-protocol
make test-engine
make test-frontend
make test-liveapi-mock
make test-remote-script
```

The Docker suite builds images from the local component checkouts, then runs tests/builds inside
them. Its purpose is repeatable cross-component validation without requiring host language
dependencies. It is not a deployment configuration and does not start runtime services. To remove
Compose containers created by its project, run `make clean`.

The Remote Script container has the `LiveAPI-mock` checkout mounted as read-only at
`/opt/liveapi-mock` and places it on `PYTHONPATH`. This makes `import Live` work in tests without
Ableton Live. The mock is useful for action handling, state, and protocol tests, but it does not
simulate every Live behavior. Verify control-surface loading and end-to-end behavior in an actual
Live installation as well.

## Making a change

1. Work in the repository that owns the behavior; avoid changing unrelated components.
2. Keep the MIP contract, Engine output, frontend client, and Remote Script handlers consistent if
   changing intent shapes or execution behavior.
3. Add focused tests for new or corrected behavior. Use LiveAPI-mock for offline Remote Script
   tests, then state clearly what still needs real-Live verification.
4. Run the smallest relevant test target, and the Docker suite when cross-component behavior
   changes.
5. Update the owning repository's docs and this central guide when the ecosystem or user workflow
   changes.
6. Submit a pull request with behavior, tests, and any unverified limitations described.

Do not include credentials, user audio, Live Sets, private data, generated model artifacts, or
unreviewed dataset rows in commits.
