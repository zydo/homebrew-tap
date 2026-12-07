# HEAD on Intel macOS uses an existing upstream Rust toolchain: Homebrew no
# longer ships Intel compiler bottles. Stable installs never need this compiler.
class CcSwitchTuiRustRequirement < Requirement
  fatal true

  satisfy(build_env: false) do
    cargo = which("cargo")
    rustc = which("rustc")
    @rustup_home = ENV["RUSTUP_HOME"] || "#{Dir.home}/.rustup"
    @rustup_toolchain = ENV["RUSTUP_TOOLCHAIN"]
    if cargo && rustc && Version.new(Utils.safe_popen_read(rustc, "--version").split[1]) >= Version.new("1.91.1")
      cargo
    end
  end

  env do
    ENV["RUSTUP_HOME"] = @rustup_home
    ENV["RUSTUP_TOOLCHAIN"] = @rustup_toolchain if @rustup_toolchain
  end

  def message
    "Intel macOS HEAD builds require Rust 1.91.1+ on PATH (rustup toolchain install 1.91.1). Stable binaries need no Rust."
  end

  def tap
    Tap.fetch("zydo/tap")
  end
end
class CcSwitchTui < Formula
  desc "Independent TUI manager for coding assistant configurations"
  homepage "https://github.com/zydo/cc-switch-tui"
  version "0.1.3"
  license "MIT"

  on_macos do
    url "https://github.com/zydo/cc-switch-tui/releases/download/v0.1.3/cc-switch-tui-darwin-universal.tar.gz"
    sha256 "ac1ece9d5ed660a74110f1bcd75e0d4a8c9a4b07f2409a9394277f767e1c268c"
  end
  on_linux do
    on_intel do
      url "https://github.com/zydo/cc-switch-tui/releases/download/v0.1.3/cc-switch-tui-linux-x64-musl.tar.gz"
      sha256 "a42d63264206ff5fe334e5538706bb3053e20be19a9ecc2390cc33c61f59f3e8"
    end
    on_arm do
      url "https://github.com/zydo/cc-switch-tui/releases/download/v0.1.3/cc-switch-tui-linux-arm64-musl.tar.gz"
      sha256 "c22a639a81ee7a6bad5a3dd174884656e7f17218a60d462fae7e56af5bf68c16"
    end
  end

  head do
    url "https://github.com/zydo/cc-switch-tui.git", branch: "main"
    if OS.mac? && Hardware::CPU.intel?
      depends_on CcSwitchTuiRustRequirement => :build
    else
      depends_on "rust" => :build
    end
  end

  def install
    if build.head?
      system "cargo", "install", "--locked", "--path", "src-tauri", "--root", prefix
    else
      bin.install "cc-switch-tui"
    end
    doc.install "LICENSE"
    generate_completions_from_executable(bin/"cc-switch-tui", "completions",
                                         shells: [:bash, :zsh, :fish])
  end

  test do
    ENV["HOME"] = testpath
    ENV["CC_SWITCH_TUI_CONFIG_DIR"] = testpath/".cc-switch-tui"
    ENV["CLAUDE_CONFIG_DIR"] = testpath/".claude"
    ENV["CODEX_HOME"] = testpath/".codex"
    assert_match "Usage:", shell_output("#{bin}/cc-switch-tui --help")
    assert_match "cc-switch-tui 0.1.3", shell_output("#{bin}/cc-switch-tui --version") unless build.head?
    assert_match "cc-switch-tui", shell_output("#{bin}/cc-switch-tui completions bash")
    refute_path_exists testpath/".cc-switch"
  end
end
