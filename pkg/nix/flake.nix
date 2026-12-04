{
  description = "High-performance, memory-safe static site generator written in Rust";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs = { self, nixpkgs, flake-utils }:
    flake-utils.lib.eachDefaultSystem (system:
      let
        pkgs = nixpkgs.legacyPackages.${system};
      in
      {
        packages.default = pkgs.rustPlatform.buildRustPackage {
          pname = "nucleusflow";
          version = "0.0.14";

          src = ./../..;

          cargoLock = {
            lockFile = ./../../Cargo.lock;
          };

          postInstall = ''
            install -Dm644 <($out/bin/nucleusflow --manpage) $out/share/man/man1/nucleusflow.1
            install -Dm644 <($out/bin/nucleusflow --completions bash) $out/share/bash-completion/completions/nucleusflow
            install -Dm644 <($out/bin/nucleusflow --completions zsh) $out/share/zsh/site-functions/_nucleusflow
            install -Dm644 <($out/bin/nucleusflow --completions fish) $out/share/fish/vendor_completions.d/nucleusflow.fish
          '';

          meta = with pkgs.lib; {
            description = "High-performance, memory-safe static site generator written in Rust";
            homepage = "https://nucleusflow.com";
            license = with licenses; [ asl20 mit ];
            maintainers = [ ];
          };
        };
      });
}
