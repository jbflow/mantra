# Connect Mantra to Ableton Live

Mantra's Ableton integration is a MIDI Remote Script that runs inside Live. The browser app connects
to it directly over a WebSocket on `localhost`; Mantra Engine is imported into the browser app and
is not a separate server.

## 1. Install the script

Use the [installer guide](INSTALLATION.md) and make sure Live is closed while installing. The
default location is the `Remote Scripts` directory inside Live's User Library. User Libraries can
be moved, so use the location configured in your Live preferences.

## 2. Enable the control surface

1. Start Ableton Live.
2. Open **Preferences** (or **Settings**) and choose **Link, Tempo & MIDI**.
3. In the **Control Surface** list, choose **Mantra**.
4. Leave the input and output ports unassigned unless your setup specifically requires otherwise;
   the Mantra script uses a localhost socket, not MIDI ports, for its app connection.
5. If Mantra is missing from the list, quit Live, confirm the installed folder is named `Mantra`
   and contains `__init__.py` and `Mantra.py`, then restart Live.

The Remote Script starts a WebSocket server on the first available local port from `39031` through
`39038`. It binds to `127.0.0.1`. The frontend starts at `ws://localhost:39031` and tries the
remaining default ports if necessary.

## 3. Open the app and connect

Open [mantra.taoflowaudio.com](https://mantra.taoflowaudio.com) in a modern desktop browser. The
app's default connection is `ws://localhost:39031`. Wait for Live state to synchronize; the app
needs a valid state snapshot before it can safely resolve many commands.

The Remote Script accepts the hosted app origin and local development origins. It does not expose
the WebSocket listener to other network interfaces.

## 4. Verify

- The Mantra control surface appears in Live's preferences with no Remote Script load error.
- The browser app changes to a connected state and displays the Live session.
- A simple transport command produces a result in the app and the expected change in Live.

Automated tests use the Live API mock. A passing test run is not evidence that the actual Live
version, callbacks, or control-surface loading works on your computer. Please report the Live
version and operating system if the real integration differs.
