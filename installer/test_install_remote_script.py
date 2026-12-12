import json
import os
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

import installer_gui
from install_remote_script import (
    InstallerError,
    _candidate_remote_scripts,
    fetch_latest_stable_release,
    install_archive,
    select_latest_stable_release,
)


def make_archive(path, files):
    with zipfile.ZipFile(path, "w") as archive:
        for name, content in files.items():
            archive.writestr(name, content)


def release(tag, published_at):
    return {
        "draft": False,
        "prerelease": False,
        "published_at": published_at,
        "tag_name": tag,
        "zipball_url": (
            "https://api.github.com/repos/jbflow/mantra-remote-script/zipball/" + tag
        ),
    }


class FakeResponse:
    def __init__(self, content, url):
        self.content = content
        self.url = url
        self.headers = {}

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return None

    def read(self, *_args):
        return self.content

    def geturl(self):
        return self.url


class ReleaseSelectionTests(unittest.TestCase):
    def test_selects_newest_published_stable_release(self):
        releases = [
            release("v1.0", "2026-01-01T00:00:00Z"),
            {**release("v2.0-rc", "2026-04-01T00:00:00Z"), "prerelease": True},
            {**release("v3-draft", "2026-05-01T00:00:00Z"), "draft": True},
            release("v1.1", "2026-02-01T00:00:00Z"),
        ]
        self.assertEqual(select_latest_stable_release(releases)["tag_name"], "v1.1")

    def test_fails_when_there_are_no_published_stable_releases(self):
        with self.assertRaisesRegex(InstallerError, "No published stable"):
            select_latest_stable_release([])

    def test_fetches_published_stable_release_metadata(self):
        response = FakeResponse(
            json.dumps([release("v1.2.3", "2026-02-01T00:00:00Z")]).encode("utf-8"),
            "https://api.github.com/repos/jbflow/mantra-remote-script/releases",
        )
        with patch("install_remote_script.urllib.request.urlopen", return_value=response):
            latest = fetch_latest_stable_release()
        self.assertEqual(latest["tag_name"], "v1.2.3")

    def test_fetch_reports_no_stable_release_from_api(self):
        response = FakeResponse(
            json.dumps([]).encode("utf-8"),
            "https://api.github.com/repos/jbflow/mantra-remote-script/releases",
        )
        with patch("install_remote_script.urllib.request.urlopen", return_value=response):
            with self.assertRaisesRegex(InstallerError, "No published stable"):
                fetch_latest_stable_release()


class InstallationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.remote_scripts = self.root / "Remote Scripts"
        self.archive = self.root / "release.zip"

    def tearDown(self):
        self.temp.cleanup()

    def write_release(self, files):
        make_archive(self.archive, files)

    def test_upgrade_replaces_old_managed_files_and_preserves_other_scripts(self):
        other_script = self.remote_scripts / "OtherScript"
        other_script.mkdir(parents=True)
        (other_script / "__init__.py").write_text("unrelated", encoding="utf-8")

        self.write_release(
            {
                "release-a/__init__.py": "from .Mantra import Mantra\n",
                "release-a/Mantra.py": "old code\n",
                "release-a/old_module.py": "obsolete\n",
                "release-a/handlers/__init__.py": "",
            }
        )
        target = install_archive(self.archive, self.remote_scripts, release("v1", "2026-01-01"))
        self.assertTrue((target / "old_module.py").exists())

        self.write_release(
            {
                "release-b/__init__.py": "from .Mantra import Mantra\n",
                "release-b/Mantra.py": "new code\n",
                "release-b/handlers/__init__.py": "",
            }
        )
        target = install_archive(self.archive, self.remote_scripts, release("v2", "2026-02-01"))
        marker = json.loads((target / ".mantra-install.json").read_text(encoding="utf-8"))

        self.assertEqual(marker["release"], "v2")
        self.assertEqual((target / "Mantra.py").read_text(encoding="utf-8"), "new code\n")
        self.assertFalse((target / "old_module.py").exists())
        self.assertTrue((other_script / "__init__.py").exists())
        self.assertEqual(
            {path.name for path in self.remote_scripts.iterdir()},
            {"Mantra", "OtherScript"},
        )

    def test_refuses_to_replace_unmanaged_or_modified_installations(self):
        self.write_release(
            {
                "release/__init__.py": "",
                "release/Mantra.py": "code\n",
            }
        )
        target = self.remote_scripts / "Mantra"
        target.mkdir(parents=True)
        (target / "keep.txt").write_text("user data", encoding="utf-8")
        with self.assertRaisesRegex(InstallerError, "not installed by this installer"):
            install_archive(self.archive, self.remote_scripts, release("v1", "2026-01-01"))
        self.assertEqual((target / "keep.txt").read_text(encoding="utf-8"), "user data")

        (target / "keep.txt").unlink()
        target.rmdir()
        install_archive(self.archive, self.remote_scripts, release("v1", "2026-01-01"))
        (target / "Mantra.py").write_text("local modification\n", encoding="utf-8")
        with self.assertRaisesRegex(InstallerError, "was changed"):
            install_archive(self.archive, self.remote_scripts, release("v2", "2026-02-01"))
        self.assertEqual((target / "Mantra.py").read_text(encoding="utf-8"), "local modification\n")

    def test_upgrade_allows_live_generated_bytecode_but_not_unrelated_cache_files(self):
        self.write_release({"release/__init__.py": "", "release/Mantra.py": "old\n"})
        target = install_archive(self.archive, self.remote_scripts, release("v1", "2026-01-01"))
        cache = target / "__pycache__"
        cache.mkdir()
        (cache / "Mantra.cpython-311.pyc").write_bytes(b"generated")
        self.write_release({"release/__init__.py": "", "release/Mantra.py": "new\n"})
        install_archive(self.archive, self.remote_scripts, release("v2", "2026-02-01"))
        self.assertEqual((target / "Mantra.py").read_text(), "new\n")
        cache.mkdir()
        (cache / "notes.txt").write_text("keep")
        with self.assertRaisesRegex(InstallerError, "unexpected files"):
            install_archive(self.archive, self.remote_scripts, release("v3", "2026-03-01"))
        self.assertEqual((cache / "notes.txt").read_text(), "keep")

    def test_failed_upgrade_restores_previous_installation(self):
        self.write_release(
            {
                "release-a/__init__.py": "",
                "release-a/Mantra.py": "old code\n",
            }
        )
        target = install_archive(self.archive, self.remote_scripts, release("v1", "2026-01-01"))
        self.write_release(
            {
                "release-b/__init__.py": "",
                "release-b/Mantra.py": "new code\n",
            }
        )
        real_replace = os.replace

        def fail_new_installation(source, destination):
            source_path = Path(source)
            if (
                source_path.name == "Mantra"
                and source_path.parent.name.startswith(".mantra-install-")
                and Path(destination) == target
            ):
                raise OSError("simulated replacement failure")
            return real_replace(source, destination)

        with patch("install_remote_script.os.replace", side_effect=fail_new_installation):
            with self.assertRaisesRegex(InstallerError, "Could not install Mantra"):
                install_archive(self.archive, self.remote_scripts, release("v2", "2026-02-01"))

        self.assertEqual((target / "Mantra.py").read_text(encoding="utf-8"), "old code\n")
        marker = json.loads((target / ".mantra-install.json").read_text(encoding="utf-8"))
        self.assertEqual(marker["release"], "v1")

    def test_rejects_archive_path_traversal(self):
        self.write_release(
            {
                "release/__init__.py": "",
                "release/Mantra.py": "code\n",
                "release/../../outside.py": "unsafe\n",
            }
        )
        with self.assertRaisesRegex(InstallerError, "unsafe file path"):
            install_archive(self.archive, self.remote_scripts, release("v1", "2026-01-01"))
        self.assertFalse((self.root / "outside.py").exists())

    def test_does_not_copy_tests_or_non_python_files(self):
        self.write_release(
            {
                "release/__init__.py": "",
                "release/Mantra.py": "code\n",
                "release/tests/test_example.py": "test\n",
                "release/README.md": "documentation\n",
                "release/handlers/__init__.py": "",
            }
        )
        target = install_archive(self.archive, self.remote_scripts, release("v1", "2026-01-01"))
        self.assertFalse((target / "tests").exists())
        self.assertFalse((target / "README.md").exists())
        self.assertTrue((target / "handlers" / "__init__.py").is_file())


