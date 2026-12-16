#!/bin/bash
# https://github.com/JaKooLit

set -o pipefail

clear

# Set some colors for output messages
OK="$(tput setaf 2)[OK]$(tput sgr0)"
ERROR="$(tput setaf 1)[ERROR]$(tput sgr0)"
NOTE="$(tput setaf 3)[NOTE]$(tput sgr0)"
INFO="$(tput setaf 4)[INFO]$(tput sgr0)"
WARN="$(tput setaf 1)[WARN]$(tput sgr0)"
CAT="$(tput setaf 6)[ACTION]$(tput sgr0)"
MAGENTA="$(tput setaf 5)"
ORANGE="$(tput setaf 214)"
WARNING="$(tput setaf 1)"
YELLOW="$(tput setaf 3)"
GREEN="$(tput setaf 2)"
BLUE="$(tput setaf 4)"
SKY_BLUE="$(tput setaf 6)"
RESET="$(tput sgr0)"

mkdir -p Install-Logs || exit 1

# Set the name of the log file to include the current date and time
LOG="Install-Logs/01-Hyprland-Install-Scripts-$(date +%d-%H%M%S).log"

if [[ -e .git ]] && installer_revision=$(git rev-parse --verify HEAD 2>/dev/null); then
    printf 'Arch-Hyprland revision %s\n' "$installer_revision" >>"$LOG"
fi

# Check if running as root. If root, script will exit
if [[ $EUID -eq 0 ]]; then
    echo "${ERROR}  This script should ${WARNING}NOT${RESET} be executed as root!! Exiting......." | tee -a "$LOG"
    printf "\n%.0s" {1..2} 
    exit 1
fi

if ! command -v pacman >/dev/null 2>&1; then
    printf '%s This installer requires an Arch-based system with pacman.\n' "$ERROR" | tee -a "$LOG" >&2
    exit 1
fi

if pacman -Q pulseaudio >/dev/null 2>&1; then
    printf '%s Switch from PulseAudio to PipeWire before installing this profile. See README.md.\n' "$ERROR" | tee -a "$LOG" >&2
    exit 1
fi

# Path to the install-scripts directory
script_directory=install-scripts

# A failed required step stops the installation before the reboot prompt.
execute_script() {
    local importance="$1" script="$2" status
    shift 2
    local script_path="$script_directory/$script"
    if [[ -f "$script_path" ]]; then
        printf '%s Running %s\n' "$INFO" "$script" >>"$LOG"
        bash -o pipefail "$script_path" "$@"
        status=$?
    else
        printf '%s Missing installation script %s\n' "$ERROR" "$script_path" | tee -a "$LOG" >&2
        status=1
    fi

    if (( status == 0 )); then
        return 0
    fi
    if [[ "$importance" == optional ]]; then
        printf '%s Optional step %s failed (exit %s). See %s and step logs in Install-Logs/.\n' \
            "$WARN" "$script" "$status" "$LOG" | tee -a "$LOG" >&2
        return "$status"
    fi
    printf '%s Required step %s failed (exit %s). See %s and step logs in Install-Logs/.\n' \
        "$ERROR" "$script" "$status" "$LOG" | tee -a "$LOG" >&2
    exit "$status"
}


update_message="Update the system and install the prerequisites before choosing a Hyprland profile?"
if command -v whiptail >/dev/null 2>&1; then
    if ! whiptail --title "Prepare Arch Linux" --yesno "$update_message" 9 75; then
        exit 1
    fi
else
    read -r -p "$update_message [y/N] " confirm_update || exit 1
    case "$confirm_update" in
        [Yy]|[Yy][Ee][Ss]) ;;
        *) exit 1 ;;
    esac
fi

execute_script required "pacman.sh"
if ! command -v whiptail >/dev/null 2>&1; then
    printf '%s whiptail was not available after the update. See %s\n' "$ERROR" "$LOG" | tee -a "$LOG" >&2
    exit 1
fi
source "$script_directory/package-lists.sh" || exit 1

## Default values for the options (will be overwritten by preset file if available)
gtk_themes="OFF"
bluetooth="OFF"
thunar="OFF"
quickshell="OFF"
sddm="OFF"
sddm_theme="OFF"
xdph="OFF"
zsh="OFF"
pokemon="OFF"
rog="OFF"
dots="OFF"
input_group="OFF"

# Function to load preset file
load_preset() {
    if [ -f "$1" ]; then
        echo "✅ Loading preset: $1"
        source "$1"
    else
        echo "⚠️ Preset file not found: $1. Using default values."
    fi
}

