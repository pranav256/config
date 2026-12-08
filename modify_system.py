import os
import subprocess


def run(cmd: str) -> int:
    return subprocess.run(cmd, shell=True).returncode


# Programs
def install() -> None:
    os.makedirs("/etc/xbps.d", exist_ok=True)
    run("cp -r xbps.d/* /etc/xbps.d/")
    run(
        "xbps-install -Syu "
        # Runit services & system
        "xbps elogind dbus-elogind polkit-devel polkit-elogind acpid alsa-utils "
        "bluez cronie NetworkManager greetd tuigreet zramen tlp base-devel git "
        # Wayland / Sway + X11 fallback
        "sway swaybg swayidle swaylock Waybar mako wofi rofi grim slurp "
        "wl-clipboard wlsunset xdg-desktop-portal-wlr nwg-look brightnessctl foot "
        "alacritty bspwm polybar sxhkd feh flameshot xrdb xbacklight dunst "
        # Audio (PipeWire)
        "pipewire alsa-pipewire pamixer "
        # Shell & CLI tools
        "fish-shell neovim tmux btop bat eza fd ripgrep lazygit fzf uv "
        "jq tree-sitter python3-pip pywal "
        # Apps & utilities
        "firefox telegram-desktop pcmanfm mpv blueman gvfs-mtp mtpfs "
        "simple-mtpfs lxappearance unzip 7zip nodejs libreoffice-calc "
        "torbrowser-launcher qbittorrent ffmpeg ffmpegthumbnailer "
        # Fonts
        "noto-fonts-ttf noto-fonts-emoji nerd-fonts-ttf"
    )

    configure_greetd()
    for svc in ("acpid", "bluetoothd", "cronie", "dbus", "greetd", "NetworkManager", "zramen"):
        sv_path = f"/etc/sv/{svc}"
        if os.path.exists(sv_path):
            run(f"ln -sf {sv_path} /var/service/")

    print("Programs done")


def configure_greetd() -> None:
    os.makedirs("/etc/greetd", exist_ok=True)
    with open("/etc/greetd/config.toml", "w") as f:
        f.write(
            '[terminal]\n'
            'vt = 2\n\n'
            '[default_session]\n'
            'command = "tuigreet --time --remember --cmd \'dbus-run-session sway\'"\n'
            'user = "greeter"\n'
        )
    print("greetd configured")


def edit_fstab() -> None:
    for mount_point in ("/code", "/films", "/important", "/tutorials", "/misc"):
        os.makedirs(mount_point, exist_ok=True)

    entries = [
        "UUID=908d171c-d003-4a70-9ea5-2ce6267a23a9 /code btrfs defaults,noatime 0 1",
        "UUID=7cd2166c-e744-416c-8390-ddeb09de9d0f /misc btrfs defaults,noatime 0 1",
        "UUID=0423513a-e50e-4a20-9975-81640333b1d8 /tutorials btrfs defaults,noatime 0 1",
        "UUID=b38d72db-f098-4323-8652-240503b93b63 /films btrfs defaults,noatime 0 1",
        "UUID=01D806FA07C373F0 /important ntfs defaults,noatime 0 1",
    ]
    with open("/etc/fstab", "r+") as fstab:
        existing = fstab.read()
        for entry in entries:
            uuid = entry.split()[0]
            if uuid not in existing:
                fstab.write(f"\n{entry}\n")

    run("mount -a")
    print("fstab done")


if __name__ == "__main__":
    user_input = input(
        "For Installing:1 | For Edit fstab:2 | For Everything:3 | For greetd:4\n"
    ).strip()

    if user_input == "1":
        install()
    elif user_input == "2":
        edit_fstab()
    elif user_input == "3":
        install()
        edit_fstab()
    elif user_input == "4":
        configure_greetd()
    else:
        print("Wrong input")
