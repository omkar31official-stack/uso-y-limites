# Usage & Limits

A small floating widget for Windows that shows how much of your **Claude Code** and
**Codex** quota is left: the 5-hour session and the weekly limit, with the time each one
resets. It stays on top of every window, snaps to the screen edges like a magnet, and stays
out of your way.

[Leer en español](README.es.md)

<p align="center">
  <img src="docs/compact.png" alt="Compact widget: one ring per service" height="160">
  &nbsp;&nbsp;
  <img src="docs/expanded.png" alt="Expanded widget: session and weekly usage with reset times" height="320">
</p>

<sub>Images drawn with the widget's own renderer and demo data (`tools/render_screenshots.py`).</sub>

## Why

I use Claude Code and Codex every day and kept hitting the limits in the middle of a task.
Checking the usage page meant leaving what I was doing, so I wanted the numbers always in
sight, for both services at once, without a browser tab open.

## Features

- **Both services in one widget**, or just one of them. One ring per service: coral for
  Claude, green for Codex.
- **Hover to expand:** 5-hour and weekly usage, reset time, countdown and how fresh the data is.
- **Magnet:** snaps to the nearest edge or corner, slides along it, bounces off the walls
  and remembers its place, also across monitors.
- **Alerts:** a Windows notification when a 5-hour session reaches 90 %.
- **Reset celebrations:** a small animation when a limit resets.
- **Glass mode:** blurred, refracted background (optional).
- **Hides in full screen** (games, videos, presentations) and slows down its checks when
  you are away.
- **English and Spanish**, following the Windows display language. You can change it from
  the right-click menu.
- **No tokens handled:** sessions stay in Claude Code and Codex CLI. The widget never reads,
  copies or refreshes credentials.

## Requirements

- Windows 10 or 11.
- The tools for the services you want to see, signed in:
  - **Claude:** [Claude Code](https://code.claude.com) (`claude` in a terminal).
  - **Codex:** Codex CLI (`codex login`).

## Install

### Option 1: portable .exe (easiest)

1. Download `UsoYLimites.exe` from the [latest release](https://github.com/squirama/uso-y-limites/releases/latest).
2. Double-click it.
3. To start it with Windows, right-click the widget and tick **Start with Windows**.

The .exe is not code-signed yet, so Windows SmartScreen may warn you the first time
("More info" → "Run anyway"). Each release includes a SHA-256 checksum, and the .exe is
built from this repository by GitHub Actions ([release.yml](.github/workflows/release.yml)).

### Option 2: pipx (Python 3.11+)

```powershell
pipx install git+https://github.com/squirama/uso-y-limites.git
uso-y-limites
```

### Option 3: from source

```powershell
git clone https://github.com/squirama/uso-y-limites.git
cd uso-y-limites
py -3 -m pip install --user -r requirements.txt
```

Double-click **Abrir.vbs** to start it without a console, or run `py -3 -m usage_monitor`.

## Using it

- **Hover:** expands to show the details.
- **Drag:** move it. Pull hard to unstick it from an edge.
- **Double-click:** refresh now.
- **Right-click:** choose services, alerts, animations, glass, language, start with Windows,
  refresh and close. This is the only way to close it, since it has no title bar.

Command line, for a single run without changing saved settings:

```powershell
py -3 -m usage_monitor --providers claude
py -3 -m usage_monitor --providers codex
```

Set `USO_LIMITES_LANG=en` or `es` to force a language.

## How the data is read

### Claude

Claude has no official quota endpoint, but every time Claude Code gets a reply, the server
tells it the quota state. The widget uses that in two ways:

1. **Automatic check.** It runs Claude Code in the background with the smallest request
   possible and reads the `rate_limit_event` from its `stream-json` output
   (`unifiedWindows.five_hour` and `seven_day`).
2. **Claude Code status line** (optional, free). If you use Claude Code in a terminal, add
   this to `~/.claude/settings.json` and the widget gets fresh numbers after every reply
   without making its own checks:

   ```json
   "statusLine": { "type": "command", "command": "uso-y-limites-statusline" }
   ```

   From source, use `"py -3 \"<project folder>/claude_statusline.py\""` as the command.

**What the automatic check costs.** It is a real request, so it counts towards your quota.
A plain `claude -p` loads Claude Code's full system prompt, tools, MCP servers, plugins and
your `CLAUDE.md` (about 49,000 input tokens in a test). The widget's check is cut down to
about **1,500 Haiku tokens**:

```text
claude -p "ok" --model haiku --output-format stream-json --verbose --max-turns 1
       --tools "" --system-prompt "Reply only: ok" --strict-mcp-config
       --disable-slash-commands --no-session-persistence --setting-sources ""
```

It runs in an empty temporary folder so no project `CLAUDE.md` is loaded.

**How often it checks.** Every 30 seconds while the numbers move, then every 5 minutes,
then every 30 minutes once they stay still. After 5 minutes without keyboard or mouse
activity it goes straight to every 30 minutes. About 3,000 Haiku tokens per hour at rest.

### Codex

The widget calls `account/rateLimits/read` through Codex CLI's `app-server`. It is an
account status call: it starts no conversation and uses no tokens.

## Data and privacy

- Settings and the last readings are stored in `%LOCALAPPDATA%\uso-y-limites` (or in
  `.runtime/` when running from source). No credentials are stored.
- Nothing is sent anywhere except the checks to Claude Code and Codex CLI described above.
- While **Glass** is on, the widget excludes itself from screenshots and screen sharing.
  Turn Glass off if you need it to appear.

## Contributing

Contributions are welcome, from fixing a typo to supporting macOS. See
[CONTRIBUTING.md](CONTRIBUTING.md) and the issues labelled
[good first issue](https://github.com/squirama/uso-y-limites/labels/good%20first%20issue).

## License

[MIT](LICENSE)
