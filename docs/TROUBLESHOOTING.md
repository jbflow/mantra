# Troubleshooting

## The installer says there is no stable release

The installer deliberately downloads only a published, non-prerelease release from the
[Remote Script releases page](https://github.com/jbflow/mantra-remote-script/releases). That
repository currently has no published releases. Wait for a stable release rather than switching the
installer to a development branch.

If GitHub cannot be reached because Python reports a certificate verification error, repair the
Python installation's trusted certificate store and retry. Do not turn off TLS certificate checks.

## The installer cannot find Ableton's folder

Ableton Live's User Library may be in a custom location. In Live, find the User Library path in
Preferences/Settings, then rerun the installer and enter its `Remote Scripts` directory. You can
also pass that full path with `--remote-scripts-dir`.

Do not grant administrator access to work around an incorrect path. Install into your own User
Library, not the system application bundle.

## The installer refuses an existing `Mantra` folder

The installer protects existing and manually modified folders. It will update a folder only when
its `.mantra-install.json` manifest matches the files installed by the previous run. Preserve or
back up the folder, then move it out of `Remote Scripts` yourself before installing. Unrelated
Remote Script folders are not changed.

## Mantra is missing in Live's Control Surface list

- Check the folder is named exactly `Mantra` and is directly inside `User Library/Remote Scripts`.
- Check that `__init__.py` and `Mantra.py` are present inside it.
- Confirm the archive installation completed, then restart Live.
- Check Live's `Log.txt` for script import errors. Its path varies by operating system and Live
  version.
- Compatibility with every Live release has not been verified. Include your exact Live version in
  a bug report.

## The app cannot connect to Live

- Confirm Live is running and **Mantra** is selected as a Control Surface.
- Wait for Live to load the script, then refresh the hosted app.
- Check whether another process is using ports `39031` through `39038`; the script uses the first
  available port in that range.
- Confirm the browser is allowed to access `localhost` and that security software is not blocking
  local WebSocket connections.
- For a custom port, update the app's endpoint setting. The default is `ws://localhost:39031`.
- If the app connects but has no session state, wait for a snapshot or restart the control surface.

## Voice recognition is unavailable or inaccurate

- Allow microphone access in both the browser and operating system.
- Confirm that browser supports Web Speech API, or choose Local Whisper.
- For Web Speech, check the browser/provider's language and service availability; behavior is
  browser-specific.
- For Whisper, allow the model and ONNX runtime assets to download. Check network access to the
  configured model/CDN sources and allow enough browser storage.
- Reduce background music/noise or use a headset. The capture system uses microphone activity to
  detect silence, which can be affected by room sound.
- Use typed commands to check whether the issue is speech recognition or intent interpretation.

## A command is rejected or not understood

The production Engine uses rule-based intent parsing and supports a limited set of command forms.
Try a direct, specific command. Some requests need a synchronized Live snapshot or an explicit
track/device name. Unsupported or ambiguous input is rejected rather than sent as a guessed action.

## A workflow stopped partway through

The frontend waits for an acknowledgement, result, and fresh Live snapshot between actions. If
Live disconnects or an action times out, later actions stop, but earlier actions are not rolled
back. Inspect the Live set before retrying the workflow.

## Report a problem

Include operating system, Ableton Live version, browser/version, steps to reproduce, the exact
error, and relevant Live log lines. Do not include private audio, project files, credentials, or
personal data.
