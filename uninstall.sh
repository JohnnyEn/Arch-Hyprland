#!/bin/bash

set -e

if (( EUID == 0 )) || [[ "${HOME:-}" != /* || "$HOME" = / ]]; then
    printf 'Run this script from your regular user account.\n' >&2
    exit 1
fi
if ! command -v whiptail >/dev/null 2>&1; then
    printf 'Install whiptail (libnewt) to use the uninstall menu.\n' >&2
    exit 1
fi

if ! whiptail --title "JohnnyEn Hyprland uninstall" --yesno \
    "Choose packages to remove and active configurations to archive. Existing backups will be kept." 9 75; then
    exit 0
fi

packages=(
    "btop" "resource monitor" "off"
    "brightnessctl" "brightnessctl" "off"
    "cava" "Cross-platform Audio Visualizer" "off"
    "cliphist" "clipboard manager" "off"
    "fastfetch" "fastfetch" "off"
    "ffmpegthumbnailer" "FFmpeg Thumbnailer" "off"
    "grim" "screenshot tool" "off"
    "imagemagick" "Image manipulation tool" "off"
    "kitty" "kitty-terminal" "off"
    "kvantum" "QT apps theming" "off"
    "mousepad" "simple text editor" "off"
    "mpv" "multi-media player" "off"
    "mpv-mpris" "mpv-plugin" "off"
    "network-manager-applet" "network-manager-applet" "off"
    "nvtop" "gpu resource monitor" "off"
    "nwg-displays" "display monitor configuration app" "off"
    "nwg-look" "gtk settings app" "off"
    "pamixer" "pamixer" "off"
    "pokemon-colorscripts-git" "terminal colorscripts" "off"
    "pavucontrol" "pavucontrol" "off"
    "playerctl" "playerctl" "off"
    "pyprland" "pyprland" "off"
    "qalculate-gtk" "calculator - QT" "off"
    "qt5ct" "qt5ct" "off"
    "qt6ct" "qt6ct" "off"
    "quickshell" "quickshell" "off"
    "rofi" "application launcher" "off"
    "rofi-wayland" "older standalone rofi-wayland package" "off"
    "rofi-calc" "calculator plugin for rofi" "off"
    "hyprsunset" "night light" "off"
    "wiremix" "terminal audio mixer" "off"
    "fzf" "fuzzy finder" "off"
    "slurp" "screenshot tool" "off"
    "swappy" "screenshot tool" "off"
    "swaync" "notification agent" "off"
    "awww" "wallpaper engine" "off"
    "thunar" "File Manager" "off"
    "thunar-archive-plugin" "Archive Plugin" "off"
    "thunar-volman" "Volume Management" "off"
    "tumbler" "Thumbnail Service" "off"
    "wallust" "color pallete generator" "off"
    "waybar" "wayland bar" "off"
    "wl-clipboard" "clipboard manager" "off"
    "wlogout" "logout menu" "off"
    "xdg-desktop-portal-hyprland" "hyprland file picker" "off"
    "yad" "dialog box" "off"
    "yt-dlp" "video downloader" "off"
    "xarchiver" "Archive Manager" "off"
    "hypridle" "hyprland idling agent" "off"
    "hyprlock" "lockscreen" "off"
    "hyprpolkitagent" "hyprland polkit agent" "off"
    "hyprland" "hyprland main package" "off"
)

# Define the list of directories to choose from (with options_command tags)
directories=(
    "btop" "btop configuration" "off"
    "cava" "cava configuration" "off"
    "fastfetch" "fastfetch configuration" "off"
    "hypr" "main hyprland configuration" "off"
    "kitty" "kitty terminal configuration" "off"
    "Kvantum" "Kvantum-manager configuration" "off"
    "quickshell" "quickshell desktop overview configuration" "off"
    "qt5ct" "qt5ct configuration" "off"
    "qt6ct" "qt6ct configuration" "off"
    "rofi" "rofi configuration" "off"
    "swappy" "swappy (screenshot tool) configuration" "off"
    "swaync" "swaync (notification agent) configuration" "off"
    "Thunar" "Thunar file manager configuration" "off"
    "wallust" "wallust (color pallete) configuration" "off"
    "waybar" "waybar configuration" "off"
    "wlogout" "wlogout (logout menu) configuration" "off"
)


if ! package_choices=$(whiptail --title "Select Packages to Uninstall" --checklist \
    "Select any packages to remove." 28 85 18 "${packages[@]}" 3>&1 1>&2 2>&3); then
    exit 0
fi
if ! dir_choices=$(whiptail --title "Select Configurations to Archive" --checklist \
    "Select any active configurations to move out of ~/.config." 28 85 18 "${directories[@]}" 3>&1 1>&2 2>&3); then
    exit 0
fi

declare -A package_tags=() dir_tags=()
for ((index = 0; index < ${#packages[@]}; index += 3)); do
    package_tags["${packages[index]}"]=1
done
for ((index = 0; index < ${#directories[@]}; index += 3)); do
    dir_tags["${directories[index]}"]=1
done
read -r -a selected_packages <<< "${package_choices//\"/}"
read -r -a selected_dirs <<< "${dir_choices//\"/}"

config_dir="$HOME/.config"
installed_packages=()
for package in "${selected_packages[@]}"; do
    if [[ -z "${package_tags[$package]:-}" ]]; then
        printf 'Unknown package selection %s.\n' "$package" >&2
        exit 1
    fi
    if pacman -Q "$package" >/dev/null 2>&1; then
        installed_packages+=("$package")
    fi
done

active_dirs=()
for dir in "${selected_dirs[@]}"; do
    if [[ -z "${dir_tags[$dir]:-}" ]]; then
        printf 'Unknown configuration selection %s.\n' "$dir" >&2
        exit 1
    fi
    if [[ -e "$config_dir/$dir" || -L "$config_dir/$dir" ]]; then
        active_dirs+=("$dir")
    fi
done

if (( ${#installed_packages[@]} == 0 && ${#active_dirs[@]} == 0 )); then
    printf 'No selected packages or configurations were found.\n'
    exit 0
fi

if ! whiptail --title "Confirm uninstall" --yesno \
    "Remove packages: ${installed_packages[*]:-(none)}\n\nArchive configurations: ${active_dirs[*]:-(none)}" 16 80; then
    exit 0
fi

if (( ${#active_dirs[@]} )); then
    exec {copy_lock_fd}>>"$config_dir/.hyprland-dots-copy.lock"
    if ! flock -n "$copy_lock_fd"; then
        printf 'Another Hyprland configuration operation is in progress.\n' >&2
        exit 1
    fi
fi
if (( ${#installed_packages[@]} )); then
    sudo pacman -R -- "${installed_packages[@]}"
fi
if (( ${#active_dirs[@]} )); then
    backup_dir=$(mktemp -d "$config_dir/hyprland-uninstall-$(date +%Y%m%d_%H%M%S)-XXXXXXXX")
    for dir in "${active_dirs[@]}"; do
        mv -T -- "$config_dir/$dir" "$backup_dir/$dir"
        printf 'Archived %s in %s.\n' "$dir" "$backup_dir"
    done
fi
printf 'Finished processing the selected packages and configurations.\n'
