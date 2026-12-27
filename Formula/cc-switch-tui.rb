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
  version "0.1.5"
  license all_of: ["MIT", :cannot_represent]

  on_macos do
    url "https://github.com/zydo/cc-switch-tui/releases/download/v0.1.5/cc-switch-tui-darwin-universal.tar.gz"
    sha256 "0705cc0460a0458383db6109271ab8e74f26cb5e4848528ef73b3cdc7973c86d"
  end
  on_linux do
    on_intel do
      url "https://github.com/zydo/cc-switch-tui/releases/download/v0.1.5/cc-switch-tui-linux-x64-musl.tar.gz"
      sha256 "3bdcdb90ab7573df657705e4f626d94561c7519858d353bad8fee92df0601f45"
    end
    on_arm do
      url "https://github.com/zydo/cc-switch-tui/releases/download/v0.1.5/cc-switch-tui-linux-arm64-musl.tar.gz"
      sha256 "616c445e8913838dacf204754f42f490e34837b5b823d3aa2b3a8dd794ecfcd1"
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
    assert_match "cc-switch-tui 0.1.5", shell_output("#{bin}/cc-switch-tui --version") unless build.head?
    assert_match "cc-switch-tui", shell_output("#{bin}/cc-switch-tui completions bash")
    refute_path_exists testpath/".cc-switch"
  end
end
