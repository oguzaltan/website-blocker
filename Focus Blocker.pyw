"""
Focus Blocker - block distracting websites with one click (Windows).

Double-click this file to open it (Windows will ask for admin rights,
which are needed to edit the hosts file).

- Click the switch (or press Space) to turn blocking on or off.
- Closing the window does NOT change anything: if blocking is on, it stays on
  until you open the app again and switch it off.
- Click "Edit sites" at the bottom to change the blocked sites. The list is
  stored in %APPDATA%\\FocusBlocker\\sites.txt.
"""

# Starting list, used only the first time the app runs.
DEFAULT_SITES = [
    "youtube.com",
    "reddit.com",
    "instagram.com",
    "eksisozluk.com",
    "news.ycombinator.com",
    # X / Twitter needs several addresses:
    "x.com", "api.x.com", "mobile.x.com",
    "twitter.com", "api.twitter.com", "mobile.twitter.com",
    "abs.twimg.com", "pbs.twimg.com", "video.twimg.com",
]

import ctypes
import os
import platform
import subprocess
import sys
import tkinter as tk
from datetime import datetime
from tkinter import messagebox

IS_WINDOWS = platform.system() == "Windows"
HOSTS = (r"C:\Windows\System32\drivers\etc\hosts" if IS_WINDOWS else "/etc/hosts")
START_MARK = "# >>> focus_blocker start >>>"
END_MARK = "# <<< focus_blocker end <<<"
DATA_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "FocusBlocker")
SITES_FILE = os.path.join(DATA_DIR, "sites.txt")

# Colours
BG = "#15171c"
TEXT = "#e8eaed"
MUTED = "#8a8f98"
ON = "#4ade80"
OFF = "#3a3f4a"
FONT = "Segoe UI"


# ---------------------------------------------------------------- admin rights
def ensure_admin() -> None:
    """Restart this program with admin rights if it doesn't have them."""
    if not IS_WINDOWS:
        return
    try:
        if ctypes.windll.shell32.IsUserAnAdmin():
            return
    except Exception:
        return
    if getattr(sys, "frozen", False):          # running as a PyInstaller .exe
        exe, params = sys.executable, ""
    else:
        exe = sys.executable
        if exe.lower().endswith("python.exe"):
            exe = exe[:-len("python.exe")] + "pythonw.exe"
        params = f'"{os.path.abspath(__file__)}"'
    ctypes.windll.shell32.ShellExecuteW(None, "runas", exe, params, None, 1)
    sys.exit(0)


# ------------------------------------------------------------------ hosts file
def clean_site(s: str) -> str:
    s = s.strip().lower()
    for prefix in ("https://", "http://"):
        if s.startswith(prefix):
            s = s[len(prefix):]
    s = s.split("/")[0]
    return s[4:] if s.startswith("www.") else s


def tidy(sites) -> list:
    return list(dict.fromkeys(s for s in map(clean_site, sites) if s and not s.startswith("#")))


def load_sites() -> list:
    if not os.path.exists(SITES_FILE):
        save_sites(DEFAULT_SITES)
    with open(SITES_FILE, encoding="utf-8") as f:
        return tidy(f.read().splitlines())


def save_sites(sites) -> None:
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(SITES_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(tidy(sites)) + "\n")


def read_hosts() -> str:
    with open(HOSTS, encoding="utf-8", errors="ignore") as f:
        return f.read()


def strip_block(text: str) -> str:
    if START_MARK not in text:
        return text
    before, _, rest = text.partition(START_MARK)
    _, _, after = rest.partition(END_MARK)
    return before.rstrip("\n") + "\n" + after.lstrip("\n")


def blocked_since():
    """Return when blocking started, or None if not blocking."""
    for line in read_hosts().splitlines():
        if line.startswith(START_MARK):
            try:
                return datetime.fromisoformat(line[len(START_MARK):].strip())
            except ValueError:
                return datetime.now()
    return None


def write_block(sites, since=None) -> None:
    """Block the given sites (or unblock everything if sites is empty)."""
    text = strip_block(read_hosts())
    if sites:
        since = since or datetime.now()
        lines = [f"{START_MARK} {since.isoformat(timespec='seconds')}"]
        for site in sites:
            for host in (site, "www." + site):
                lines += [f"127.0.0.1 {host}", f"::1 {host}"]
        lines.append(END_MARK)
        text = text.rstrip("\n") + "\n\n" + "\n".join(lines) + "\n"
    with open(HOSTS, "w", encoding="utf-8") as f:
        f.write(text)
    if IS_WINDOWS:
        subprocess.run(["ipconfig", "/flushdns"], capture_output=True,
                       creationflags=subprocess.CREATE_NO_WINDOW)


