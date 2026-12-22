# Connect Mantra to Ableton Live

Mantra's Ableton integration is a MIDI Remote Script that runs inside Live. The browser app connects
to it directly over a WebSocket on `localhost`; Mantra Engine is imported into the browser app and
is not a separate server.

## 1. Install the script

Install the script from the app's install popup, as described in the [installation guide](INSTALLATION.md).
Quit Live before installing, and start it again afterwards. The default location is the
`Remote Scripts` directory inside Live's User Library. User Libraries can be moved, so use the
location configured in your Live preferences.

## 2. Enable the control surface

1. Start Ableton Live.
2. Open **Preferences** (or **Settings**) and choose **Link, Tempo & MIDI**.
3. In the **Control Surface** list, choose **Mantra**.
4. Leave the input and output ports unassigned unless your setup specifically requires otherwise;
   the Mantra script uses a WebSocket connection, not MIDI ports, for its app connection.
5. If Mantra is missing from the list, quit Live, confirm the installed folder is named `Mantra`
   and contains `__init__.py` and `Mantra.py`, then restart Live.

The Remote Script starts a WebSocket server on the first available port from `39031` through
`39038`. It binds to all IPv4 interfaces (`0.0.0.0`), so other devices on the local network can
reach it. When the script loads, Live's status bar shows
`websocket opened at <IP>:<port>` once, which confirms the port and the computer's LAN address. The
frontend starts at `ws://localhost:39031` and tries the remaining default ports if necessary.

## 3. Open the app, pair, and connect

Open [musicmantra.app](https://musicmantra.app) in Chrome. The app's default
connection is `ws://localhost:39031`. The app asks for a six-digit pairing code the first time it
connects to a new browser. Enter the code shown in Live's status bar. Pairing does not need any
approval inside Live. Wait for Live state to synchronize; the app needs a valid state snapshot before
it can safely resolve many commands.

Chrome may ask permission for the hosted app to access local software or devices on your computer.
Allow it, or the app cannot reach the script.

The Remote Script accepts connections from other devices on the local network. It runs no command
until the browser is paired or authenticated, and it does not expose anything beyond the WebSocket
listener.

## 4. Verify

- The Mantra control surface appears in Live's preferences with no Remote Script load error.
- The browser app changes to a connected state and displays the Live session.
- A simple transport command produces a result in the app and the expected change in Live.

Automated tests use the Live API mock. A passing test run is not evidence that the actual Live
version, callbacks, or control-surface loading works on your computer. Please report the Live
version and operating system if the real integration differs.

## Connect from a phone

A phone cannot reach `localhost` on your computer, so it connects to the computer's local IP address.

1. Put the phone and the computer on the same Wi-Fi network. Some guest networks stop devices from
   reaching each other.
2. Open [musicmantra.app](https://musicmantra.app) in Chrome on the phone.
3. Enter the computer's local IP address in the box that appears, then tap **Connect**. The app
   remembers the address for next time.
4. Enter the six-digit pairing code from Live's status bar the first time you connect.

### Find your computer's local IP address

- **Ableton Live:** After the script loads, Live's status bar shows `websocket opened at <IP>:<port>`.
  The `<IP>` is the computer's local address.
- **macOS:** Open Terminal and run `ipconfig getifaddr en0`. If that prints nothing, try `en1`.
- **Windows:** Open Command Prompt and run `ipconfig`. Use the **IPv4 Address** under your Wi-Fi
  adapter.

The address looks like `192.168.1.20`. Do not use `0.0.0.0` or `127.0.0.1`; those only refer to the
computer itself.

## Pairing and security

- **Pairing code:** The code is a random six-digit number. It is single-use and expires five minutes
  after it is requested. Only one new browser can be paired in each five-minute window.
- **Lockout:** Five wrong attempts across codes lock pairing. The failure count carries over when a
  new code is requested, so requesting a new code does not reset it. The first lockout lasts five
  minutes, and each consecutive lockout doubles the wait, up to one hour. A successful pairing clears
  the count. The count is kept in memory, so restarting Live clears it.
- **Remembered browsers:** After pairing, the browser keeps a private key that cannot be exported. Live
  stores only the browser's device ID and public key, in `~/.mantra/remembered-devices.json`. A
  remembered browser reconnects without a code. Only a remembered browser connects on page load; an
  unpaired browser waits for you to press Connect. If Live is not open, a remembered browser gives up
  after a short burst of attempts and shows an error.
- **Revoking a browser:** Remove its entry from `~/.mantra/remembered-devices.json`. Delete the file to
  forget all remembered browsers.
- **One active connection:** A newly authenticated browser replaces the previous active session.
- **Closing Live:** Closing Live closes active and pending connections, expires the pending code, and
  discards in-memory authentication state. Remembered public keys stay on your computer.
- **Origin checks:** The script checks the request origin as defense in depth. Origin is not
  authentication; the pairing code and remembered-device keys are.
- **Transport:** The connection uses plain `ws://`, with no TLS. The script accepts devices on the
  local network, so pairing is the gate.
- **Limits:** This does not protect against privileged malware or untrusted code already running as
  your user account.
