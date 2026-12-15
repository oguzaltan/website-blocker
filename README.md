# Website Blocker

A tiny app for **Windows and macOS** that blocks distracting websites with one click.

It adds the sites to your computer's **hosts** file so they point to your own
computer (`127.0.0.1`) and can't load in any browser. Switch it off and they
work again.

## Features

- One big on/off switch (or press **Space**)
- "Blocking for …" timer
- **Edit sites** pop-up to change the blocked list
- Closing the window doesn't change anything: blocking stays on until you switch it off
- Portable: no installation, no Python needed

## Download

**Windows:** [Download Website-Blocker.exe](../../releases/latest/download/Website-Blocker.exe)
and run it. Windows asks for admin rights, which are needed to edit the hosts file.

**macOS (Apple Silicon, M1 and newer):** [Download Website-Blocker-macOS.zip](../../releases/latest/download/Website-Blocker-macOS.zip),
unzip it and move **Website Blocker** to Applications. The app asks for your Mac
password each time you switch blocking on or off.

> The app isn't signed by Apple, so the first time macOS refuses to open it.
> Go to **System Settings → Privacy & Security**, scroll down and click
> **Open Anyway**. Or run once in Terminal:
> `xattr -dr com.apple.quarantine "/Applications/Website Blocker.app"`

Both versions are built automatically by GitHub Actions
([`.github/workflows/build.yml`](.github/workflows/build.yml)) every time the
code on `main` changes, and published under [Releases](../../releases/latest).

**Run from source instead:** run `Website Blocker.pyw` with [Python](https://www.python.org/).

The site list is stored in `%APPDATA%\WebsiteBlocker\sites.txt` (Windows) or
`~/Library/Application Support/WebsiteBlocker/sites.txt` (macOS).

## Tips

- If a site still loads after blocking, restart the browser. Sites that work
  as installed web apps (like X) may need their stored data cleared in
  `chrome://serviceworker-internals` and `chrome://settings/content/all`.
- The hosts file has no wildcards, so sites that load content from several
  addresses (e.g. X: `api.x.com`, `pbs.twimg.com`) need each one listed.
