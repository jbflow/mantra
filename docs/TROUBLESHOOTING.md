# Troubleshooting

## The install popup does not appear

The popup appears on your first visit when the app cannot reach Live, and when the installed script
is older than this version of Mantra supports. If the script is already compatible, no popup is
expected. Reload the app in Chrome and try again.

On a phone, the popup is replaced by a notice that the Remote Script must be installed on the
computer running Live. Install the script from that computer.

## The browser cannot choose the Remote Scripts folder

Use Google Chrome, or another Chromium-based browser, for the folder picker. In other browsers, follow
the guided manual steps in the install popup. When you choose a folder, pick the `Remote Scripts`
folder inside your User Library, not the User Library itself or an existing `Mantra` folder.

## The install did not complete

- Quit Live before installing, then try again.
- Allow Chrome's permission request to change files in the `Remote Scripts` folder.
- Move personal files out of any existing `Mantra` folder. An update replaces that folder.
- If Live's User Library is in a custom location, use that location. Check Live's preferences for it.

## The pairing code was rejected or the popup is locked

- Enter the six-digit code shown in Live's message bar. It is the code requested by the app's most
  recent connection.
- The code is single-use and expires five minutes after it is requested. Reconnect from the app to
  request a new one.
- Five wrong attempts disable the current code and start a lockout. The first lockout lasts five
  minutes; each repeated lockout doubles the wait, up to one hour. When it ends, reconnect to request
  a new code. See [Pairing and security](ABLETON_LIVE.md#pairing-and-security).
- A paired browser does not need a code again. If it stops connecting, check whether its entry was
  removed from `~/.mantra/remembered-devices.json`. If it was, pair again with a new code.

## Mantra is missing in Live's Control Surface list

- Restart Live after the install finishes.
- Check the folder is named exactly `Mantra` and is directly inside `User Library/Remote Scripts`.
- Check that `__init__.py` and `Mantra.py` are present inside it.
- Check Live's `Log.txt` for script import errors. Its path varies by operating system and Live
  version.
- Mantra supports Ableton Live 12.3 or later. Live 13 has not been tested. Include your exact Live
  version in a bug report.

## The app cannot connect to Live

- Confirm Live is running and **Mantra** is selected as a Control Surface.
- Wait for Live to load the script, then refresh the hosted app.
- Check whether another process is using ports `39031` through `39038`; the script uses the first
  available port in that range. Live's status bar shows the port it opened (`websocket opened at
  <IP>:<port>`) when the script loads.
- Allow Chrome's request for access to local software or devices, if it appears. Also confirm that
  security software is not blocking local WebSocket connections.
- The app connects on its own only in a browser that is already paired. If Live is closed, the app
  tries each port in the range in quick succession, makes three passes in total (about 24 attempts,
  a few seconds), then stops and shows an error. Press Connect to try again.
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
