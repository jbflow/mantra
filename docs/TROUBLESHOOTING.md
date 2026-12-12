# Troubleshooting

## The installer says there is no stable release

The installer deliberately downloads only a published, non-prerelease release from the
[Remote Script releases page](https://github.com/jbflow/mantra-remote-script/releases). Check that
a stable release is available there and try again; do not switch to a development branch.

## The installer cannot reach GitHub

Check your internet connection and try again. Do not turn off TLS certificate checks.

## The installer cannot find Ableton's folder

Open Ableton Live at least once so its default User Library is created, then retry. The packaged
installer cannot detect a custom User Library location. If you have moved your library, the
installer may not be able to install the script into the library Live actually uses.

Do not grant administrator access to work around an incorrect path. Install into your own User
Library, not the system application bundle.

## The installer refuses an existing `Mantra` folder

The installer protects existing and manually modified folders. It updates a managed folder only
when its manifest matches the installed files; Live-generated Python bytecode is ignored. Preserve
or back up a manually installed or modified folder before moving it aside. Other Remote Script
folders are not changed.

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
