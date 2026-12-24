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
        "wl-clipboard wlsunset xdg-desktop-portal-wlr nwg-look brightnessctl foot qt6ct "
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
            'command = "tuigreet --time --remember --theme \'border=cyan;text=white;prompt=cyan;time=white;action=cyan;button=cyan;container=black;input=white\' --cmd \'dbus-run-session sway\'"\n'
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


def configure_hibernation() -> None:
    if not os.path.exists("/swapfile"):
        print("No /swapfile found.")
        return

    uuid = subprocess.check_output(["findmnt", "-no", "UUID", "/"], text=True).strip()
    offset_out = subprocess.check_output(["filefrag", "-v", "/swapfile"], text=True).splitlines()
    offset = offset_out[3].split()[3].rstrip(".")

    os.makedirs("/etc/dracut.conf.d", exist_ok=True)
    with open("/etc/dracut.conf.d/resume.conf", "w") as f:
        f.write('add_dracutmodules+=" resume "\n')
    run("xbps-reconfigure -fa")

    with open("/etc/default/grub", "r") as f:
        grub = f.read()
    if "resume=" not in grub:
        lines = []
        for line in grub.splitlines():
            if line.startswith("GRUB_CMDLINE_LINUX_DEFAULT="):
                val = line.split("=", 1)[1].strip().strip('"')
                line = f'GRUB_CMDLINE_LINUX_DEFAULT="{val} resume=UUID={uuid} resume_offset={offset}"'
            lines.append(line)
        with open("/etc/default/grub", "w") as f:
            f.write("\n".join(lines) + "\n")
        run("grub-mkconfig -o /boot/grub/grub.cfg")

    print("Hibernation configured (reboot to activate resume)")


if __name__ == "__main__":
    user_input = input(
        "For Installing:1 | For Edit fstab:2 | For Everything:3 | For greetd:4 | For Hibernation:5\n"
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
    elif user_input == "5":
        configure_hibernation()
    else:
        print("Wrong input")
