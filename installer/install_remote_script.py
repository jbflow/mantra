#!/usr/bin/env python3
"""Install the latest published stable Mantra Ableton Remote Script release."""

import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import stat
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath


REPOSITORY = "jbflow/mantra-remote-script"
RELEASES_API = f"https://api.github.com/repos/{REPOSITORY}/releases"
USER_AGENT = "Mantra-Remote-Script-Installer"
INSTALLER_ID = "mantra-remote-script-installer"
TARGET_NAME = "Mantra"
MARKER_NAME = ".mantra-install.json"
MAX_ARCHIVE_BYTES = 50 * 1024 * 1024
EXCLUDED_PARTS = {".git", ".github", "__pycache__", "build", "dist", "tests", "test", "venv"}


class InstallerError(Exception):
    """A user-actionable installer failure."""


def select_latest_stable_release(releases):
    """Select the newest published, non-draft, non-prerelease GitHub release."""
    stable = [
        release
        for release in releases
        if isinstance(release, dict)
        and release.get("draft") is False
        and release.get("prerelease") is False
        and release.get("published_at")
        and release.get("tag_name")
        and release.get("zipball_url")
    ]
    if not stable:
        raise InstallerError(
            "No published stable Remote Script release was found. "
            f"Check https://github.com/{REPOSITORY}/releases and try again after a stable "
            "release is published. Development branches are not installed."
        )
    return max(stable, key=lambda release: release["published_at"])


def fetch_latest_stable_release(ssl_context=None):
    request = urllib.request.Request(
        RELEASES_API,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": USER_AGENT,
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30, context=ssl_context) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        raise InstallerError(
            f"GitHub could not provide release information (HTTP {error.code}). "
            "Check your internet connection and try again."
        ) from error
    except urllib.error.URLError as error:
        raise InstallerError(
            f"Could not reach GitHub to check for a release: {error.reason}"
        ) from error
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise InstallerError("GitHub returned invalid release information.") from error

    if not isinstance(data, list):
        raise InstallerError("GitHub returned an unexpected release response.")
    return select_latest_stable_release(data)


def _download_archive(url, destination, ssl_context=None):
    parsed_url = urllib.parse.urlparse(url)
    expected_path = f"/repos/{REPOSITORY}/zipball/"
    if (
        parsed_url.scheme != "https"
        or parsed_url.hostname != "api.github.com"
        or not parsed_url.path.startswith(expected_path)
    ):
        raise InstallerError("GitHub provided an unexpected source archive URL.")

    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=60, context=ssl_context) as response:
            final_host = urllib.parse.urlparse(response.geturl()).hostname
            if final_host not in {"api.github.com", "codeload.github.com", "github.com"}:
                raise InstallerError("The release archive redirected to an unexpected host.")
            content_length = response.headers.get("Content-Length")
            if content_length and int(content_length) > MAX_ARCHIVE_BYTES:
                raise InstallerError("The release archive is larger than the installer allows.")
            total = 0
            with destination.open("wb") as archive_file:
                while True:
                    chunk = response.read(64 * 1024)
                    if not chunk:
                        break
                    total += len(chunk)
                    if total > MAX_ARCHIVE_BYTES:
                        raise InstallerError(
                            "The release archive is larger than the installer allows."
                        )
                    archive_file.write(chunk)
    except urllib.error.HTTPError as error:
        raise InstallerError(
            f"GitHub could not download the release archive (HTTP {error.code})."
        ) from error
    except urllib.error.URLError as error:
        raise InstallerError(f"Could not download the release archive: {error.reason}") from error
    except (OSError, ValueError) as error:
        raise InstallerError(f"Could not save the release archive: {error}") from error


def _safe_archive_paths(archive):
    paths = []
    for info in archive.infolist():
        name = info.filename
        if "\\" in name or "\x00" in name:
            raise InstallerError("The release archive contains an unsafe file path.")
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts or any(":" in part for part in path.parts):
            raise InstallerError("The release archive contains an unsafe file path.")
        mode = (info.external_attr >> 16) & 0o170000
        if stat.S_ISLNK(mode):
            continue
        paths.append((info, path))
    return paths


def _source_root(paths):
    roots = {
        path.parent
        for info, path in paths
        if not info.is_dir() and path.name == "Mantra.py"
    }
    valid_roots = [
        root
        for root in roots
        if any(
            not info.is_dir() and path == root / "__init__.py"
            for info, path in paths
        )
    ]
    if len(valid_roots) != 1:
        raise InstallerError(
            "The release archive does not contain one valid Mantra Remote Script package."
        )
    return valid_roots[0]


def _managed_python_files(archive, paths, root):
    files = {}
    total_size = 0
    for info, path in paths:
        if info.is_dir() or path.suffix != ".py":
            continue
        try:
            relative = path.relative_to(root)
        except ValueError:
            continue
        if not relative.parts or any(
            part in EXCLUDED_PARTS or part.startswith(".") for part in relative.parts
        ):
            continue
        if not relative.parts[-1].endswith(".py"):
            continue
        if relative.as_posix() in files:
            raise InstallerError("The release archive contains duplicate Python files.")
        total_size += info.file_size
        if total_size > MAX_ARCHIVE_BYTES:
            raise InstallerError("The unpacked Remote Script is larger than the installer allows.")
        files[relative.as_posix()] = archive.read(info)

    if "__init__.py" not in files or "Mantra.py" not in files:
        raise InstallerError("The release archive is missing required Remote Script files.")
    return files


