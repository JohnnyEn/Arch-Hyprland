"""Run with python3 tests/test_installer.py /path/to/Hyprland-Dots as a non-root user."""

import io
import os
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import sys
import tempfile
import zipfile


ARCH = Path(__file__).resolve().parents[1]
DOTS_URL = "https://github.com/JohnnyEn/Hyprland-Dots.git"
GTK_URL = "https://github.com/JaKooLit/GTK-themes-icons.git"

FAKE_COMMAND = r"""#!/bin/bash
program="${0##*/}"
case "$program" in
    whiptail|pacman|pacman-conf|yay|sudo|systemctl|makepkg)
        printf '%s %s\n' "$program" "$*" >>"$HOME/commands.log"
        ;;
esac
case "$program" in
    whiptail)
        if [[ " $* " == *" --checklist "* ]]; then
            printf '%s\n' "$INSTALL_OPTIONS" >&2
        elif [[ " $* " == *" --menu "* ]]; then
            printf 'yay\n' >&2
        elif [[ "$*" == *"Prepare Arch Linux"* && "$DECLINE_UPDATE" == 1 ]]; then
            exit 1
        fi
        ;;
    pacman-conf)
        [[ "$*" == --repo-list ]] || exit 96
        printf 'core\nextra\n'
        if [[ "$ENABLE_MULTILIB" != 1 || -f "$HOME/multilib-enabled" ]]; then
            printf 'multilib\n'
        fi
        ;;
    pacman)
        case "$1" in
            -Q) [[ "$2" != pulseaudio && "$2" != "$COMPATIBLE_PROVIDER" ]]; exit $? ;;
            -T)
                if [[ -n "$FAIL_FINAL_PACKAGE" && "$2" == "$FAIL_FINAL_PACKAGE" ]]; then
                    if [[ -f "$HOME/initial-package-check" ]]; then
                        exit 127
                    fi
                    touch "$HOME/initial-package-check"
                fi
                [[ "$2" != "$FAIL_PACKAGE" ]] || exit 127
                [[ -z "$COMPATIBLE_PROVIDER" || "$2" != "$COMPATIBLE_PROVIDER" ]] || exit 0
                if [[ " $NEW_PACKAGES " == *" $2 "* ]]; then
                    grep -Fx "$2" "$HOME/installed-packages" >/dev/null 2>&1
                    exit $?
                fi
                ;;
            -Si) [[ " wallust wlogout alacritty-graphics joplin joplin-desktop novelwriter stably-orca-bin typora visual-studio-code-bin xmind $AUR_ONLY_PACKAGE " != *" $2 "* ]]; exit $? ;;
            -Syu)
                if [[ "$FAIL_UPDATE" == 1 ]]; then
                    echo "simulated full upgrade failure" >&2
                    exit 42
                fi
                touch "$HOME/system-updated"
                if [[ "$HIDE_WHIPTAIL" == 1 ]]; then
                    ln -s "$0" "$TEST_BIN/whiptail"
                fi
                ;;
            -S)
                [[ -f "$HOME/system-updated" ]] || exit 95
                if [[ "${!#}" == "$FAIL_PACKAGE" ]]; then
                    echo "simulated package failure: ${!#}" >&2
                    exit 43
                fi
                printf '%s\n' "${!#}" >>"$HOME/installed-packages"
                ;;
            *) echo "Unexpected pacman call: $*" >&2; exit 96 ;;
        esac
        ;;
    yay)
        [[ "$1" == --aur ]] || exit 97
        [[ -f "$HOME/system-updated" ]] || exit 95
        if [[ "${!#}" == "$FAIL_PACKAGE" ]]; then
            echo "simulated package failure: ${!#}" >&2
            exit 43
        fi
        printf '%s\n' "${!#}" >>"$HOME/installed-packages"
        ;;
    makepkg)
        [[ -f "$HOME/system-updated" && -f PKGBUILD ]] || exit 95
        ln -s "$0" "$TEST_BIN/yay"
        ;;
    sudo)
        case "$1" in
            pacman) exec "$@" ;;
            sed|tee)
                [[ "$ENABLE_MULTILIB" == 1 && "${!#}" == /etc/pacman.conf ]] || exit 96
                [[ "$1" != tee ]] || cat >"$HOME/multilib-config"
                touch "$HOME/multilib-enabled"
                ;;
            *) echo "Unexpected sudo call: $*" >&2; exit 99 ;;
        esac
        ;;
    Hyprland)
        [[ "$1" == --version ]] || exit 95
        printf 'Hyprland 0.57.2 (fixture)\n'
        ;;
    systemctl)
        case "$1" in
            is-active) exit 1 ;;
            reboot) touch "$HOME/reboot-called" ;;
        esac
        ;;
    date)
        if [[ -n "$TEST_DATE" ]]; then
            exec /bin/date --date "$TEST_DATE" "$@"
        fi
        exec /bin/date "$@"
        ;;
    hostnamectl) echo "Chassis: ${TEST_CHASSIS:-desktop}" ;;
    lspci) echo "${TEST_GRAPHICS:-00:02.0 VGA compatible controller [0300]: Intel Graphics [8086:1122]}" ;;
    localectl) echo "X11 Layout: ${TEST_LAYOUT:-cz}" ;;
    systemd-detect-virt) [[ "$TEST_VM" == 1 ]]; exit $? ;;
    awww)
        if [[ "$1" == img ]]; then
            [[ -f "$2" ]] || exit 98
            echo "awww img $2" >> "$HOME/session.log"
            [[ "$FAIL_WALLPAPER" == 1 ]] && exit 46
        fi
        ;;
    gsettings)
        if [[ "$1" == list-schemas ]]; then
            echo "org.gnome.desktop.interface"
        else
            echo "gsettings $3 $4" >> "$HOME/session.log"
            [[ "$FAIL_GSETTINGS" == 1 ]] && exit 48
        fi
        ;;
    xdg-user-dir) echo "$HOME/Pictures" ;;
    wallust)
        if [[ "$FAIL_WALLUST" == 1 ]]; then
            echo "simulated wallust failure" >&2
            exit 45
        fi
        ;;
    cp)
        if [[ "$FAIL_COPY" == 1 && "$3" == config/waybar ]]; then
            echo "simulated Waybar copy failure" >&2
            exit 47
        fi
        exec /bin/cp "$@"
        ;;
esac
exit 0
"""