# Check if --preset argument is passed
if [[ "$1" == "--preset" && -n "$2" ]]; then
    load_preset "$2"
fi

# List of services to check for active login managers
services=("gdm.service" "gdm3.service" "lightdm.service" "lxdm.service")

# Function to check if any login services are active
check_services_running() {
    active_services=()  # Array to store active services
    for svc in "${services[@]}"; do
        if systemctl is-active --quiet "$svc"; then
            active_services+=("$svc")  
        fi
    done

    if [ ${#active_services[@]} -gt 0 ]; then
        return 0  
    else
        return 1  
    fi
}

if check_services_running; then
    active_list=$(printf "%s\n" "${active_services[@]}")

    # Display the active login manager(s) in the whiptail message box
    whiptail --title "Active non-SDDM login manager(s) detected" \
        --msgbox "The following login manager(s) are active:\n\n$active_list\n\nIf you want to install SDDM and SDDM theme, stop and disable the active services above, reboot before running this script\n\nYour option to install SDDM and SDDM theme has now been removed\n\n- Ja " 23 80
fi

if LC_ALL=C lspci -nn | grep -Ei '\[03(00|02|80)\]:.*\[10de:' >/dev/null; then
    printf '%s NVIDIA detected. Continuing with the existing graphics setup. See docs/nvidia-mx330.md.\n' \
        "$NOTE" | tee -a "$LOG"
fi

options_command=(
    whiptail --title "Select Options" --checklist "Choose options to install or configure\nNOTE: 'SPACEBAR' to select & 'TAB' key to change selection" 28 85 20
)

# Add 'input_group' option if user is not in input group
input_group_detected=false
if ! groups "$(whoami)" | grep -q '\binput\b'; then
    input_group_detected=true
    whiptail --title "Input Group" --msgbox "You are not currently in the input group.\n\nAdding you to the input group might be necessary for the Waybar keyboard-state functionality." 12 60
fi

# Add 'input_group' option if necessary
if [ "$input_group_detected" == "true" ]; then
    options_command+=(
        "input_group" "Add your USER to input group for some waybar functionality?" "OFF"
    )
fi

# Conditionally add SDDM and SDDM theme options if no active login manager is found
if ! check_services_running; then
    options_command+=(
        "sddm" "Install & configure SDDM login manager?" "OFF"
        "sddm_theme" "Download & Install Additional SDDM theme?" "OFF"
    )
fi

# Add the remaining static options
options_command+=(
    "gtk_themes" "Install GTK themes? (required for Dark/Light function)" "OFF"
    "bluetooth" "Do you want script to configure Bluetooth?" "OFF"
    "thunar" "Do you want Thunar file manager to be installed?" "OFF"
    "quickshell" "Install quickshell for Desktop-Like Overview?" "OFF"
    "xdph" "Install desktop portals with the minimal Hyprland profile?" "OFF"
    "zsh" "Install zsh shell with Oh-My-Zsh?" "OFF"
    "pokemon" "Add Pokemon color scripts to your terminal?" "OFF"
    "rog" "Are you installing on Asus ROG laptops?" "OFF"
    "dots" "Install the JohnnyEn Lua desktop profile and desktop portals?" "OFF"
)

# Capture the selected options before the while loop starts
while true; do
    selected_options=$("${options_command[@]}" 3>&1 1>&2 2>&3)

    # Check if the user pressed Cancel (exit status 1)
    if [ $? -ne 0 ]; then
        echo -e "\n"
        echo "❌ ${INFO} You 🫵 cancelled the selection. ${YELLOW}Goodbye!${RESET}" | tee -a "$LOG"
        exit 0  # Exit the script if Cancel is pressed
    fi

    # Strip the quotes and trim spaces if necessary (sanitize the input)
    selected_options=$(echo "$selected_options" | tr -d '"' | tr -s ' ')

    # Convert selected options into an array (preserving spaces in values)
    IFS=' ' read -r -a options <<< "$selected_options"

    # Check if the "dots" option was selected
    dots_selected="OFF"
    portals_selected="OFF"
    for option in "${options[@]}"; do
        case "$option" in
            dots) dots_selected="ON"; portals_selected="ON" ;;
            xdph) portals_selected="ON" ;;
        esac
    done

    if [[ "$dots_selected" = OFF ]] &&
        ! whiptail --title "Minimal Hyprland profile" \
            --yesno "Install Hyprland with its default configuration?" \
            --yes-button "Continue" --no-button "Return" 9 65; then
        continue
    fi

    selection=$(printf '  %s\n' "${options[@]}")
    if whiptail --title "Confirm Your Choices" --yesno "Install the selected profile and options?\n\n$selection" 23 75; then
        break
    fi