def _read_managed_install(target):
    if target.is_symlink() or not target.is_dir():
        raise InstallerError(
            f"The destination {target} already exists and is not an installer-managed folder. "
            "Move it aside yourself to preserve its contents, then retry."
        )
    marker_path = target / MARKER_NAME
    try:
        marker = json.loads(marker_path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise InstallerError(
            f"The destination {target} already exists but was not installed by this installer. "
            "Move it aside yourself to preserve its contents, then retry."
        ) from error
    except (OSError, json.JSONDecodeError) as error:
        raise InstallerError(
            f"The installer manifest in {target} cannot be read. "
            "Preserve the folder and resolve it manually before retrying."
        ) from error

    if not isinstance(marker, dict) or marker.get("installer") != INSTALLER_ID:
        raise InstallerError(
            f"The destination {target} is not managed by this installer. "
            "Move it aside yourself to preserve its contents, then retry."
        )
    expected = marker.get("files")
    expected_dirs = marker.get("directories")
    if not isinstance(expected, dict) or not isinstance(expected_dirs, list):
        raise InstallerError(f"The installer manifest in {target} is invalid.")

    actual_files = set()
    actual_dirs = set()
    for path in target.rglob("*"):
        relative = path.relative_to(target).as_posix()
        if path.is_symlink():
            raise InstallerError(
                f"The Mantra folder {target} contains a symbolic link. "
                "Preserve the folder and resolve it manually before retrying."
            )
        if relative == MARKER_NAME:
            continue
        if path.is_file():
            if path.parent.name == "__pycache__":
                match = re.fullmatch(r"(.+)\.cpython-\d+(?:\.opt-[12])?\.pyc", path.name)
                source = (path.parent.parent / (match.group(1) + ".py")) if match else None
                if source is not None and source.relative_to(target).as_posix() in expected:
                    continue
            actual_files.add(relative)
        elif path.is_dir():
            if path.name == "__pycache__":
                continue
            actual_dirs.add(relative)
    if actual_files != set(expected) or actual_dirs != set(expected_dirs):
        raise InstallerError(
            f"The Mantra folder {target} contains unexpected files. "
            "Preserve the folder and resolve it manually before retrying."
        )
    for relative, expected_hash in expected.items():
        try:
            actual_hash = hashlib.sha256((target / relative).read_bytes()).hexdigest()
        except OSError as error:
            raise InstallerError(f"Could not verify the installed file {relative}: {error}") from error
        if actual_hash != expected_hash:
            raise InstallerError(
                f"The installed file {relative} was changed after installation. "
                "Preserve the folder and resolve it manually before retrying."
            )


def install_archive(archive_path, remote_scripts_dir, release):
    remote_scripts = Path(remote_scripts_dir).expanduser()
    target = remote_scripts / TARGET_NAME
    if target.exists() or target.is_symlink():
        _read_managed_install(target)

    try:
        remote_scripts.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        raise InstallerError(f"Could not create the Remote Scripts folder: {error}") from error

    try:
        with zipfile.ZipFile(archive_path) as archive:
            paths = _safe_archive_paths(archive)
            root = _source_root(paths)
            files = _managed_python_files(archive, paths, root)
    except zipfile.BadZipFile as error:
        raise InstallerError("The downloaded release is not a valid ZIP archive.") from error
    except OSError as error:
        raise InstallerError(f"Could not read the downloaded release: {error}") from error

    try:
        with tempfile.TemporaryDirectory(prefix=".mantra-install-", dir=remote_scripts) as temp_dir:
            staged = Path(temp_dir) / TARGET_NAME
            staged.mkdir()
            for relative, content in files.items():
                destination = staged / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(content)
            marker = {
                "installer": INSTALLER_ID,
                "release": release["tag_name"],
                "files": {
                    relative: hashlib.sha256(content).hexdigest()
                    for relative, content in files.items()
                },
                "directories": sorted(
                    {
                        parent.as_posix()
                        for relative in files
                        for parent in PurePosixPath(relative).parents
                        if parent.as_posix() != "."
                    }
                ),
            }
            (staged / MARKER_NAME).write_text(
                json.dumps(marker, indent=2) + "\n", encoding="utf-8"
            )

            if not (staged / "__init__.py").is_file() or not (staged / "Mantra.py").is_file():
                raise InstallerError("Installation verification failed: required files are missing.")

            backup = None
            if target.exists():
                backup = remote_scripts / f".Mantra-backup-{os.getpid()}"
                if backup.exists():
                    raise InstallerError(f"Could not create a safe upgrade backup at {backup}.")
                os.replace(target, backup)
            try:
                os.replace(staged, target)
            except OSError as error:
                if backup is not None:
                    try:
                        os.replace(backup, target)
                    except OSError as rollback_error:
                        raise InstallerError(
                            f"Upgrade failed and the previous installation could not be put "
                            f"back in place. Its backup is preserved at {backup}; restore it "
                            "manually before retrying."
                        ) from rollback_error
                raise InstallerError(f"Could not install Mantra into {target}: {error}") from error

            if backup is not None:
                try:
                    shutil.rmtree(backup)
                except OSError as error:
                    print(
                        f"Warning: the new release is installed, but the previous managed "
                        f"backup could not be removed: {backup} ({error})",
                        file=sys.stderr,
                    )
    except InstallerError:
        raise
    except OSError as error:
        raise InstallerError(f"Could not install Mantra into {target}: {error}") from error
    return target


def _candidate_remote_scripts(system, home):
    home = Path(home)
    if system == "Darwin":
        libraries = [
            home / "Music" / "Ableton" / "User Library",
            home / "Documents" / "Ableton" / "User Library",
        ]
    elif system == "Windows":
        libraries = [
            _windows_known_folder("FDD39AD0-238F-46AF-ADB4-6C85480369C7")
            / "Ableton" / "User Library",
            home / "OneDrive" / "Documents" / "Ableton" / "User Library",
        ]
        one_drive = os.environ.get("OneDrive")
        if one_drive:
            libraries.append(Path(one_drive) / "Documents" / "Ableton" / "User Library")
    else:
        raise InstallerError(
            "This installer supports Ableton Live User Library path detection on macOS and "
            "Windows only. Linux Live installations are not supported by this workflow."
        )

    existing_libraries = [library for library in libraries if library.is_dir()]
    if existing_libraries:
        return existing_libraries[0] / "Remote Scripts"
    raise InstallerError(
        "Ableton Live's User Library could not be found in its usual location. "
        "Open Ableton Live at least once and check that its User Library exists. "
        "Custom User Library locations are not detected by this installer."
    )


def _windows_known_folder(folder_id):
    import ctypes
    import uuid

    shell32 = ctypes.windll.shell32
    ole32 = ctypes.windll.ole32
    guid = (ctypes.c_ubyte * 16).from_buffer_copy(uuid.UUID(folder_id).bytes_le)
    path = ctypes.c_wchar_p()
    result = shell32.SHGetKnownFolderPath(ctypes.byref(guid), 0, None, ctypes.byref(path))
    if result != 0:
        raise InstallerError(f"Windows could not locate a required user folder (error {result}).")
    try:
        return Path(path.value)
    finally:
        ole32.CoTaskMemFree(ctypes.cast(path, ctypes.c_void_p))


def _confirm_install(release, destination, assume_yes):
    print(f"Latest published stable release: {release['tag_name']}")
    print(f"Install location: {destination}")
    if assume_yes:
        return
    try:
        answer = input("Install this release? [y/N]: ").strip().lower()
    except EOFError as error:
        raise InstallerError(
            "No interactive confirmation is available. Re-run with --yes after checking the "
            "release and destination."
        ) from error
    if answer not in {"y", "yes"}:
        raise InstallerError("Installation cancelled.")


def _choose_destination(suggested, explicit_path, assume_yes):
    if explicit_path:
        return Path(explicit_path).expanduser()
    if assume_yes:
        return suggested
    print(f"Suggested Remote Scripts folder: {suggested}")
    try:
        entered = input(
            "Press Return to use it, or enter a different Remote Scripts folder: "
        ).strip()
    except EOFError as error:
        raise InstallerError(
            "No interactive path selection is available. Re-run with "
            "--remote-scripts-dir and --yes."
        ) from error
    return Path(entered).expanduser() if entered else suggested


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Install the latest published stable Mantra Ableton Remote Script release."
    )
    parser.add_argument(
        "--remote-scripts-dir",
        help="Full path to Ableton's Remote Scripts directory.",
    )
    parser.add_argument(
        "--yes",
        action="store_true",
        help="Skip the install confirmation (release and destination are still checked).",
    )
    args = parser.parse_args(argv)

    try:
        system = platform.system()
        if system not in {"Darwin", "Windows"}:
            raise InstallerError(
                "This installer supports macOS and Windows Ableton installations only."
            )
        suggested = None if args.remote_scripts_dir else _candidate_remote_scripts(system, Path.home())
        destination = _choose_destination(
            suggested, args.remote_scripts_dir, args.yes
        )

        print(
            "Checking GitHub for the latest published stable Remote Script release...",
            flush=True,
        )
        release = fetch_latest_stable_release()
        _confirm_install(release, destination, args.yes)
        print("Downloading the release source archive...", flush=True)
        with tempfile.TemporaryDirectory(prefix="mantra-release-") as temp_dir:
            archive_path = Path(temp_dir) / "release.zip"
            _download_archive(release["zipball_url"], archive_path)
            installed = install_archive(archive_path, destination, release)

        print(f"Installed Mantra {release['tag_name']} to {installed}")
        print(
            "Next: start Ableton Live, select Mantra under Preferences > Link, Tempo & MIDI > "
            "Control Surface, then open https://mantra.taoflowaudio.com and connect."
        )
        return 0
    except InstallerError as error:
        print(f"Installation failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
