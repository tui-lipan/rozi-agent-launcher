# Scene for the extension gallery screenshot; see the rozi-extension skill's screenshots guide.
# Capture with `--config docs/screenshot-config.toml`, which lists only the stand-in agents below.
# A staged repository in one pane, a stand-in agent already at work in another, and the pane menu
# open on the first with the Open agent pane submenu showing.
repo=$HOME/src/atlas
mkdir -p "$repo"/{src,tests}
git init -q -b main "$repo"
commit() { # commit MESSAGE FILE
    echo "// $1" >> "$repo/$2"
    git -C "$repo" add -A
    git -C "$repo" -c user.name=demo -c user.email=demo@example.invalid commit -q -m "$1"
}
commit "feat: add the session store" src/store.rs
commit "feat: expire idle sessions" src/session.rs
commit "test: cover token refresh" tests/auth.rs
commit "fix: reject tokens signed with a retired key" src/auth.rs
commit "refactor: move routing into its own module" src/routes.rs
echo "// rate limit" >> "$repo/src/routes.rs"

# Each stand-in keeps its own name, which is what the launcher looks for.
for agent in codex opencode gemini aider goose; do
    bin "$agent" 'while read -r _; do :; done'
done
bin claude '
printf "\033[?25l\n  \033[35m✻\033[0m \033[1mClaude Code\033[0m\n"
printf "    \033[2m~/src/atlas\033[0m\n\n"
printf "  \033[2m>\033[0m Add a rate limit to the login route\n\n"
printf "  \033[32m●\033[0m Reading src/routes.rs and src/auth.rs\n\n"
printf "  \033[32m●\033[0m The login route has no limit of its own. I will add one\n"
printf "    per address, and a test that the sixth attempt is refused.\n\n"
printf "  \033[32m●\033[0m Edited \033[1msrc/routes.rs\033[0m\n"
printf "      \033[32m+ .layer(RateLimit::per_address(5, MINUTE))\033[0m\n\n"
printf "  \033[32m●\033[0m Running cargo test login\n"
printf "    \033[2m12 passed\033[0m\n"
while read -r _; do :; done'

keys "cd ~/src/atlas" Enter
rozi split --cwd "$repo" --argv claude >/dev/null
rozi focus 1 >/dev/null
settle 500
keys "clear; git log --oneline; git status --short" Enter
# The service looked before the stand-ins existed; wait past its next look, 30 seconds later.
settle 33000
# A right click below the log, then the pointer on Open agent pane, wherever the menu drew it.
mouse() { # mouse BUTTON COLUMN ROW FINAL, as a terminal reports it
    "$ROZI_BIN" --session "$terminal" send-text --target "$terminal_pane" \
        "$(printf '\033[<%s;%s;%s%s' "$1" "$2" "$3" "$4")" >/dev/null
}
mouse 2 18 14 M
mouse 2 18 14 m
settle 800
row=$("$ROZI_BIN" --session "$terminal" capture-pane --target "$terminal_pane" --format text |
    grep -n "Open agent pane" | cut -d: -f1)
mouse 35 26 "$row" M
settle 900
