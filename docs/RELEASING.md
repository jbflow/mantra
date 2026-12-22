# Releasing Mantra

This is the step-by-step release process. Version and tag rules are in [VERSIONING.md](./VERSIONING.md).

Two pipelines are involved:

- **Remote Script** (`mantra-remote-script`, `.github/workflows/release.yml`). A push to `dev` or `main` builds the Ableton package, creates the `vX.Y.Z` tag, and publishes a GitHub Release with the zip and its `.sha256`.
- **Frontend** (`mantra-fe`, `.github/workflows/deploy.yml`). A push to `dev` or `main` runs the tests and build, then deploys `out/` to Cloudflare Pages. `main` goes to production and `dev` goes to the dev preview.

The frontend build downloads the Remote Script zip from the GitHub Release named in `src/domains/compatibility/compatibility.json`. **Publish the Remote Script first.** If the release is missing, the frontend build fails.

## Order of operations

Always run in this order:

1. Remote Script release is published (step 1 below).
2. Frontend pin matches the published zip (`url` and `sha256` in `compatibility.json`).
3. Frontend is pushed and deployed.

## Beta release (from `dev`)

Current release: `0.5.0-beta`.

1. **Check the versions match.** In `mantra-remote-script`, `version.py` `__version__` must equal the `mantra-fe` `package.json` version, and `compatibility.json` must have `"version"` set to the same value.
2. **Check the CHANGELOG.** `CHANGELOG.md` in `mantra-remote-script` needs a `## [X.Y.Z-beta]` section. The release fails without one, because `scripts/release_notes.py` uses it for the release notes.
3. **Push `mantra-remote-script` `dev`.** The `Release` workflow runs the tests and creates tag `v0.5.0-beta` with a prerelease GitHub Release. If the tag already exists, the workflow skips the release. To republish, bump to `0.5.0-beta.2` and add a CHANGELOG section.
4. **Confirm the asset.** Download `mantra-remote-script-0.5.0-beta.zip` and run `sha256sum`. The result must match the `sha256` in `compatibility.json`. If it does not match, stop and fix the pin before continuing.
5. **Push `mantra-fe` `dev`.** The `Deploy` workflow runs `npm ci`, `npm test`, and `npm run build`. The build fetches the zip from step 3 and writes the CSP hashes. The deploy goes to the dev preview.
6. **Smoke test** the dev preview on desktop Chrome, then on a phone. Check that the Remote Script installer shows the correct version and that the Live connection works.

## Stable release (from `main`)

Stable releases use a version with no prerelease suffix, such as `0.5.0`. `dev` accepts only prerelease versions and `main` accepts only stable ones, so the version changes on `main`, not `dev`.

1. Test the final beta on `dev` as in the beta steps.
2. In `mantra-remote-script`, open a PR from `dev` into `main`. In that PR, set `version.py` to the stable version and add a `## [0.5.0]` CHANGELOG section. Merge it.
3. The `Release` workflow on `main` checks the version (`--check-channel main`), then publishes `v0.5.0` as a stable release. A prerelease version on `main` fails.
4. In `mantra-fe`, open a PR from `dev` into `main` that sets `package.json`, `package-lock.json` (`npm version 0.5.0 --no-git-tag-version`) and the `compatibility.json` `version`, `range` and `sha256` for the published `v0.5.0` zip. Merge it. The `Deploy` workflow publishes to production.
5. Bump `dev` to the next beta (for example `0.5.1-beta`) in both repos before the next `dev` push. Otherwise the `dev` release check rejects the stable version.
6. Check that the production site loads and that the installer downloads the stable zip.

## Rollback

- **Frontend:** in the Cloudflare Pages dashboard, open the project's deployments and promote the last good deployment. Or revert the commit on `main` and push.
- **Remote Script:** never move or delete a published tag. Publish a new patch version with the fix. Point the frontend pin at it.

## One-time setup

These steps are manual. They are not done by the workflows.

| Where | What |
|---|---|
| `mantra-fe` repository secrets | `CLOUDFLARE_API_TOKEN` (Pages edit permission), `CLOUDFLARE_ACCOUNT_ID` |
| `mantra-fe` repository variables | `CF_PAGES_PROJECT` (name of the Pages project) |
| Cloudflare Pages project | Production branch `main`. Custom domains `musicmantra.app`, and `dev.musicmantra.app` for the dev preview. |

## Checks before tagging

- `mantra-fe`: `npm test`, `npx tsc --noEmit` and `npm run build` pass.
- `mantra-remote-script`: `pytest` passes, and `python3 scripts/package_remote_script.py --check-channel dev` (or `main`) gives the expected result for the branch.
- The Remote Script zip `sha256` matches `compatibility.json`.
