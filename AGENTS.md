# rozi-agent-launcher agent guide

## Mission

A right-click submenu in rozi that opens a coding agent beside the clicked pane. The repository is a
rozi extension: a manifest and one Python program. rozi starts two of its roles: `watch` runs on every
host and publishes that host's installed agents, and `open` runs on the active session's host when one
is chosen. `agents` and `launch` answer other programs, such as rozi's phone app over SSH.

## Commands

- Unit tests: `python3 -m unittest discover tests -p 'test_*.py'`
- Manifest validation: `rozi extensions check .`
- Whitespace check: `git diff --check`

## Workflow rules

- Use only public interfaces: rozi's documented CLI (`menu publish`, `split`, `pane set`, `notify`) and
  extension environment.
- `ROZI_MENU_ENTRY` is untrusted: it names an agent or a `custom` setting and is looked up again on
  the host. It never becomes part of a command line.
- Other programs depend on the arguments, JSON and exit status of `agents` and `launch`. Only add to them.
- Keep the program standard-library Python 3.10 with no third-party dependencies.
- Keep the agent list in `README.md`, the settings, and `min_rozi` in sync with the code.
- Bump `version` in `extension.toml` with every change users install: patch for a fix, minor for a
  feature or setting.
- Recapture `docs/screenshot.webp` from `docs/screenshot-scene.sh` after a visible change. The
  capturing rozi must satisfy `min_rozi`.
- Update this guide when durable repository conventions change.

## Commits

- Use Conventional Commits and include a DCO `Signed-off-by` trailer.
- Do not commit local configuration, credentials, runtime data, or `__pycache__`.
