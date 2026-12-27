# rozi-agent-launcher

Right-click a pane in [rozi](https://rozi.tui-lipan.dev) and open a coding agent beside it. The
**Open agent pane** submenu lists the agents installed on the host of the session on screen, so a
remote session offers the remote machine's agents.

![The pane menu with the Open agent pane submenu listing installed agents](docs/screenshot.webp)

## Requirements

- rozi 0.2.2 or newer, on the client and on every remote host it runs on
- Python 3.10 or newer available as `python3` on each host
- Linux or macOS

## Install

From rozi's **Extensions…** palette entry, open the **Discover** tab and install `agent-launcher`.
Or use the CLI:

```bash
rozi extensions install https://github.com/tui-lipan/rozi-agent-launcher.git
rozi run-action reload-extensions
```

Later releases can be applied with `rozi extensions update agent-launcher`.

## Use

Right-click a pane, or press `Ctrl+A`, then `c`, for the focused pane's menu, and choose an agent
under **Open agent pane**. It opens beside that pane, in its directory. The submenu is also in an
empty workspace's menu.

It knows Claude Code, Codex, OpenCode, Gemini CLI, GitHub Copilot, Cursor Agent, Antigravity, Amp,
Aider, Cline, Devin, Droid, Goose, Grok, Hermes, Kilo Code, Kimi Code, Kiro, Maki, Mastra Code, OMP,
Pi, and Qoder. Newly installed agents appear within half a minute.

## Settings

Set these under `[extensions.agent-launcher]` in `config.toml`:

| Setting | Default | Meaning |
| --- | --- | --- |
| `agents` | `[]` | Which agents to list, in this order, such as `["claude", "codex"]`. Empty lists every installed one. |
| `args` | `[]` | Arguments for an agent, such as `["claude=--model opus"]`. |
| `custom` | `[]` | Extra entries, always listed, as `"Label=command line"`. |
| `place` | `"tiled"` | `"tiled"` opens the pane beside the clicked one, `"floating"` floats it. |

The names for `agents` and `args` are `claude`, `codex`, `opencode`, `gemini`, `copilot`, `cursor`,
`antigravity`, `amp`, `aider`, `cline`, `devin`, `droid`, `goose`, `grok`, `hermes`, `kilo`, `kimi`,
`kiro`, `maki`, `mastracode`, `omp`, `pi`, and `qoder`.

To hide the submenu without disabling the extension:

```toml
[mouse]
hidden_menus = ["agent-launcher.agents"]
```

## Use it from another program

A program on the host, or one that reaches it over SSH, can list the agents and open one. Neither
command needs an attached rozi window. Both follow the settings above, which takes Python 3.11; with 3.10
they use the defaults and say so on stderr.

```bash
cd ~/.local/share/rozi/extensions/agent-launcher   # `path` in `rozi extensions list --json`
python3 bin/launcher.py agents
# {"agents": [{"id": "claude", "label": "Claude Code"}]}
python3 bin/launcher.py launch --session work --agent claude --target 3 --cwd ~/src/api
# the reply of `rozi split`, with the new pane's id
```

`--target` is the pane to open it beside. The agent starts in `--cwd`, or in your home directory, and
does not take the focus. On failure the reason goes to stderr and the exit status is not 0.

## Limits

- An agent is found on the host's `PATH` and in common install directories such as `~/.local/bin`.
  Add one installed elsewhere, such as through nvm, with `custom`.
- A program is recognized by its name only, so another tool with the same name is listed too. Use
  `agents` to leave it out.
- The submenu is not offered over the scratchpad.

## Development

```bash
python3 -m unittest discover tests -p 'test_*.py'
rozi extensions check .
rozi extensions install --link .
```

The gallery screenshot is captured from `docs/screenshot-scene.sh` with rozi's
`rozi-extension` screenshot script and `--config docs/screenshot-config.toml`.

## License

[MPL-2.0](LICENSE)
