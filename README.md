# Homebrew tap

Shared Homebrew formulae for independently maintained command-line tools. The first
formula is [CC-Switch TUI](https://github.com/zydo/cc-switch-tui), an independent fork
of CC-Switch CLI with separate command, state and release identities.

Before its first release, install the development source:

```sh
brew install --HEAD zydo/tap/cc-switch-tui
```

After a stable formula has been generated from a published release:

```sh
brew install zydo/tap/cc-switch-tui
brew upgrade zydo/tap/cc-switch-tui
```

This does not install, replace or upgrade upstream `cc-switch-cli`. Both managers
can still change the same assistant's live files; do not concurrently take over
the same assistant. Manager data is stored in `~/.cc-switch-tui`.

## Maintaining formulae

`Formula/` is the authoritative location; binary assets and releases live in each
tool's own repository. Additional tools can add their own formulae here.

After CC-Switch TUI publishes a version, run **Update cc-switch-tui formula** through
Actions, passing a version such as `0.1.0` (or leave it empty for latest). The workflow
validates the release/checksum data, generates a stable prebuilt-binary formula,
tests it on Linux x64/ARM64 and both macOS architectures, then commits only that formula.
A concurrent main update causes a safe failure instead of overwriting newer work.
No cross-repository write token is required. It never creates a product release.
Normal tap changes also run installation tests; HEAD-only builds require Rust.
