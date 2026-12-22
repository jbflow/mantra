# Install Mantra

Mantra's browser app installs the **Mantra Remote Script** into Ableton Live for you. You open the
app, install the script from a popup, and then pair the app with Live. You do not need an account,
Node.js, Docker, administrator rights, or an LLM service.

## Before you begin

- Ableton Live 12.3 or later, on macOS. Windows has not been verified yet, and Live 13 has not been
  tested. See [Platform and version limits](#platform-and-version-limits).
- Google Chrome, which is the recommended browser. Chromium-based browsers can also use the folder
  picker described below. Other browsers get guided manual steps.
- Internet access to load the hosted app at [musicmantra.app](https://musicmantra.app).
- Live's User Library location. The default on macOS is usually
  `~/Music/Ableton/User Library`. The script goes in its `Remote Scripts` folder. If your User
  Library is somewhere else, use that location instead.
- Quit Live before installing or updating the script, so Live does not hold its files open. Start
  Live again after the install finishes.

## Install from the app

1. Open [musicmantra.app](https://musicmantra.app) in Chrome.
2. Look for the **install popup**. It appears on your first visit when the app cannot reach Live, and
   whenever the installed script is older than this version of Mantra supports. If the installed
   script is already compatible, no popup appears and you can skip to
   [Pair the app with Live](#pair-the-app-with-live).
3. Read the popup, which states whether the script is missing or out of date, and where it will be
   installed. Choose the install action.
4. In Chrome, a folder picker opens in your Music folder, where Live's User Library lives. Go to
   `Ableton/User Library/Remote Scripts`, usually `~/Music/Ableton/User Library/Remote Scripts`.
   Chrome asks for permission to change files in that folder. Allow it. The app then writes a
   `Mantra` folder there. Chrome remembers the folder you chose, so later installs and updates open
   in the same place.
5. Wait for the popup to report that the install is complete. The app checks the package before it
   installs it.
6. Quit Live if it is running, then start it again. A restart is required for an installed or updated
   script to take effect.
7. In Live, open **Preferences** (or **Settings**), choose **Link, Tempo & MIDI**, and set
   **Control Surface** to **Mantra**.

### If the browser cannot choose a folder

If the folder picker is not available, the popup switches to guided steps. Download the package it
offers, extract it, and move the `Mantra` folder into your `Remote Scripts` folder yourself. Then
continue from step 6 above. Use Finder on macOS or File Explorer on Windows to find the folder.

## Pair the app with Live

Pairing links the browser to Live. It happens the first time the app connects to Live, and again
when the app needs to pair a new device.

1. Make sure Live is running with **Mantra** selected as the Control Surface.
2. Open the app. It connects to Live and shows a **pairing popup** that asks for a six-digit code.
3. Find the code in Live's message bar. After the app asks for it, Live shows the requested code
   there and keeps showing it until it expires.
4. Type the six-digit code into the pairing popup on the same computer.
5. When pairing succeeds, the popup closes and the app shows a connected state.

There is no approval step inside Live. Entering the code in the app is the only step. A paired browser
reconnects later without asking for a code. For the pairing rules, lockout behaviour, and what the
pairing code protects, see [Pairing and security](ABLETON_LIVE.md#pairing-and-security).

## Updating or reinstalling

Open the app again. When the installed script is out of date, the install popup offers the update.
The app replaces the `Mantra` folder in your `Remote Scripts` folder and keeps the previous version
until the new one is in place. Restart Live afterwards. Keep personal files out of the `Mantra`
folder, because an update replaces it. Other Remote Script folders are not changed.

## Installation verification

After the install finishes and you have restarted Live:

1. In Live, confirm **Mantra** is selected in Preferences > Link, Tempo & MIDI > Control Surface, with
   no load error shown.
2. Open the [Mantra app](https://musicmantra.app) and pair it with Live as described above.
3. Confirm the app reports a Live connection and current session state.
4. Use a simple supported command, then confirm the result in Live.

Automated tests cannot replace steps 1-4. See [Troubleshooting](TROUBLESHOOTING.md) if the script
does not appear or the app cannot connect.

## Desktop app-style shortcut

The [`desktop/`](../desktop/) folder contains native URL shortcut files: `.webloc` for macOS,
`.url` for Windows, and `.desktop` for Linux desktops. Copy the file for your platform to your
Desktop and open it. It launches the hosted website in the default browser; it installs no browser
engine, does not bundle the frontend, and does not install the Remote Script.

Alternatively, open the app in a supported browser and use its **Install app** or **Create
shortcut** menu item if available.

## Platform and version limits

- **Ableton Live:** Mantra supports Ableton Live 12.3 or later. Live 13 has not been tested and is
  not yet assessed.
- **Operating system:** macOS is the verified platform. Windows has not been verified. Linux is not
  supported for this Ableton integration.
- **Browser:** Google Chrome is the target. Chromium-based browsers can use the folder picker.
  Safari and Firefox are not supported for the install flow yet.
- **Phones and tablets:** The app adapts to a phone screen. On a phone the install popup is replaced
  by a notice that the Remote Script must be installed on the computer running Live. Phones cannot
  connect to Live yet, because the script accepts connections only from the computer it runs on.
  Install and pair from a computer.
- **User Library:** Live's User Library can be moved. Use the location set in Live's preferences if
  it differs from the default.
- **Testing:** Automated tests use a Live API mock, not Ableton Live. Real compatibility requires
  manual testing in Ableton Live. Report your Live version and operating system if the integration
  behaves differently.