# ------------------------------------------------------------------------- UI
class Toggle(tk.Canvas):
    """A large animated on/off switch."""
    W, H, PAD = 132, 66, 6

    def __init__(self, master, command):
        super().__init__(master, width=self.W, height=self.H, bg=BG,
                         highlightthickness=0, cursor="hand2")
        self.command = command
        self.on = False
        self.knob_x = self._target()
        self.bind("<Button-1>", lambda e: self.command())
        self._draw()

    def _target(self):
        r = self.H / 2 - self.PAD
        return self.W - self.PAD - r if self.on else self.PAD + r

    def set(self, on: bool, animate=True):
        self.on = on
        if animate:
            self._animate()
        else:
            self.knob_x = self._target()
            self._draw()

    def _animate(self):
        target = self._target()
        step = (target - self.knob_x) * 0.35
        if abs(step) < 0.5:
            self.knob_x = target
            self._draw()
            return
        self.knob_x += step
        self._draw()
        self.after(12, self._animate)

    def _draw(self):
        self.delete("all")
        h, w = self.H, self.W
        col = ON if self.on else OFF
        self.create_oval(0, 0, h, h, fill=col, outline=col)
        self.create_oval(w - h, 0, w, h, fill=col, outline=col)
        self.create_rectangle(h / 2, 0, w - h / 2, h, fill=col, outline=col)
        r = h / 2 - self.PAD
        x, y = self.knob_x, h / 2
        self.create_oval(x - r, y - r, x + r, y + r, fill="#ffffff", outline="")


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Focus Blocker")
        self.configure(bg=BG)
        self.geometry("320x360")
        self.resizable(False, False)

        tk.Label(self, text="Focus", font=(FONT, 22, "bold"), fg=TEXT, bg=BG
                 ).pack(pady=(30, 0))
        tk.Label(self, text="Block distractions with one click", font=(FONT, 10),
                 fg=MUTED, bg=BG).pack()

        self.toggle = Toggle(self, self.on_toggle)
        self.toggle.pack(pady=(30, 14))

        self.status = tk.Label(self, font=(FONT, 13, "bold"), bg=BG)
        self.status.pack()
        self.timer = tk.Label(self, font=(FONT, 10), fg=MUTED, bg=BG)
        self.timer.pack(pady=(2, 0))

        link = tk.Label(self, text="Edit sites", font=(FONT, 9, "underline"),
                        fg=MUTED, bg=BG, cursor="hand2")
        link.pack(side="bottom", pady=14)
        link.bind("<Button-1>", lambda e: self.edit_sites())
        link.bind("<Enter>", lambda e: link.config(fg=TEXT))
        link.bind("<Leave>", lambda e: link.config(fg=MUTED))

        self.bind("<space>", lambda e: self.on_toggle())

        try:
            self.since = blocked_since()
        except OSError as e:
            messagebox.showerror("Focus Blocker", f"Can't read the hosts file:\n{e}")
            self.since = None
        self.toggle.set(self.since is not None, animate=False)
        self.refresh()
        self.tick()

    def refresh(self):
        if self.since:
            self.status.config(text="Focus mode ON", fg=ON)
        else:
            self.status.config(text="Focus mode OFF", fg=MUTED)
            self.timer.config(text="Sites are reachable")

    def tick(self):
        if self.since:
            mins = int((datetime.now() - self.since).total_seconds() // 60)
            h, m = divmod(mins, 60)
            self.timer.config(text=f"Blocking for {h}h {m:02d}m" if h else f"Blocking for {m} min")
        self.after(20_000, self.tick)

    def apply(self, sites, since) -> bool:
        try:
            write_block(sites, since)
            return True
        except PermissionError:
            messagebox.showerror("Focus Blocker",
                                 "No permission to change the hosts file.\n"
                                 "Please run Focus Blocker as administrator.")
        except OSError as e:
            messagebox.showerror("Focus Blocker", f"Couldn't change the hosts file:\n{e}")
        return False

    def edit_sites(self):
        win = tk.Toplevel(self, bg=BG)
        win.title("Blocked sites")
        win.geometry("320x400")
        win.transient(self)
        win.grab_set()
        tk.Label(win, text="One site per line", font=(FONT, 10), fg=MUTED, bg=BG
                 ).pack(pady=(14, 6))
        box = tk.Text(win, font=("Consolas", 10), bg="#1e2128", fg=TEXT,
                      insertbackground=TEXT, relief="flat", padx=8, pady=6, wrap="none")
        box.insert("1.0", "\n".join(load_sites()))
        buttons = tk.Frame(win, bg=BG)
        buttons.pack(side="bottom", pady=12)
        box.pack(fill="both", expand=True, padx=16)
        box.focus_set()

        def save():
            sites = tidy(box.get("1.0", "end").splitlines())
            save_sites(sites)
            if self.since:   # blocking is on: apply the new list right away
                if sites:
                    self.apply(sites, self.since)
                else:
                    self.on_toggle()
            win.destroy()

        style = dict(font=(FONT, 10, "bold"), relief="flat", bd=0, cursor="hand2",
                     padx=16, pady=5, activeforeground=TEXT)
        tk.Button(buttons, text="Save", command=save, bg=ON, fg="#10241a",
                  activebackground="#6ee7a0", **style).pack(side="left", padx=6)
        tk.Button(buttons, text="Cancel", command=win.destroy, bg=OFF, fg=TEXT,
                  activebackground="#4a505c", **style).pack(side="left", padx=6)

    def on_toggle(self):
        turn_on = self.since is None
        sites = load_sites() if turn_on else []
        if turn_on and not sites:
            messagebox.showinfo("Focus Blocker", "Add at least one site first (Edit sites).")
            return
        since = datetime.now() if turn_on else None
        if not self.apply(sites, since):
            return
        self.since = since
        self.toggle.set(turn_on)
        self.refresh()
        self.tick()


if __name__ == "__main__":
    ensure_admin()
    if IS_WINDOWS:
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)   # sharp text on HiDPI screens
        except Exception:
            pass
    App().mainloop()
