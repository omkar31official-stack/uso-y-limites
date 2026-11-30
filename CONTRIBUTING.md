# Contributing

Thanks for wanting to help. Any size of contribution is welcome: a typo, a translation, a
bug report with steps to reproduce, or a new feature.

## Before you start

- For anything bigger than a small fix, open an issue first so we can agree on the approach.
- Issues labelled **good first issue** are a good place to begin.
- Issues and pull requests can be in English or Spanish.

## Setting up

```powershell
git clone https://github.com/<you>/uso-y-limites.git
cd uso-y-limites
py -3 -m pip install --user -r requirements.txt
py -3 -m usage_monitor
```

You need Windows 10 or 11 to run the widget. The data parsing, i18n and storage tests also
run on Linux and macOS.

## Tests

```powershell
py -3 -m unittest discover -s tests -t . -v
py -3 -m unittest discover -s tests -t . -p ui_smoke.py -v
```

Every pull request runs both on Windows through GitHub Actions. Please add or update tests
for what you change.

## Guidelines

- **Text shown to the user** goes through `_()` from `usage_monitor/i18n.py`, written in
  Spanish, with its English translation added to `EN`. A test fails if a translation is
  missing.
- **Never handle credentials.** The widget relies on Claude Code and Codex CLI for sessions
  and must not read, copy or refresh tokens.
- **Keep the Claude check cheap.** Any change to `claude_probe.py` must keep the request
  minimal; mention the token cost in the pull request if it changes.
- No new runtime dependencies without discussing them first.
- Keep pull requests focused on one thing.

## Adding a language

Add a dictionary like `EN` in `usage_monitor/i18n.py`, add the language code to
`SUPPORTED` and `DAYS`, and add it to the **Language** menu in `ui.py`.

## Releases

Maintainers push a tag such as `v0.2.0`, or run the **Release** workflow by hand from the
Actions tab with that version. GitHub Actions runs the tests, builds
`UsoYLimites.exe` with PyInstaller and attaches it, with its SHA-256, to the release.
