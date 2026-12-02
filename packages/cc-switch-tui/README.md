# cc-switch-tui

- Project and binary releases: <https://github.com/zydo/cc-switch-tui>
- Formula: [`../../Formula/cc-switch-tui.rb`](../../Formula/cc-switch-tui.rb)
- Command: `cc-switch-tui`
- Manager data: `~/.cc-switch-tui`

This is independent of upstream `cc-switch-cli`/`cc-switch`. Both managers may
still change the same assistant's live files; do not concurrently take over the
same assistant. No data is automatically migrated from `~/.cc-switch`.

## Updating the stable formula

After the product publishes a stable version, dispatch **Update cc-switch-tui
formula** with that version (for example `0.1.0`), or leave it empty for latest.
The workflow validates release/checksum data, generates immutable binary URLs and
SHA-256 values, and tests Linux x64/ARM64 and both macOS architectures.

It then proposes a formula-only PR and dispatches its required CI explicitly.
Human approval is required: this is not a Dependabot update and does not bypass
protected main. A concurrent main change during candidate tests causes a safe
failure instead of overwriting newer work. No cross-repository write token is used.

The first release is not published yet; HEAD is intentionally the only initial
channel. Do not invent a stable URL or checksum to make this workflow pass early.

## Intel macOS HEAD builds

Homebrew no longer provides Intel compiler bottles. On Intel macOS, install an
upstream Rust toolchain first (`rustup toolchain install 1.91.1`) and expose cargo
and rustc on PATH. The HEAD formula checks this explicit prerequisite rather than
building Rust/LLVM and their dependencies from source. CI supplies the same
upstream 1.91.1 toolchain and still performs a real brew install/test. Stable
prebuilt installs need no Rust toolchain on any architecture.
