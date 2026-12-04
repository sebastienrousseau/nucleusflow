# SPDX-License-Identifier: Apache-2.0 OR MIT
class Nucleusflow < Formula
  desc "High-performance, memory-safe static site generator written in Rust"
  homepage "https://nucleusflow.com"
  url "https://github.com/sebastienrousseau/nucleusflow/archive/refs/tags/v0.0.14.tar.gz"
  license any_of: ["Apache-2.0", "MIT"]
  head "https://github.com/sebastienrousseau/nucleusflow.git", branch: "main"

  depends_on "rust" => :build

  def install
    system "cargo", "install", *std_cargo_args(path: ".")
    (man1/"nucleusflow.1").write Utils.safe_popen_read(bin/"nucleusflow", "--manpage")
    (bash_completion/"nucleusflow").write Utils.safe_popen_read(bin/"nucleusflow", "--completions", "bash")
    (zsh_completion/"_nucleusflow").write Utils.safe_popen_read(bin/"nucleusflow", "--completions", "zsh")
    (fish_completion/"nucleusflow.fish").write Utils.safe_popen_read(bin/"nucleusflow", "--completions", "fish")
  end

  test do
    system "#{bin}/nucleusflow", "--version"
    system "#{bin}/nucleusflow", "new", "testsite"
    assert_predicate testpath/"testsite/config/config.toml", :exist?
  end
end