class PlatformPathTests(unittest.TestCase):
    def test_detects_macos_user_library_path(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            home = Path(temp_dir)
            expected = home / "Music" / "Ableton" / "User Library" / "Remote Scripts"
            expected.mkdir(parents=True)
            self.assertEqual(_candidate_remote_scripts("Darwin", home), expected)

    def test_detects_windows_onedrive_user_library_path(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            home = Path(temp_dir) / "home"
            one_drive = Path(temp_dir) / "OneDrive"
            expected = one_drive / "Documents" / "Ableton" / "User Library" / "Remote Scripts"
            expected.mkdir(parents=True)
            with patch.dict(os.environ, {"OneDrive": str(one_drive)}, clear=True), patch(
                "install_remote_script._windows_known_folder", return_value=home / "Documents"
            ):
                self.assertEqual(_candidate_remote_scripts("Windows", home), expected)

    def test_creates_remote_scripts_in_detected_library(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            home = Path(temp_dir)
            library = home / "Music" / "Ableton" / "User Library"
            library.mkdir(parents=True)
            self.assertEqual(_candidate_remote_scripts("Darwin", home), library / "Remote Scripts")

    def test_missing_user_library_is_reported_instead_of_guessing(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            with self.assertRaisesRegex(InstallerError, "User Library could not be found"):
                _candidate_remote_scripts("Darwin", temp_dir)

    def test_windows_uses_redirected_documents_folder(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            home = Path(temp_dir)
            documents = home / "redirected"
            expected = documents / "Ableton" / "User Library" / "Remote Scripts"
            expected.parent.mkdir(parents=True)
            with patch.dict(os.environ, {}, clear=True), patch(
                "install_remote_script._windows_known_folder", return_value=documents
            ):
                self.assertEqual(_candidate_remote_scripts("Windows", home), expected)

    def test_rejects_linux_path_detection(self):
        with self.assertRaisesRegex(InstallerError, "macOS and Windows"):
            _candidate_remote_scripts("Linux", Path("/tmp"))


class GraphicalInstallerTests(unittest.TestCase):
    def test_shortcuts_open_hosted_frontend_and_never_overwrite_existing_files(self):
        import plistlib

        with tempfile.TemporaryDirectory() as temp_dir:
            home = Path(temp_dir)
            desktop = home / "Desktop"
            desktop.mkdir()
            mac = installer_gui.create_shortcut("Darwin", home)
            self.assertEqual(plistlib.loads(mac.read_bytes())["URL"], installer_gui.FRONTEND_URL)
            with patch("installer_gui._windows_known_folder", return_value=desktop):
                windows = installer_gui.create_shortcut("Windows", home)
                self.assertIn("URL=" + installer_gui.FRONTEND_URL, windows.read_text())
                with self.assertRaisesRegex(InstallerError, "already exists"):
                    installer_gui.create_shortcut("Windows", home)
            self.assertIn("URL=" + installer_gui.FRONTEND_URL, windows.read_text())

    def test_shortcut_failure_does_not_undo_successful_script_install(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            home = Path(temp_dir)
            remote_scripts = home / "User Library" / "Remote Scripts"
            remote_scripts.parent.mkdir()
            source = home / "source.zip"
            make_archive(source, {"release/__init__.py": "", "release/Mantra.py": "code"})
            current_release = release("v1", "2026-01-01")

            def download(_url, destination, _context):
                destination.write_bytes(source.read_bytes())

            with patch("installer_gui.platform.system", return_value="Darwin"), patch(
                "installer_gui.Path.home", return_value=home
            ), patch("installer_gui._candidate_remote_scripts", return_value=remote_scripts), patch(
                "installer_gui.fetch_latest_stable_release", return_value=current_release
            ), patch("installer_gui._download_archive", side_effect=download):
                tag, target, warning = installer_gui.install(True)
            self.assertEqual(tag, "v1")
            self.assertTrue((target / "Mantra.py").exists())
            self.assertIn("Could not create the desktop shortcut", warning)


if __name__ == "__main__":
    unittest.main()
