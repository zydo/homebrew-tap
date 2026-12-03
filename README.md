# homebrew-tap

Homebrew formulae for [zydo](https://github.com/zydo)'s projects on macOS and Linux.
Add the tap with `brew tap zydo/tap`, then install the packages you need.

## Formulae

### cc-switch-tui

Manage coding-assistant providers, MCP servers, prompts, skills and proxy routes
through an interactive terminal interface or scriptable CLI. [CC-Switch TUI](https://github.com/zydo/cc-switch-tui)

```bash
brew install zydo/tap/cc-switch-tui
```

Open the interactive interface with `cc-switch-tui`, or run individual commands.

```bash
cc-switch-tui provider list
cc-switch-tui --app codex provider list
```

Prebuilt releases support macOS Intel and Apple Silicon, plus Linux x64 and ARM64.
Manager data is stored in `~/.cc-switch-tui` by default. Configuration and usage
are covered in the [project README](https://github.com/zydo/cc-switch-tui#readme).

Update the Homebrew-managed installation with Homebrew.

```bash
brew upgrade zydo/tap/cc-switch-tui
```
