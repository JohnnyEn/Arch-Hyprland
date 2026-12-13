#!/bin/bash
# 💫 https://github.com/JaKooLit 💫 #
# GTK Themes & ICONS and  Sourcing from a different Repo #

set -o pipefail

engine=(
    unzip
    gtk-engine-murrine
)

## WARNING: DO NOT EDIT BEYOND THIS LINE IF YOU DON'T KNOW WHAT YOU ARE DOING! ##
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Change the working directory to the parent directory of the script
PARENT_DIR="$SCRIPT_DIR/.."
cd "$PARENT_DIR" || { echo "${ERROR} Failed to change directory to $PARENT_DIR"; exit 1; }

# Source the global functions script
if ! source "$(dirname "$(readlink -f "$0")")/Global_functions.sh"; then
  echo "Failed to source Global_functions.sh"
  exit 1
fi


# Set the name of the log file to include the current date and time
LOG="Install-Logs/install-$(date +%d-%H%M%S)_themes.log"


# installing engine needed for gtk themes
for PKG1 in "${engine[@]}"; do
    install_package "$PKG1" "$LOG" || exit $?
done

theme_error() {
    printf '%s %s See %s\n' "$ERROR" "$1" "$LOG" | tee -a "$LOG" >&2
    exit 1
}

theme_dir="$(mktemp -d)" || theme_error "Could not create a directory for GTK themes."
trap 'rm -rf -- "$theme_dir"' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

echo "$NOTE Downloading GTK themes and icons..." | tee -a "$LOG"
git clone --depth=1 https://github.com/JaKooLit/GTK-themes-icons.git "$theme_dir" >>"$LOG" 2>&1 ||
    theme_error "Could not download GTK themes and icons."

shopt -s nullglob
themes=("$theme_dir/theme/"*.tar.gz)
icons=("$theme_dir/icon/"*.zip)
if (( ${#themes[@]} == 0 || ${#icons[@]} == 0 )); then
    theme_error "The GTK repository is missing theme or icon archives."
fi

mkdir -p -- "$HOME/.themes" "$HOME/.icons" 2>&1 | tee -a "$LOG" ||
    theme_error "Could not create the GTK theme and icon directories."

for archive in "${themes[@]}"; do
    tar -xzf "$archive" --overwrite -C "$HOME/.themes" 2>&1 | tee -a "$LOG" ||
        theme_error "Could not extract GTK theme ${archive##*/}."
done
for archive in "${icons[@]}"; do
    unzip -oq "$archive" -d "$HOME/.icons" 2>&1 | tee -a "$LOG" ||
        theme_error "Could not extract GTK icons ${archive##*/}."
done

echo "$OK Extracted GTK themes and icons to ~/.icons and ~/.themes." | tee -a "$LOG"
