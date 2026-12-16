#!/usr/bin/env bash
# Build shell for the Agar Mini firmware: ARM GCC, make and QMK's Python deps, from Nix.
py=$(nix build --no-link --print-out-paths --impure --expr '
  let p = (builtins.getFlake "nixpkgs").legacyPackages.${builtins.currentSystem}; in
  p.python312.withPackages (ps: with ps; [ appdirs argcomplete colorama dotty-dict hid hjson jsonschema milc pygments pyserial pyusb pillow ])') || exit 1
here=$(dirname "$(readlink -f "$0")")
exec nix shell nixpkgs#gcc-arm-embedded nixpkgs#gnumake nixpkgs#git nixpkgs#which "$py" -c bash -c 'export PATH="$0/bin:$PATH" QMK_HOME="$0/qmk"; exec "$@"' "$here" "$@"
