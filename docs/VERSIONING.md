# Versioning and Release Policy

Mantra is made of several repositories. Each one is versioned independently with [Semantic Versioning](https://semver.org/spec/v2.0.0.html). The frontend release is the user-facing Mantra version. For the step-by-step release process, see [RELEASING.md](./RELEASING.md).

## Components

| Repository | Package | Version source |
|---|---|---|
| `mantra-fe` | Frontend app | `package.json` `version` (user-facing Mantra version) |
| `mantra-remote-script` | Ableton Live Remote Script | `version.py` `__version__` |
| `mantra-engine` | Transcript and intent engine | `package.json` `version` |
| `musical-intent-protocol` (MIP) | Intent schema | `package.json` `version` |

## What each bump means

- **Major:** a breaking change to the protocol or to a public API.
- **Minor:** new commands or intents, backwards compatible.
- **Patch:** fixes only.

## Protocol version

`PROTOCOL_VERSION` in `mantra-remote-script/version.py` is separate from the package version. It only changes when the wire protocol changes incompatibly. The Remote Script reports both `scriptVersion` and `protocolVersion` in the `auth_challenge` message.

## Compatibility manifest

`mantra-fe/src/domains/compatibility/compatibility.json` records which component versions the frontend supports:

- `remoteScript.range`: the supported Remote Script version range. The frontend checks the `scriptVersion` from the handshake against this range and shows the matching update or incompatibility message.
- `remoteScript.protocolVersion`: the protocol version the frontend speaks.
- `engine` and `musicalIntentProtocol`: the versions pinned in `package.json`.

`mantra-fe/tests/domains/compatibility/manifest.test.ts` fails the build if the `engine` or `musicalIntentProtocol` values disagree with the `package.json` git tags or the `package-lock.json` versions. When you bump a pinned dependency, update the manifest in the same change.

## Tag convention

Every repository uses the same tag scheme:

| Tag | Cut from | Meaning |
|---|---|---|
| `vX.Y.Z-alpha.N` | Legacy history | Retagged pre-policy releases. |
| `vX.Y.Z-beta` or `vX.Y.Z-beta.N` | `dev` | Public prerelease builds. The current release candidate is `v0.5.0-beta`. |
| `vX.Y.Z` | `main` | Stable public release. |

Legacy releases are retagged as alpha. A stable version is chosen when a beta is promoted from `main`.

Release workflows enforce the channel. `dev` publishes only prerelease versions, and `main` publishes only stable versions with no prerelease suffix.

Legacy releases have been retagged as alpha, and the originals removed:

- `mantra-remote-script`: `v0.1.0-alpha.1`, `v0.2.0-alpha.1` (retagged). `v0.4.0` and `v0.4.1` are published Sprint 4 releases and are kept as they are. `0.5.0-beta` supersedes them.
- `mantra-engine`: `v0.1.0-alpha.1`, `v0.2.0-beta.1`.
- `musical-intent-protocol`: `v0.3.1`.
- `mantra-fe`: no version tags yet.

Do not move a published tag. To correct a release, cut a new version. Tags under `archive/*`, `v0-legacy-react`, `legacy-parser-final`, and `legacy/installer-final` are kept as they are. `legacy/installer-final` marks the final state of the retired `mantra/installer/` folder, so it can be recovered.

Annotated tags point to a commit object. To resolve the commit, use `git rev-parse <tag>^{commit}`.
