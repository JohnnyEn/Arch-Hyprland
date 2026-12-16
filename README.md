<div align="center">

# 💌 ** KooL's Arch - Hyprland Install Script ** 💌

<p align="center">
  <img src="https://raw.githubusercontent.com/JaKooLit/Hyprland-Dots/main/assets/latte.png" width="400" />
</p>

![GitHub Repo stars](https://img.shields.io/github/stars/JaKooLit/Arch-Hyprland?style=for-the-badge&color=cba6f7) ![GitHub last commit](https://img.shields.io/github/last-commit/JaKooLit/Arch-Hyprland?style=for-the-badge&color=b4befe) ![GitHub repo size](https://img.shields.io/github/repo-size/JaKooLit/Arch-Hyprland?style=for-the-badge&color=cba6f7) <a href="https://discord.gg/kool-tech-world"> <img src="https://img.shields.io/discord/1151869464405606400?style=for-the-badge&logo=discord&color=cba6f7&link=https%3A%2F%2Fdiscord.gg%kool-tech-world"> </a>

<br/>
</div>

<div align="center">
<br>
  <a href="#-announcement-"><kbd> <br> Read this First <br> </kbd></a>&ensp;&ensp;
  <a href="#-to-use-this-script"><kbd> <br> How to use this script <br> </kbd></a>&ensp;&ensp;
  <a href="#gallery-and-videos"><kbd> <br> Gallery <br> </kbd></a>&ensp;&ensp;
 </div><br>

<p align="center">
  <img src="https://raw.githubusercontent.com/JaKooLit/Hyprland-Dots/main/assets/latte.png" width="200" />
</p>

<div align="center">
👇 KOOL's Hyprland-Dots related Links 👇
<br/>
</div>
<div align="center">
<br>
  <a href="https://github.com/JohnnyEn/Hyprland-Dots"><kbd> <br> Hyprland-Dots repo <br> </kbd></a>&ensp;&ensp;
  <a href="https://www.youtube.com/playlist?list=PLDtGd5Fw5_GjXCznR0BzCJJDIQSZJRbxx"><kbd> <br> Youtube <br> </kbd></a>&ensp;&ensp;
  <a href="https://github.com/JaKooLit/Hyprland-Dots/wiki"><kbd> <br> Wiki <br> </kbd></a>&ensp;&ensp;
  <a href="https://github.com/JaKooLit/Hyprland-Dots/wiki/Keybinds"><kbd> <br> Keybinds <br> </kbd></a>&ensp;&ensp;
  <a href="https://github.com/JaKooLit/Hyprland-Dots/wiki/FAQ"><kbd> <br> FAQ <br> </kbd></a>&ensp;&ensp;
  <a href="https://discord.gg/kool-tech-world"><kbd> <br> Discord <br> </kbd></a>
</div><br>

<p align="center">
  <img src="https://raw.githubusercontent.com/JaKooLit/Hyprland-Dots/main/assets/latte.png" width="200" />
</p>

<h3 align="center">
	<img src="https://github.com/JaKooLit/Telegram-Animated-Emojis/blob/main/Activity/Sparkles.webp" alt="Sparkles" width="38" height="38" />
	KooL Hyprland-Dotfiles Showcase 
	<img src="https://github.com/JaKooLit/Telegram-Animated-Emojis/blob/main/Activity/Sparkles.webp" alt="Sparkles" width="38" height="38" />
</h3>

<div align="center">

https://github.com/user-attachments/assets/49bc12b2-abaf-45de-a21c-67aacd9bb872

</div>

### Gallery and Videos

#### 🎥 Feb 2025 Video explanation of installation with preset

- [YOUTUBE-LINK](https://youtu.be/wQ70lo7P6vA?si=_QcbrNKh_Bg0L3wC)
- [YOUTUBE-Hyprland-Playlist](https://youtube.com/playlist?list=PLDtGd5Fw5_GjXCznR0BzCJJDIQSZJRbxx&si=iaNjLulFdsZ6AV-t)

### 🪧🪧🪧 ANNOUNCEMENT 🪧🪧🪧

- The installer fetches a pinned commit from [JohnnyEn/Hyprland-Dots](https://github.com/JohnnyEn/Hyprland-Dots) when you select the JohnnyEn profile.
- Hyprland-Dots use are constantly evolving / improving. you can check CHANGELOGS here [`Hyprland-Dots-Changelogs`](https://github.com/JaKooLit/Hyprland-Dots/wiki/Changelogs)
- Since the Hyprland-Dots are evolving, some of the screenshots maybe old
- the wallpaper offered to be downloaded towards the end is from this [`REPO`](https://github.com/JaKooLit/Wallpaper-Bank)

> [!IMPORTANT]
> install a backup tool like `snapper` or `timeshift`. and Backup your system before installing hyprland using this script (HIGHLY RECOMMENDED)

> [!CAUTION]
> Download this script on a directory where you have write permissions. ie. HOME. Or any directory within your home directory. Else script will fail

#### 🆕 Prerequisites

- This install script is intended for atleast Server type / Minimal Arch Linux installed.

> [!NOTE]
> 🔘 Pipewire and Pipewire audio

- This script will install pipewire and will also disable or will uninstall pulseaudio. If you dont want it, edit install.sh, about line 191 and comment the line `execute_script "pipewire.sh"` or you can simply just delete pipewire.sh in install-scripts directory before installing.

#### ✨ Customize the packages to be installed

- inside the install-scripts directory, you can edit 00-hypr-pkgs.sh. Care though as the Hyprland Dots may not work properly!

#### 🚩 Switching to SDDM assuming you have GDM installed and running

- if you really want switch to SDDM from GDM, you need to disable the gdm first.
- `sudo systemctl disable gdm.service` then reboot
- after reboot, need to ran the install script via tty. So suggest download the install script first. Then disable gdm. reboot and once logged in, cd into Distro-Hyprland then `./install.sh` and then choose SDDM and SDDM theme in the options.
- NOTE: Distro-Hyprland is Arch-Hyprland, or Fedora-Hyprland .. depends on which install scripts you downloaded.

#### 💫 SDDM and GTK Themes offered

- If you opted to install SDDM theme, here's the [`LINK`](https://github.com/JaKooLit/simple-sddm-2) which is a modified fork of [`LINK`](https://github.com/Keyitdev/sddm-astronaut-theme)
- If you opted to install GTK Themes, Icons, here's the [`LINK`](https://github.com/JaKooLit/GTK-themes-icons). This also includes Bibata Modern Ice cursor.

#### Intel iGPU and NVIDIA MX330

The installer uses the system's existing graphics mode. For driver recovery on the
MX330, see the [580xx and EnvyControl procedure](docs/nvidia-mx330.md).

## Install on Arch Linux or EndeavourOS

Clone the JohnnyEn installer and run it as your regular user.

`@bash
git clone --branch main https://github.com/JohnnyEn/Arch-Hyprland.git ~/JohnnyEn-Arch-Hyprland
cd ~/JohnnyEn-Arch-Hyprland
./install.sh
`@

For an automatic checkout and launch, run the JohnnyEn bootstrap from Bash.
It installs Git with a full system update if Git is missing. It uses
`~/JohnnyEn-Arch-Hyprland` and fast-forwards an existing checkout from the fork's
`main` branch.

`@bash
bootstrap=$(mktemp)
curl -fsSL https://raw.githubusercontent.com/JohnnyEn/Arch-Hyprland/main/auto-install.sh -o "$bootstrap" &&
    bash "$bootstrap"
`@

Select the dotfiles option to install the pinned revision from `JohnnyEn/Hyprland-Dots`.
For local development, point the installer at the root of a Git checkout containing `copy.sh`.

```sh
HYPRLAND_DOTS_DIR=/absolute/path/to/Hyprland-Dots ./install.sh
```

The installer uses a temporary copy of the local files, including uncommitted changes.
See `Install-Logs/` for installation and dotfiles logs.

#### Package profiles

The installer runs a full `pacman -Syu` transaction with its prerequisites before
installing individual packages. The minimal profile installs Hyprland, Hypridle,
Hyprlock and PipeWire. Desktop portals can be selected with that profile.

Selecting the JohnnyEn profile adds the Hyprland and GTK portal backends and the
dependencies used by Waybar and the shortcuts, including `hyprsunset`, `wiremix`,
`fzf`, `rofi`, `rofi-calc` and `rsync`. The installer uses the configured
package repositories first. Where `wallust` or `wlogout` need the AUR, it uses an
existing yay or paru, or offers to set one up. Pacman checks compatible providers
and reports real conflicts. The final check records the installed Hyprland version
in `Install-Logs/00_CHECK-*_installed.log`.

The JohnnyEn profile also installs the desktop applications listed in
[package-lists.sh](install-scripts/package-lists.sh). On stock Arch, the AUR
supplies `alacritty-graphics`, `joplin`, `joplin-desktop`, `novelwriter`,
`stably-orca-bin`, `typora`, `visual-studio-code-bin` and `xmind`.
`alacritty-graphics` provides `alacritty` and can replace the standard package
after you confirm the transaction.

On x86_64, the JohnnyEn profile enables `[multilib]` for Steam if needed
and runs a full system update to synchronize the new repository. Pacman can
prompt for Steam's GPU drivers or VirtualBox's kernel module provider. If you
choose `virtualbox-host-dkms`, install the headers for your kernel. Application
installation errors are recorded in `Install-Logs/`.

QuickShell, Bluetooth, Thunar and SDDM can be selected in the installer. To use
the optional integrations, install the packages you want separately.

| Feature | Package |
| --- | --- |
| Alternative NetworkManager tray applet | `nm-tray` |
| Three-finger pointer back and forward gestures | `wlrctl` |

The Arch KDE Connect package ships `/usr/bin/kdeconnectd` and the
`org.kde.kdeconnect.service` D-Bus service. The session launches its indicator when installed.
[Arch package file list](https://archlinux.org/packages/extra/x86_64/kdeconnect/files/)

## Recovery and uninstall

Use the [recovery guide](docs/recovery.md) to save the system state, restore a
configuration backup, or reinstall a pinned revision. The installer preserves
configuration backups on repeat runs, including Express upgrades.

Run `./uninstall.sh` to select packages for removal and active configuration
paths to archive. Use the configuration checklist on its own to keep your
packages. The script moves selected paths into a new
`~/.config/hyprland-uninstall-*` directory and preserves the existing backups.

### Optional upstream content

| Installer option | Source |
| --- | --- |
| GTK themes and icons | [JaKooLit/GTK-themes-icons](https://github.com/JaKooLit/GTK-themes-icons) |
| Additional SDDM theme | [JaKooLit/simple-sddm-2](https://github.com/JaKooLit/simple-sddm-2) |
| Additional wallpapers | [JaKooLit/Wallpaper-Bank](https://github.com/JaKooLit/Wallpaper-Bank) |

#### ✨ for ZSH and OH-MY-ZSH installation

> installer should auto change your default shell to zsh. However, if it does not, do this

```bash
chsh -s $(which zsh)
zsh
source ~/.zshrc
```

- reboot or logout
- by default `agnosterzak` theme is installed. Which is from external oh-my-zsh theme. You can find more themes from this [`OH-MY-ZSH-THEMES`](https://github.com/ohmyzsh/ohmyzsh/wiki/Themes)
- to change the theme, `SUPER SHIFT O` , choose desired theme, and close and open terminal.
- or manually edit `~/.zshrc` . Look for ZSH_THEME="desired theme"

#### 🎞️ AGS Overview DEMO

- in case you wonder, here is a short demo of AGS overview [Youtube LINK](https://youtu.be/zY5SLNPBJTs)

#### ✨ TO DO once installation done and dotfiles copied

- SUPER H for HINT or click on the waybar HINT! Button
- Head over to [KooL Hyprland WIKI](https://github.com/JaKooLit/Hyprland-Dots/wiki)

#### 🙋 Got a questions regarding the Hyprland Dots or configurations? 🙋

- Head over to wiki Link [`WIKI`](https://github.com/JaKooLit/Hyprland-Dots/wiki)

#### ⌨ Keybinds

- Keybinds [`CLICK`](https://github.com/JaKooLit/Hyprland-Dots/wiki/Keybinds)

> [!TIP]
> KooL Hyprland has a searchable keybind function via rofi. (SUPER SHIFT K) or right click the `HINTS` waybar button

#### 🔄 switching between Hyprland-git and none Hyprland-git

- Manage the package variant with pacman or your AUR helper. The installer accepts a package that provides `hyprland`.
- Readme is also there

#### 🙋 👋 Having issues or questions?

- for the install part, kindly open issue on this repo
- for the Pre-configured Hyprland dots / configuration, submit issue [`here`](https://github.com/JohnnyEn/Hyprland-Dots/issues)

#### 🔧 Proper way to re-installing a particular script from install-scripts directory

- CD into Arch-Hyprland directory and then ran the below command.
- i.e. `./install-scripts/gtk-themes.sh` - For reinstall GTK Themes or
- `./install-scripts/sddm.sh` - For reinstall sddm

> [!IMPORTANT]
> DO NOT cd into install-scripts directory as script will most likely to fail
#### 🛠️ Optional system monitor scripts (cross-distro compatible)
- These installer helpers will set up user-level services and install required packages automatically.
- Works on Fedora, Arch, and other distributions using standard tools.
- Re-run any time from the repo root (do not `cd` into `install-scripts`).

- `./install-scripts/battery-monitor.sh`
  - Installs: `acpi`, `libnotify`
  - Creates: `~/.config/hypr/scripts/battery-monitor.sh` and user service `battery-monitor.service`
  - Manage: `systemctl --user status|start|stop battery-monitor`
- `./install-scripts/disk-monitor.sh`
  - Installs: `libnotify`
  - Creates: `~/.config/hypr/scripts/disk-monitor.sh` and user service `disk-monitor.service`
  - Manage: `systemctl --user status|start|stop disk-monitor`
- `./install-scripts/temp-monitor.sh`
  - Installs: `lm_sensors`, `libnotify`
  - Detects sensors (runs `sudo sensors-detect --auto` once)
  - Creates: `~/.config/hypr/scripts/temp-monitor.sh` and user service `temp-monitor.service`
  - Manage: `systemctl --user status|start|stop temp-monitor`
> Packages above are installed by the respective installer scripts; no manual action is required. If you prefer package pre-install via the main package list, ensure `acpi`, `lm_sensors`, and `libnotify` are present in your setup.

#### 🛣️ Roadmap:

- [ ] show a progress bar in downloading and compiling part when installing outside AUR or official repo

#### ❗ other known issues

- [ ] If you are using this script on an Arch-Based distros like Arco linux, or cachy OS or EOS or Manjaro, make sure to install pipewire, pipewire-pulse & pipewire-audio first. Arco Linux, on some of their ISO's still shipped with pulseaudio as audio backend. You will experience getting "stuck" on installation.
- [ ] To install pipewire and its services , `sudo pacman -Syu --needed pipewire wireplumber pipewire-audio pipewire-alsa pipewire-pulse` . When prompted, remove / replace pulseaudio. After that, you can ran `./install.sh`
- [ ] installing of cava-git on a newly installed Arch makes the install keep hanging. Switched back to cava. After booting and logged in, if cava dont work, replace it cava-git `yay -S cava-git` or `paru -S cava-git`
  > [!NOTE]
  > Auto start of Hyprland after login (no SDDM or GDM or any login managers)
- [ ] This was disabled a few days ago. (19 May 2024). This was because some users, after they used the Distro-Hyprland scripts with other DE (gnome-wayland or plasma-wayland), if they choose to login into gnome-wayland for example, Hyprland is starting.
- [ ] to avoid this, I disabled it. You can re-enable again by editing `~/.zprofile` . Remove all the # on the first lines
#### 📒 Final Notes

- join my discord channel [`Discord`](https://discord.gg/RZJgC7KAKm)
- Feel free to copy, re-distribute, and use this script however you want. Would appreciate if you give me some loves by crediting my work :)

#### ✍️ Contributing

- As stated above, these script does not contain actual config files. These are only the installer of packages
- Review active branches in [JohnnyEn/Hyprland-Dots](https://github.com/JohnnyEn/Hyprland-Dots/branches).
- Want to contribute on KooL-Hyprland-Dots Click [`HERE`](https://github.com/JohnnyEn/Hyprland-Dots/blob/main/CONTRIBUTING.md) for a guide how to contribute
- Want to contribute on This Installer? Click [`HERE`](https://github.com/JohnnyEn/Arch-Hyprland/blob/main/CONTRIBUTING.md) for a guide how to contribute

#### 👍👍👍 Thanks and Credits!

- [`Hyprland`](https://hyprland.org/) Of course to Hyprland and @vaxerski for this awesome Dynamic Tiling Manager.

## 💖 Support

- a Star on my Github repos would be nice 🌟

- Subscribe to my Youtube Channel [YouTube](https://www.youtube.com/@Ja.KooLit)

- you can also give support through coffee's or btc 😊

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/jakoolit)

or

[!["Buy Me A Coffee"](https://www.buymeacoffee.com/assets/img/custom_images/orange_img.png)](https://www.buymeacoffee.com/JaKooLit)

Or you can donate cryto on my btc wallet :)

> 1N3MeV2dsX6gQB42HXU6MF2hAix1mqjo8i

![Bitcoin](https://github.com/user-attachments/assets/7ed32f8f-c499-46f0-a53c-3f6fbd343699)

#### 📹 Youtube videos (Click to view and watch the playlist) 📹

[![Youtube Playlist Thumbnail](https://raw.githubusercontent.com/JaKooLit/screenshots/main/Youtube.png)](https://youtube.com/playlist?list=PLDtGd5Fw5_GjXCznR0BzCJJDIQSZJRbxx&si=iaNjLulFdsZ6AV-t)

## 🥰🥰 💖💖 👍👍👍

[![Stargazers over time](https://starchart.cc/JaKooLit/Arch-Hyprland.svg?variant=adaptive)](https://starchart.cc/JaKooLit/Arch-Hyprland)
