"""Small graphical installer for the Mantra Remote Script."""

import platform
import plistlib
import queue
import ssl
import tempfile
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

import certifi

from install_remote_script import (
    InstallerError,
    _candidate_remote_scripts,
    _download_archive,
    _windows_known_folder,
    fetch_latest_stable_release,
    install_archive,
)


FRONTEND_URL = "https://mantra.taoflowaudio.com"
DESKTOP_FOLDER_ID = "B4BFCC3A-DB2C-424C-B029-7FE99A87C641"


def create_shortcut(system, home):
    if system == "Darwin":
        desktop = Path(home) / "Desktop"
        name = "Mantra.webloc"
        content = plistlib.dumps({"URL": FRONTEND_URL})
    elif system == "Windows":
        desktop = _windows_known_folder(DESKTOP_FOLDER_ID)
        name = "Mantra.url"
        content = f"[InternetShortcut]\r\nURL={FRONTEND_URL}\r\n".encode("utf-8")
    else:
        raise InstallerError("Desktop shortcuts are supported on macOS and Windows only.")
    shortcut = desktop / name
    try:
        with shortcut.open("xb") as file:
            file.write(content)
    except FileExistsError as error:
        raise InstallerError(f"The shortcut {shortcut} already exists; it was not overwritten.") from error
    except OSError as error:
        raise InstallerError(f"Could not create the desktop shortcut: {error}") from error
    return shortcut


def install(shortcut_requested):
    system = platform.system()
    destination = _candidate_remote_scripts(system, Path.home())
    context = ssl.create_default_context()
    context.load_verify_locations(cafile=certifi.where())
    release = fetch_latest_stable_release(context)
    with tempfile.TemporaryDirectory(prefix="mantra-release-") as temp_dir:
        archive = Path(temp_dir) / "release.zip"
        _download_archive(release["zipball_url"], archive, context)
        target = install_archive(archive, destination, release)

    shortcut_error = None
    if shortcut_requested:
        try:
            create_shortcut(system, Path.home())
        except InstallerError as error:
            shortcut_error = str(error)
    return release["tag_name"], target, shortcut_error


def main():
    root = tk.Tk()
    root.title("Install Mantra")
    root.resizable(False, False)
    frame = ttk.Frame(root, padding=24)
    frame.grid(sticky="nsew")
    ttk.Label(frame, text="Install Mantra", font=("TkDefaultFont", 18, "bold")).grid(
        row=0, column=0, sticky="w"
    )
    ttk.Label(
        frame,
        text="Close Ableton Live, then install the latest Remote Script into the default User Library.",
        wraplength=380,
    ).grid(row=1, column=0, sticky="w", pady=(12, 8))
    shortcut = tk.BooleanVar(value=False)
    ttk.Checkbutton(frame, text="Add a desktop shortcut to Mantra", variable=shortcut).grid(
        row=2, column=0, sticky="w"
    )
    status = ttk.Label(frame, text="")
    status.grid(row=3, column=0, sticky="w", pady=(12, 0))
    messages = queue.Queue()

    def worker(add_shortcut):
        try:
            messages.put(("success", install(add_shortcut)))
        except Exception as error:
            messages.put(("error", str(error) or type(error).__name__))

    def poll():
        try:
            result, value = messages.get_nowait()
        except queue.Empty:
            root.after(100, poll)
            return
        button.config(state="normal")
        root.protocol("WM_DELETE_WINDOW", root.destroy)
        status.config(text="")
        if result == "error":
            messagebox.showerror("Installation failed", value, parent=root)
            return
        tag, target, shortcut_error = value
        text = (
            f"Mantra {tag} was installed in:\n{target}\n\n"
            "Start Ableton Live and select Mantra as a Control Surface, "
            f"then open {FRONTEND_URL}."
        )
        if shortcut_error:
            messagebox.showwarning(
                "Mantra installed; shortcut not created",
                text + "\n\n" + shortcut_error,
                parent=root,
            )
        else:
            messagebox.showinfo("Installation complete", text, parent=root)
        root.destroy()

    def start():
        button.config(state="disabled")
        root.protocol("WM_DELETE_WINDOW", lambda: None)
        status.config(text="Downloading and installing...")
        threading.Thread(target=worker, args=(shortcut.get(),), daemon=True).start()
        root.after(100, poll)

    button = ttk.Button(frame, text="Install", command=start)
    button.grid(row=4, column=0, sticky="e", pady=(12, 0))
    root.mainloop()


if __name__ == "__main__":
    main()