def git(*args, cwd=None):
    return subprocess.check_output(
        ["git", "-c", "user.name=Installer Test", "-c", "user.email=test@localhost", *args],
        cwd=cwd,
        text=True,
    ).strip()


def init_fixture(path, name, contents):
    git("init", "--quiet", path)
    (path / name).write_text(contents)
    git("add", name, cwd=path)
    git("commit", "--quiet", "-m", "Add installer fixture", cwd=path)


def verify(case, result, status, message):
    assert result.returncode == status, (case, result.returncode, result.stdout)
    assert message in result.stdout, (case, result.stdout)
    if status:
        for text in ("Would you like to reboot", "installation completed", "Loaded & Ready"):
            assert text not in result.stdout, (case, result.stdout)
    else:
        assert "Would you like to reboot" in result.stdout, (case, result.stdout)
    print(f"PASS {case}")


def assert_lua_profile(lua, home, layout, editor, *, software_cursor=False, virtual_machine=False):
    subprocess.run(
        [lua, ARCH / "tests/check_lua_profile.lua", layout, editor,
         str(software_cursor).lower(), str(virtual_machine).lower()],
        env=os.environ | {"HOME": str(home)}, check=True, timeout=15,
    )


def main(dots):
    if os.getuid() == 0:
        raise SystemExit("Run these tests as a non-root user.")

    lua = os.environ.get("LUA") or shutil.which("lua5.4") or shutil.which("lua")
    if lua is None:
        raise SystemExit("Install Lua or set LUA to run the installed profile checks.")

    pin = re.search(
        r'^DOTS_COMMIT="([0-9a-f]{40})"$',
        (ARCH / "install-scripts/dotfiles-main.sh").read_text(),
        re.MULTILINE,
    ).group(1)
    git("cat-file", "-e", f"{pin}^{{commit}}", cwd=dots)

    with tempfile.TemporaryDirectory(prefix="hyprland-installer-test-") as directory:
        root = Path(directory)
        fake_commands = root / "bin"
        fake_commands.mkdir()
        fake_command = fake_commands / "stub"
        fake_command.write_text(FAKE_COMMAND)
        fake_command.chmod(0o755)
        for name in (
            "whiptail", "pacman", "pacman-conf", "yay", "sudo", "systemctl", "hostnamectl", "lspci",
            "localectl", "xdg-user-dir", "xdg-user-dirs-update", "wallust", "cp",
            "clear", "tput", "sleep", "nvim", "vim", "systemd-detect-virt", "awww", "gsettings",
            "Hyprland", "makepkg", "date",
        ):
            (fake_commands / name).symlink_to(fake_command.name)

        system_tools = root / "system-tools"
        system_tools.mkdir()
        for name in (
            "awk", "bash", "cat", "chmod", "cmp", "cut", "date", "dirname", "find", "flock", "git",
            "grep", "groups", "gzip", "head", "install", "ln", "ls", "mkdir", "mktemp", "mv", "ps", "readlink",
            "realpath", "rm", "sed", "sort", "stat", "stdbuf", "tail", "tar", "tee", "touch", "tr", "uname",
            "unzip", "wc", "whoami",
        ):
            executable = shutil.which(name)
            if executable is None:
                raise SystemExit(f"The installer fixture requires {name}.")
            (system_tools / name).symlink_to(Path(executable).resolve())

        dots_remote = root / "dots-remote"
        git("clone", "--quiet", "--shared", dots, dots_remote)
        git("checkout", "--quiet", "--detach", pin, cwd=dots_remote)
        (dots_remote / "copy.sh").write_text("exit 79\n")
        git("add", "copy.sh", cwd=dots_remote)
        git("commit", "--quiet", "-m", "Simulate a newer remote revision", cwd=dots_remote)
        git("config", "uploadpack.allowReachableSHA1InWant", "true", cwd=dots_remote)

        local_dots = root / "local checkout"
        init_fixture(local_dots, "copy.sh", "exit 78\n")
        (local_dots / "copy.sh").write_text(
            '[[ ! -e .git ]] || exit 75\n'
            'grep -Fx "untracked contents" local.txt || exit 77\n'
            'printf "temporary edit\\n" > local.txt\n'
            'exit "${FAIL_LOCAL_COPY:-0}"\n'
        )
        (local_dots / "local.txt").write_text("untracked contents\n")
        (local_dots / "subdirectory").mkdir()
        (local_dots / "subdirectory" / "copy.sh").write_text("exit 76\n")
        local_status = git("status", "--porcelain", cwd=local_dots)

        gtk_remote = root / "gtk-remote"
        git("init", "--quiet", gtk_remote)
        (gtk_remote / "theme").mkdir()
        (gtk_remote / "icon").mkdir()
        with tarfile.open(gtk_remote / "theme/test.tar.gz", "w:gz") as archive:
            contents = b"theme archive contents"
            entry = tarfile.TarInfo("test-theme/index.theme")
            entry.size = len(contents)
            archive.addfile(entry, io.BytesIO(contents))
        with zipfile.ZipFile(gtk_remote / "icon/test.zip", "w") as archive:
            archive.writestr("test-icon/index.theme", "icon archive contents")
        git("add", "theme", "icon", cwd=gtk_remote)
        git("commit", "--quiet", "-m", "Add GTK archives", cwd=gtk_remote)

        broken_gtk = root / "broken-gtk"
        git("clone", "--quiet", "--local", gtk_remote, broken_gtk)
        (broken_gtk / "theme/test.tar.gz").write_text("invalid archive")
        git("add", "theme/test.tar.gz", cwd=broken_gtk)
        git("commit", "--quiet", "-m", "Add a broken archive", cwd=broken_gtk)

        aur_helper_remote = root / "aur-helper-remote"
        init_fixture(aur_helper_remote, "PKGBUILD", "# Fixture for the mocked makepkg command\n")
        missing = root / "missing"
        debian_answer = (
            "y\n" if re.search(r"^(ID_LIKE|ID)=.*(debian|ubuntu)", Path("/etc/os-release").read_text(), re.M | re.I)
            else ""
        )
        sddm_answer = "n\n" if Path("/usr/share/sddm/themes/simple_sddm_2").is_dir() else ""
        answers = f"1\n{debian_answer}y\ny\n2\nn\n{sddm_answer}n\nn\n"

        def fixture_env(home, temporary):
            return os.environ | {
                "HOME": str(home),
                "TMPDIR": str(temporary),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "XDG_DATA_HOME": str(home / ".local/share"),
                "PATH": f"{fake_commands}:{system_tools}",
                "BASH_ENV": "",
                "COPY_TUI_BACKEND": "basic",
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_GLOBAL": "/dev/null",
                "GIT_ALLOW_PROTOCOL": "file",
            }

        def run(case, *, local=None, remote=dots_remote, gtk=None, stdin="n\n",
                hide_whiptail=False, hide_aur_helper=False, **extra):
            case_dir = root / case
            case_dir.mkdir()
            install_repo = case_dir / "Arch-Hyprland"
            git("clone", "--quiet", "--local", ARCH, install_repo)
            for name in ("Hyprland-Dots", "GTK-themes-icons"):
                assert not (install_repo / name).exists()
                (install_repo / name).mkdir()
                (install_repo / name / "keep.txt").write_text("existing checkout contents\n")
            home = case_dir / "user home"
            home.mkdir()
            temporary = case_dir / "tmp"
            temporary.mkdir()
            env = fixture_env(home, temporary) | {
                "HYPRLAND_DOTS_DIR": str(local) if local is not None else "",
                "INSTALL_OPTIONS": '"gtk_themes" "dots"' if gtk is not None else '"dots"',
                "GIT_CONFIG_COUNT": "3",
                "GIT_CONFIG_KEY_0": f"url.{remote.as_uri()}.insteadOf",
                "GIT_CONFIG_VALUE_0": DOTS_URL,
                "GIT_CONFIG_KEY_1": f"url.{(gtk or missing).as_uri()}.insteadOf",
                "GIT_CONFIG_VALUE_1": GTK_URL,
                "GIT_CONFIG_KEY_2": f"url.{aur_helper_remote.as_uri()}.insteadOf",
                "GIT_CONFIG_VALUE_2": "https://aur.archlinux.org/yay-bin.git",
            } | extra
            if hide_whiptail or hide_aur_helper:
                test_bin = case_dir / "bin"
                test_bin.mkdir()
                excluded = {"stub"}
                if hide_whiptail:
                    excluded.add("whiptail")
                    stdin = "y\n" + stdin
                    env["HIDE_WHIPTAIL"] = "1"
                if hide_aur_helper:
                    excluded.add("yay")
                for command in fake_commands.iterdir():
                    if command.name not in excluded:
                        (test_bin / command.name).symlink_to(fake_command)
                env["PATH"] = f"{test_bin}:{system_tools}"
                env["TEST_BIN"] = str(test_bin)
            result = subprocess.run(
                ["./install.sh"], cwd=install_repo, env=env, input=stdin,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                timeout=45, start_new_session=True,
            )
            logs = "\n".join(log.read_text() for log in (install_repo / "Install-Logs").glob("*.log"))
            for name in ("Hyprland-Dots", "GTK-themes-icons"):
                assert (install_repo / name / "keep.txt").read_text() == "existing checkout contents\n"
            assert not list(temporary.iterdir()), (case, list(temporary.iterdir()))
            assert not (home / "reboot-called").exists(), (case, result.stdout)
            return result, logs, home

        always_installed = "hyprsunset wiremix fzf rofi-calc rsync lm_sensors"
        portal_backends = "xdg-desktop-portal xdg-desktop-portal-gtk xdg-desktop-portal-hyprland"
        result, logs, home = run(
            "pinned-copy-and-gtk", stdin=answers, gtk=gtk_remote,
            NEW_PACKAGES=f"{always_installed} {portal_backends} rofi wallust wlogout quickshell",
            COMPATIBLE_PROVIDER="rofi",
        )
        verify("pinned-copy-and-gtk", result, 0, "Loaded & Ready")
        assert pin in logs and (home / ".config/hypr/hyprland.lua").is_file()
        assert (home / ".config/hypr/.dotfiles-revision").read_text().strip() == pin
        assert (home / ".themes/test-theme/index.theme").read_text() == "theme archive contents"
        assert (home / ".icons/test-icon/index.theme").read_text() == "icon archive contents"
        assert "4) Update" not in result.stdout
        assert "Hyprland 0.57.2 (fixture)" in logs
        package_trace = (home / "commands.log").read_text()
        installed = (home / "installed-packages").read_text().splitlines()
        assert set((always_installed + " " + portal_backends + " wallust wlogout").split()) <= set(installed)
        assert not {"rofi", "quickshell", "steam", "limine"} & set(installed)
        assert "pacman -T rofi-wayland" not in package_trace
        assert "pacman -T rofi\n" in package_trace
        mutations = re.findall(r"^pacman -S(?: |yu )[^\n]*", package_trace, re.M)
        assert mutations[0].startswith("pacman -Syu --needed")
        assert sum(call.startswith("pacman -Syu ") for call in mutations) == 1
        assert not re.search(r"^pacman -(?:R|Sy )", package_trace, re.M)
        print("PASS full upgrade, package providers, and dependencies for the selected desktop")

        result, _, app_home = run(
            "desktop-applications-and-multilib", local=local_dots, INSTALL_OPTIONS='"dots"',
            NEW_PACKAGES="baobab fs-uae-launcher steam virtualbox proton-vpn-gtk-app alacritty-graphics joplin joplin-desktop",
            ENABLE_MULTILIB="1",
        )
        verify("desktop-applications-and-multilib", result, 0, "installation completed")
        app_trace = (app_home / "commands.log").read_text().splitlines()
        assert "pacman -S steam" in app_trace and "pacman -S virtualbox" in app_trace
        assert app_trace.index("pacman -Syu") < app_trace.index("pacman -S steam")
        assert "pacman -S --noconfirm fs-uae-launcher" in app_trace
        assert "pacman -S --noconfirm proton-vpn-gtk-app" in app_trace
        assert "yay --aur -S alacritty-graphics" in app_trace
        assert "yay --aur -S --noconfirm joplin" in app_trace
        assert "yay --aur -S --noconfirm joplin-desktop" in app_trace
        assert not any(line.startswith("yay ") and line.endswith(" fs-uae-launcher") for line in app_trace)
        print("PASS desktop application sources, provider prompts, and multilib")

        desktop_home = home
        desktop_waybar = desktop_home / ".config/waybar"
        assert os.readlink(desktop_waybar / "config") == "configs/[TOP] Everforest-custom"
        assert os.readlink(desktop_waybar / "style.css") == "style/[Transparent] Crystal Clear.css"
        assert (desktop_waybar / "config").is_file() and (desktop_waybar / "style.css").is_file()
        assert (desktop_home / ".config/rofi/.current_wallpaper").resolve(strict=True).is_file()
        assert (desktop_home / ".config/hypr/monitor-configs/profiles/.current").resolve(strict=True).is_file()
        assert_lua_profile(lua, desktop_home, "cz", "nvim")
        print("PASS desktop Lua profile and portable Waybar defaults")

        marker = desktop_home / ".config/hypr/.initial_startup_done"
        boot = desktop_home / ".config/hypr/initial-boot.sh"
        (desktop_home / ".themes/Flat-Remix-GTK-Blue-Dark").mkdir()
        (desktop_home / ".icons/Flat-Remix-Blue-Dark").mkdir()
        boot_env = fixture_env(desktop_home, desktop_home.parent / "tmp")
        assert not marker.exists()
        assert subprocess.run([boot], env=boot_env | {"FAIL_WALLPAPER": "1"}, timeout=10).returncode == 46
        assert not marker.exists()
        assert subprocess.run([boot], env=boot_env | {"FAIL_GSETTINGS": "1"}, timeout=10).returncode == 48
        assert not marker.exists()
        subprocess.run([boot], env=boot_env, check=True, timeout=10)
        assert marker.is_file()
        session_log = desktop_home / "session.log"
        successful_boot = session_log.read_text()
        assert "gsettings color-scheme prefer-dark" in successful_boot
        assert "gsettings gtk-theme Flat-Remix-GTK-Blue-Dark" in successful_boot
        assert "gsettings icon-theme Flat-Remix-Blue-Dark" in successful_boot
        subprocess.run([boot], env=boot_env, check=True, timeout=10)
        assert session_log.read_text() == successful_boot
        print("PASS first-login wallpaper and GTK preferences, retries, and completion marker")

        result, logs, _ = run("wallust-failure", stdin=answers, FAIL_WALLUST="1")
        verify("wallust-failure", result, 45, "Required step dotfiles-main.sh failed")
        assert "simulated wallust failure" in logs

        result, logs, _ = run("copy-io-failure", stdin=answers, FAIL_COPY="1")
        verify("copy-io-failure", result, 47, "Required step dotfiles-main.sh failed")
        assert "simulated Waybar copy failure" in logs

        result, logs, _ = run("required-package-failure", FAIL_PACKAGE="wallust")
        verify("required-package-failure", result, 43, "Required step 01-hypr-pkgs.sh failed")
        assert "simulated package failure: wallust" in logs

        result, logs, home = run("failed-system-upgrade", FAIL_UPDATE="1")
        verify("failed-system-upgrade", result, 42, "Required step pacman.sh failed")
        trace = (home / "commands.log").read_text()
        assert "simulated full upgrade failure" in logs and not (home / "system-updated").exists()
        assert "pacman -S " not in trace and "yay " not in trace and "systemctl " not in trace

        result, _, home = run("declined-system-upgrade", DECLINE_UPDATE="1")
        verify("declined-system-upgrade", result, 1, "")
        assert "pacman -S" not in (home / "commands.log").read_text()

        result, _, home = run(
            "minimal-profile-and-bootstrap-without-whiptail", INSTALL_OPTIONS="",
            hide_whiptail=True, hide_aur_helper=True,
            NEW_PACKAGES="hyprland hypridle hyprlock pipewire quickshell rofi xdg-desktop-portal-hyprland",
        )
        verify("minimal-profile-and-bootstrap-without-whiptail", result, 0, "installation completed")
        assert set((home / "installed-packages").read_text().splitlines()) == {"hyprland", "hypridle", "hyprlock", "pipewire"}
        assert "Select an AUR helper" not in (home / "commands.log").read_text()

        result, _, home = run("minimal-profile-with-portal", INSTALL_OPTIONS='"xdph"', NEW_PACKAGES=portal_backends)
        verify("minimal-profile-with-portal", result, 0, "installation completed")
        assert set((home / "installed-packages").read_text().splitlines()) == set(portal_backends.split())

        result, logs, home = run(
            "selected-quickshell-and-needed-aur-helper", local=local_dots,
            INSTALL_OPTIONS='"quickshell" "dots"', NEW_PACKAGES="wallust quickshell qt6-5compat",
            hide_aur_helper=True, AUR_ONLY_PACKAGE="yay",
        )
        verify("selected-quickshell-and-needed-aur-helper", result, 0, "untracked contents")
        assert "Building yay-bin from the AUR" in logs
        assert set((home / "installed-packages").read_text().splitlines()) == {"wallust", "quickshell", "qt6-5compat"}
        trace = (home / "commands.log").read_text()
        assert trace.index("pacman -Syu ") < trace.index("makepkg -si") < trace.index("yay --aur -S ")

        result, logs, home = run("required-final-check-failure", local=local_dots, FAIL_FINAL_PACKAGE="rofi-calc")
        verify("required-final-check-failure", result, 1, "Required step 02-Final-Check.sh failed")
        assert "Missing required package rofi-calc" in logs and "untracked contents" not in result.stdout

        hybrid_graphics = (
            "00:02.0 VGA compatible controller [0300]: Intel Graphics [8086:1122]\n"
            "01:00.0 3D controller [0302]: NVIDIA MX330 [10de:1d16]"
        )
        result, _, home = run("MX330 keeps the installed graphics setup", local=local_dots, TEST_GRAPHICS=hybrid_graphics)
        verify("MX330 keeps the installed graphics setup", result, 0, "NVIDIA detected. Continuing with the existing graphics setup")
        trace = (home / "commands.log").read_text()
        assert "configure NVIDIA" not in trace and "Nouveau to be blacklisted" not in trace
        assert "nvidia-dkms" not in trace and "nouveau" not in trace

        result, _, _ = run("optional-package-and-gtk-failure", local=local_dots, gtk=missing, FAIL_PACKAGE="btop")
        verify("optional-package-and-gtk-failure", result, 0, "Optional step gtk_themes.sh failed")
        assert "Optional desktop utility btop could not be installed" in result.stdout

        result, _, home = run("repository-application-failure", local=local_dots, FAIL_PACKAGE="baobab")
        verify("repository-application-failure", result, 0, "Could not install baobab (exit 43)")
        trace = (home / "commands.log").read_text().splitlines()
        assert "pacman -S --noconfirm baobab" in trace
        assert not any(line.startswith("yay ") and line.endswith(" baobab") for line in trace)

        result, logs, _ = run("gtk-extraction-failure", local=local_dots, gtk=broken_gtk)
        verify("gtk-extraction-failure", result, 0, "Optional step gtk_themes.sh failed")
        assert "Could not extract GTK theme test.tar.gz" in logs
        assert "Extracted GTK themes and icons" not in result.stdout

        result, _, _ = run("unreachable-remote", remote=missing)
        verify("unreachable-remote", result, 1, "Could not fetch Hyprland-Dots commit")

        empty = root / "empty checkout"
        git("init", "--quiet", empty)
        for name, checkout, message in (
            ("missing-local-checkout", missing, "Cannot open local Hyprland-Dots checkout"),
            ("empty-local-checkout", empty, "Expected a Hyprland-Dots checkout root"),
            ("nested-local-checkout", local_dots / "subdirectory", "Expected a Hyprland-Dots checkout root"),
        ):
            result, _, _ = run(name, local=checkout)
            verify(name, result, 1, message)

        result, _, _ = run("local-working-tree", local=local_dots)
        verify("local-working-tree", result, 0, "untracked contents")
        result, _, _ = run("copy-script-failure", local=local_dots, FAIL_LOCAL_COPY="49")
        verify("copy-script-failure", result, 49, "Required step dotfiles-main.sh failed")
        assert git("status", "--porcelain", cwd=local_dots) == local_status
        assert (local_dots / "local.txt").read_text() == "untracked contents\n"

        profile_checkout = root / "direct Lua checkout"
        git("clone", "--quiet", "--local", dots, profile_checkout)
        git("checkout", "--quiet", "--detach", pin, cwd=profile_checkout)

        def copy_profile(name, *, home=None, prompts="", copy_args=(), **extra):
            target = root / name
            target.mkdir()
            if home is None:
                home = target / "home"
                home.mkdir()
            tmp = target / "tmp"
            tmp.mkdir()
            result = subprocess.run(
                ["./copy.sh", *copy_args], cwd=profile_checkout, env=fixture_env(home, tmp) | extra,
                input=prompts, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, timeout=30, start_new_session=True,
            )
            assert result.returncode == 0, (name, result.returncode, result.stdout)
            assert "Loaded & Ready" in result.stdout, (name, result.stdout)
            assert not list(tmp.iterdir()), (name, list(tmp.iterdir()))
            assert not git("status", "--porcelain", cwd=profile_checkout)
            print(f"PASS {name}")
            return home, result.stdout

        hybrid = (
            "00:02.0 VGA compatible controller [0300]: Intel Graphics [8086:1122]\n"
            "01:00.0 3D controller [0302]: NVIDIA MX330 [10de:1d16]"
        )
        laptop_home, _ = copy_profile(
            "laptop hybrid and manual keyboard",
            prompts=f"1\n{debian_answer}n\ncz, us\nn\ny\n1\ny\n{sddm_answer}n\n",
            TEST_CHASSIS="laptop", TEST_GRAPHICS=hybrid,
        )
        assert_lua_profile(lua, laptop_home, "cz,us", "vim")
        laptop_hypr = laptop_home / ".config/hypr"
        assert (laptop_hypr / "hyprlock.conf").is_file()
        active_waybar = laptop_home / ".config/waybar"
        assert os.readlink(active_waybar / "config") == "configs/[TOP] Everforest-custom"
        assert os.readlink(active_waybar / "style.css") == "style/[Transparent] Crystal Clear.css"
        user_config = laptop_hypr / "UserConfigs/UserSettings.lua"
        user_config.write_text("-- retained user Lua settings\n")
        active_config = active_waybar / "configs/Custom profile"
        active_config.write_text("custom profile\n")
        (active_waybar / "config").unlink()
        (active_waybar / "config").symlink_to(active_config)
        active_style = active_waybar / "style/Mine.css"
        active_style.write_text("custom style\n")
        (active_waybar / "style.css").unlink()
        (active_waybar / "style.css").symlink_to("style/Mine.css")
        (laptop_hypr / ".initial_startup_done").touch()

        repeat_prompts = f"1\n{debian_answer}y\ny\n2\nn\nn\nn\nn\nn\ny\n"
        repeat_prompts += f"y\nn\nn\n{sddm_answer}n\n" + "n\n" * 20
        fixed_date = "2026-01-02 03:04:05 UTC"
        legacy_backup = laptop_home / ".config/hypr-backup-back-up_0102_0304"
        legacy_backup.mkdir()
        (legacy_backup / "sentinel").write_text("older backup\n")
        copy_profile("replace Waybar and restore Lua backup", home=laptop_home, prompts=repeat_prompts,
                     TEST_CHASSIS="laptop", TEST_GRAPHICS=hybrid, TEST_DATE=fixed_date, TZ="UTC")
        assert os.readlink(active_waybar / "config") == "configs/Custom profile"
        assert os.readlink(active_waybar / "style.css") == "style/Mine.css"
        assert (active_waybar / "config").read_text() == "custom profile\n"
        assert (active_waybar / "style.css").read_text() == "custom style\n"
        assert user_config.read_text() == "-- retained user Lua settings\n"
        assert (laptop_hypr / ".initial_startup_done").is_file()
        assert len(list(laptop_home.glob(".config/waybar-backup-*"))) == 1

        express_prompts = f"{debian_answer}y\ny\n2\nn\nn\nn\nn\nn\ny\n"
        copy_profile(
            "same-second Express run keeps all backups", home=laptop_home, prompts=express_prompts,
            copy_args=("--express-upgrade",), TEST_CHASSIS="laptop", TEST_GRAPHICS=hybrid,
            TEST_DATE=fixed_date, TZ="UTC",
        )
        hypr_backups = sorted(laptop_home.glob(".config/hypr-backup-back-up_20260102_030405-*"))
        waybar_backups = list(laptop_home.glob(".config/waybar-backup-back-up_20260102_030405-*"))
        assert len(hypr_backups) == len(waybar_backups) == 2
        assert (legacy_backup / "sentinel").read_text() == "older backup\n"
        assert all((backup / "hyprland.lua").is_file() for backup in hypr_backups)
        assert (active_waybar / "config").read_text() == "custom profile\n"

        legacy_home = root / "legacy home"
        legacy_hypr = legacy_home / ".config/hypr"
        legacy_hypr.mkdir(parents=True)
        (legacy_hypr / "hyprland.conf").write_text("legacy configuration\n")
        _, output = copy_profile(
            "VM and safe legacy backup", home=legacy_home, TEST_VM="1",
            prompts=f"1\n{debian_answer}y\ny\n2\nn\n{sddm_answer}n\n",
        )
        assert "Legacy Hyprlang configuration is available at" in output
        assert not (legacy_hypr / "hyprland.conf").exists()
        (legacy_backup,) = legacy_home.glob(".config/hypr-backup-*/hyprland.conf")
        assert legacy_backup.read_text() == "legacy configuration\n"
        assert_lua_profile(lua, legacy_home, "cz", "nvim", software_cursor=True, virtual_machine=True)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]).resolve())
