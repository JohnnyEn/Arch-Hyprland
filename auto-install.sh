#!/bin/bash

set -e

repo_url="https://github.com/JohnnyEn/Arch-Hyprland.git"
install_dir="$HOME/JohnnyEn-Arch-Hyprland"

if (( EUID == 0 )) || ! command -v pacman >/dev/null 2>&1; then
    printf 'Run this bootstrap as a regular user on an Arch-based system.\n' >&2
    exit 1
fi

if ! command -v git >/dev/null 2>&1; then
    sudo pacman -Syu --needed git
fi

if [[ -e "$install_dir" || -L "$install_dir" ]]; then
    cd -- "$install_dir"
    if [[ "$(git rev-parse --show-toplevel)" != "$(pwd -P)" ]]; then
        printf 'Expected a JohnnyEn/Arch-Hyprland checkout at %s.\n' "$install_dir" >&2
        exit 1
    fi
    origin=$(git config --get remote.origin.url)
    case "${origin%.git}" in
        https://github.com/JohnnyEn/Arch-Hyprland|git@github.com:JohnnyEn/Arch-Hyprland|ssh://git@github.com/JohnnyEn/Arch-Hyprland) ;;
        *) printf 'Use a JohnnyEn/Arch-Hyprland checkout at %s.\n' "$install_dir" >&2; exit 1 ;;
    esac
    if [[ "$(git branch --show-current)" != main ]]; then
        printf 'Run ./install.sh directly to use the current checkout at %s.\n' "$install_dir" >&2
        exit 1
    fi
    git pull --no-rebase --ff-only "$repo_url" main
else
    git clone --depth=1 --branch main "$repo_url" "$install_dir"
    cd -- "$install_dir"
fi

exec bash ./install.sh "$@"
