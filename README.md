# zydo's Homebrew tap

Homebrew formulae for [zydo](https://github.com/zydo)'s projects on macOS and Linux.
One shared tap for all tools:

```sh
brew tap zydo/tap
```

## Formulae

| Formula | Project | Platforms | Available channel |
| --- | --- | --- | --- |
| [`cc-switch-tui`](Formula/cc-switch-tui.rb) | [CC-Switch TUI](https://github.com/zydo/cc-switch-tui) — manage coding-assistant providers, MCP, skills and proxy routes | macOS Intel/Apple Silicon; Linux x64/ARM64 | HEAD now; stable after its first release |

`cc-switch-tui` is currently the first and only formula. More zydo tools can be
added to this table and tap without creating a separate Homebrew repository.

## Installation

Before CC-Switch TUI's first release, build its development source:

```sh
brew install --HEAD zydo/tap/cc-switch-tui
```

Once its published release has a stable formula:

```sh
brew install zydo/tap/cc-switch-tui
brew upgrade zydo/tap/cc-switch-tui
```

Use Homebrew, not the application's self-updater, to update a brew-managed install.
For configuration, release details and upstream lineage, see each project's own
repository and the package-specific notes below.

## Layout and maintenance

```text
Formula/
  cc-switch-tui.rb                 # Homebrew's discoverable formula entry
packages/
  cc-switch-tui/
    README.md                       # Tool-specific release/update policy
    update_formula.py               # Validated release-data-to-formula generator
    test_update_formula.py          # Generator regression tests
    rust_requirement.rb             # Embedded Intel HEAD prerequisite template
.github/workflows/                  # Shared CI, protected updates and bot policy
```

Formula entries remain in Homebrew's standard `Formula/` location. Each tool's
supporting source, tests and notes stay together under `packages/<formula>/`.
The formula maintained here is authoritative; binary assets and product releases
stay in the respective project repository. New entries must add their own package
notes, generator/tests when needed, and installation coverage to the shared CI.

Dependabot checks Actions weekly. Only genuine Dependabot PRs limited to immutable
action pins (same action identities) may receive dependency-scope approval and be queued for native auto-merge.
Approval does not attest to CI success. Protected **Required formula checks**,
current base and review rules must pass before GitHub permits the merge. Ordinary PRs and
product-release formula updates are not automatically approved.
