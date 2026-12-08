# Install Mantra

Mantra's hosted browser app does not need a local frontend installation. To control Ableton Live,
install the **Mantra Remote Script** into Live's User Library. You do not need an account, Node.js,
Docker, administrator rights, or an LLM service for this installation.

## Before you begin

- Ableton Live installed on macOS or Windows. This is the intended platform scope for the installer;
  real OS/Live-version compatibility has not been verified across all releases.
- Internet access to GitHub for the stable release and to the hosted web app.
- Python 3 available as `python3` on macOS, or through the Windows Python Launcher (`py -3`).
- Live closed while installing or updating, to avoid replacing files in use.

The installer checks GitHub's published release records for the latest non-draft, non-prerelease
release of [mantra-remote-script](https://github.com/jbflow/mantra-remote-script). It downloads
that release's source archive by its release tag, not the development branch. It only copies
Python source files needed by the Remote Script.

**Release availability:** The upstream repository currently has no published releases. The installer
will stop and explain this rather than install unreviewed branch code. Once a stable release is
published, the same installer will discover it without a hardcoded version.

## Guided install

1. Download this repository, then open the `installer` folder.
2. On macOS, double-click `Install Mantra.command`. On Windows, double-click `Install Mantra.bat`.
   The scripts show progress in a terminal window and pause before closing.
3. Confirm the suggested `Remote Scripts` folder. If Ableton's User Library is in a custom
   location, enter its `Remote Scripts` folder when prompted.
4. Confirm the published release and install location. No administrator permission is requested.
5. Follow the [Ableton Live connection guide](ABLETON_LIVE.md) to enable the Remote Script in Live,
   open the hosted app, and connect.

If double-click launch is blocked by platform security settings, use the commands below. The
installer itself uses only the Python standard library.

Python must have a working trusted certificate store to connect securely to GitHub. If Python
reports a certificate verification error, repair/install that Python distribution's certificate
store and retry; do not disable HTTPS certificate verification.

### macOS

The default User Library location is usually
`~/Music/Ableton/User Library/Remote Scripts`. Open Terminal in the `installer` directory and run:

```sh
python3 install_remote_script.py
```

### Windows

The default User Library is usually under
`%USERPROFILE%\Documents\Ableton\User Library\Remote Scripts`. Open Command Prompt in the
`installer` directory and run:

```bat
py -3 install_remote_script.py
```

### Custom location or unattended run

Pass the full `Remote Scripts` directory if the User Library is elsewhere:

```sh
python3 install_remote_script.py --remote-scripts-dir "/path/to/User Library/Remote Scripts"
```

On Windows, use the same option with `py -3` and quote the path. Add `--yes` to skip the final
confirmation after providing a location. This option is intended for scripted installs; it does
not bypass release checks or the safety checks for existing folders.

## Updating or reinstalling

Run the same installer again. It checks the newest published stable release and replaces only an
existing Mantra folder that was installed by this installer and whose contents still match its
installer manifest. Replacing the managed folder removes files that belonged to the previous
Mantra release, including files that are no longer in the new release.

The installer refuses to replace an unmarked `Mantra` folder or a folder with unexpected or
modified files. This protects manual installations and user changes. Preserve that folder, then
move it out of `Remote Scripts` yourself if you want to migrate to an installer-managed copy.
Other Remote Script folders are never touched.

## Installation verification

On success, the installer prints the installed release tag and destination and verifies that the
installed package contains `__init__.py` and `Mantra.py`. Then:

1. Start Ableton Live and select **Mantra** in Preferences > Link, Tempo & MIDI > Control Surface.
2. Open the hosted [Mantra app](https://mantra.taoflowaudio.com).
3. Confirm the app reports a Live connection and current session state.
4. Use a simple supported command, then confirm the result in Live.

Mock-based tests cannot replace steps 1-4. See [Troubleshooting](TROUBLESHOOTING.md) if the script
does not appear or the app cannot connect.

## Desktop app-style shortcut

The [`desktop/`](../desktop/) folder contains native URL shortcut files: `.webloc` for macOS,
`.url` for Windows, and `.desktop` for Linux desktops. Copy the file for your platform to your
Desktop and open it. It launches the hosted website in the default browser; it installs no browser
engine, does not bundle the frontend, and does not install the Remote Script.

Alternatively, open the app in a supported browser and use its **Install app** or **Create
shortcut** menu item if available.

## Platform and version limits

- The installer has explicit path detection for macOS and Windows. Linux is not supported by this
  Ableton installation workflow.
- Ableton Live's User Library can be moved. Confirm the path in Live's settings if the suggested
  directory is not the one your Live installation uses.
- The Remote Script imports Ableton's bundled `ableton.v2` and `_Framework` APIs. The project does
  not currently publish a tested Live-version compatibility matrix; the Live API mock's
  Live 12.3.6 stub origin is not a compatibility guarantee.
- Real compatibility requires manual testing in Ableton Live. The Docker suite tests against a
  mock, not Live itself.
