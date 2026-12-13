#!/bin/bash

set -o pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)" || exit 1
cd -- "$SCRIPT_DIR/.." || exit 1
source "$SCRIPT_DIR/Global_functions.sh"
source "$SCRIPT_DIR/package-lists.sh"

LOG="Install-Logs/install-$(date +%d-%H%M%S)_hypr-pkgs.log"
for package in "${dotfiles_packages[@]}"; do
    install_package "$package" "$LOG" || exit $?
done

for package in "${optional_dotfiles_packages[@]}"; do
    install_package_pacman "$package" "$LOG" ||
        printf '%s Optional desktop utility %s could not be installed. See %s\n' \
            "$WARN" "$package" "$LOG" | tee -a "$LOG" >&2
done