done

if [[ "$dots_selected" = ON ]]; then
    execute_script required "pacman.sh" --enable-multilib
fi

# Offer an AUR helper only when the chosen profile needs a build from the AUR.
if ! command -v yay >/dev/null 2>&1 && ! command -v paru >/dev/null 2>&1; then
    candidates=()
    if [[ "$dots_selected" = ON ]]; then
        candidates+=("${dotfiles_packages[@]}" "${desktop_aur_packages[@]}")
    fi
    for option in "${options[@]}"; do
        case "$option" in
            pokemon) candidates+=(pokemon-colorscripts-git) ;;
            rog) candidates+=("${rog_packages[@]}") ;;
        esac
    done

    aur_packages=()
    for package in "${candidates[@]}"; do
        if ! pacman -T "$package" >/dev/null 2>&1 && ! pacman -Si "$package" >/dev/null 2>&1; then
            aur_packages+=("$package")
        fi
    done
    if (( ${#aur_packages[@]} )); then
        aur_helper=$(whiptail --title "Select an AUR helper" --menu \
            "Packages outside the configured repositories need an AUR helper.\n\n${aur_packages[*]}" 15 75 2 \
            yay "Build or install yay" paru "Build or install paru" 3>&1 1>&2 2>&3) || exit 1
        case "$aur_helper" in
            yay|paru) execute_script required "$aur_helper.sh" ;;
            *) printf '%s Invalid AUR helper selection.\n' "$ERROR" >&2; exit 1 ;;
        esac
    fi
fi

execute_script required "hyprland.sh"
execute_script required "pipewire.sh"
check_profiles=()
if [[ "$portals_selected" = ON ]]; then
    execute_script required "xdph.sh"
    check_profiles+=(portals)
fi
if [[ "$dots_selected" = ON ]]; then
    execute_script required "01-hypr-pkgs.sh"
    execute_script required "fonts.sh"
    check_profiles+=(dots)
fi

for option in "${options[@]}"; do
    case "$option" in
        sddm)
            if check_services_running; then
                printf '%s Skipping SDDM while another login manager is active (%s).\n' \
                    "$WARN" "${active_services[*]}" | tee -a "$LOG" >&2
            else
                execute_script optional "sddm.sh"
            fi
            ;;
        gtk_themes) execute_script optional "gtk_themes.sh" ;;
        input_group) execute_script optional "InputGroup.sh" ;;
        quickshell) execute_script optional "quickshell.sh" ;;
        bluetooth) execute_script optional "bluetooth.sh" ;;
        thunar)
            if execute_script optional "thunar.sh"; then
                execute_script optional "thunar_default.sh"
            fi
            ;;
        sddm_theme) execute_script optional "sddm_theme.sh" ;;
        zsh) execute_script optional "zsh.sh" ;;
        pokemon) execute_script optional "zsh_pokemon.sh" ;;
        rog) execute_script optional "rog.sh" ;;
        dots|xdph) ;;
        *) printf '%s Unknown option %s.\n' "$WARN" "$option" | tee -a "$LOG" >&2 ;;
    esac
done

execute_script required "02-Final-Check.sh" "${check_profiles[@]}"

if [[ "$dots_selected" = ON ]]; then
    printf '%s Installing the JohnnyEn Lua desktop profile.\n' "$INFO" | tee -a "$LOG"
    execute_script required "dotfiles-main.sh"
fi

if command -v fastfetch >/dev/null 2>&1 && [[ ! -f "$HOME/.config/fastfetch/arch.png" ]]; then
    if ! { mkdir -p "$HOME/.config" && cp -r assets/fastfetch "$HOME/.config/"; } 2>&1 | tee -a "$LOG"; then
        printf '%s Could not copy the optional Fastfetch configuration. See %s\n' "$WARN" "$LOG" | tee -a "$LOG" >&2
    fi
fi

printf '\n%s Hyprland installation completed. Review any package warnings above.\n' "$OK" | tee -a "$LOG"
printf '%s You can start Hyprland from your login manager or by running Hyprland from a TTY.\n' "$NOTE"

while true; do
    printf "%s Would you like to reboot now? (y/n): " "$CAT"
    read -r reboot_answer || break
    case "$reboot_answer" in
        [Yy]|[Yy][Ee][Ss]) systemctl reboot; exit $? ;;
        [Nn]|[Nn][Oo]) break ;;
        *) printf '%s Enter y or n.\n' "$WARN" ;;
    esac
done
