# Website Blocker

A tiny Windows app that blocks distracting websites with one click.

It adds the sites to the Windows **hosts** file so they point to your own
computer (`127.0.0.1`) and can't load in any browser. Switch it off and they
work again.

## Features

- One big on/off switch (or press **Space**)
- "Blocking for …" timer
- **Edit sites** pop-up to change the blocked list
- Closing the window doesn't change anything: blocking stays on until you switch it off
- No dependencies beyond Python (uses tkinter)

## Usage

**Run directly:** double-click `Website Blocker.pyw` (needs [Python](https://www.python.org/) on Windows).
Windows asks for admin rights, which are needed to edit the hosts file.

**Build an .exe:** double-click `Build EXE.bat`. It installs PyInstaller and
creates `Website Blocker.exe` in the same folder.

The site list is stored in `%APPDATA%\WebsiteBlocker\sites.txt`.

## Tips

- If a site still loads after blocking, restart the browser. Sites that work
  as installed web apps (like X) may need their stored data cleared in
  `chrome://serviceworker-internals` and `chrome://settings/content/all`.
- The hosts file has no wildcards, so sites that load content from several
  addresses (e.g. X: `api.x.com`, `pbs.twimg.com`) need each one listed.
