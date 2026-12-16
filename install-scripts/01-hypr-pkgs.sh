#!/bin/bash

set -o pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)" || exit 1
cd -- "$SCRIPT_DIR/.." || exit 1
source "$SCRIPT_DIR/Global_functions.sh"
source "$SCRIPT_DIR/package-lists.sh"

LOG="Install-Logs/install-$(date +%d-%H%M%S)_hypr-pkgs.log"
# Desktop applications are best effort. Missing dotfiles dependencies are checked below.
for package in "${desktop_repo_packages[@]}"; do
    case "$package" in
        steam|virtualbox)
            # Let pacman ask for GPU drivers or kernel module providers when needed.
            install_package_pacman "$package" "$LOG" --interactive || continue
            ;;
        *) install_package_pacman "$package" "$LOG" || continue ;;
    esac
done

# Install these variants before checking required packages they provide.
for package in "${desktop_aur_packages[@]}"; do
    case "$package" in
        alacritty-graphics|stably-orca-bin|visual-studio-code-bin)
            install_package "$package" "$LOG" --interactive || continue
            ;;
        *) install_package "$package" "$LOG" || continue ;;
    esac
done

for package in "${dotfiles_packages[@]}"; do
    install_package "$package" "$LOG" || exit $?
done

for package in "${optional_dotfiles_packages[@]}"; do
    install_package_pacman "$package" "$LOG" ||
        printf '%s Optional desktop utility %s could not be installed. See %s\n' \
            "$WARN" "$package" "$LOG" | tee -a "$LOG" >&2
done
