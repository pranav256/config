import os
import subprocess


def run(cmd: str) -> int:
    return subprocess.run(cmd, shell=True).returncode


# Programs
def install() -> None:
    run(
        "pacman -Syu --needed "
        # Systemd services & system
        "acpid alsa-utils bluez bluez-utils cronie greetd greetd-tuigreet "
        "networkmanager zram-generator tlp base-devel git "
        # Wayland / Sway + X11 fallback
        "sway swaybg swayidle swaylock waybar mako wofi rofi satty wl-clipboard "
        "wlsunset xdg-desktop-portal-wlr nwg-look brightnessctl foot "
        "alacritty bspwm polybar sxhkd feh flameshot "
        # Audio (PipeWire)
        "pipewire-pulse pipewire-alsa pipewire-jack pamixer wiremix "
        # Shell & CLI tools
        "fish neovim tmux btop fastfetch bat eza fd ripgrep lazygit fzf uv "
        "trash-cli jq tree-sitter-cli python-pip python-pywal "
        # Apps & utilities
        "firefox telegram-desktop pcmanfm mpv blueman gvfs-mtp "
        "mtpfs simple-mtpfs lxappearance unrar unzip 7zip nodejs npm qbittorrent "
        "ffmpeg ffmpegthumbnailer "
        # Fonts
        "noto-fonts noto-fonts-emoji ttf-jetbrains-mono ttf-jetbrains-mono-nerd "
        "ttf-iosevkaterm-nerd ttf-font-awesome ttf-liberation ttf-montserrat"
    )

    configure_greetd()
    configure_zram()
    run("systemctl enable acpid bluetooth cronie greetd NetworkManager")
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


def configure_zram() -> None:
    os.makedirs("/etc/systemd", exist_ok=True)
    with open("/etc/systemd/zram-generator.conf", "w") as f:
        f.write("[zram0]\nzram-size = ram / 2\ncompression-algorithm = zstd\n")
    run("systemctl daemon-reload")
    run("systemctl start systemd-zram-setup@zram0.service")
    print("zram configured")


def edit_fstab() -> None:
    for mount_point in ("/code", "/films", "/important", "/tutorials", "/misc"):
        os.makedirs(mount_point, exist_ok=True)

    entries = [
        "UUID=908d171c-d003-4a70-9ea5-2ce6267a23a9 /code btrfs defaults,noatime 0 1",
        "UUID=7cd2166c-e744-416c-8390-ddeb09de9d0f /misc btrfs defaults,noatime 0 1",
        "UUID=0423513a-e50e-4a20-9975-81640333b1d8 /tutorials btrfs defaults,noatime 0 1",
        "UUID=b38d72db-f098-4323-8652-240503b93b63 /films btrfs defaults,noatime 0 1",
    ]
    with open("/etc/fstab", "r+") as fstab:
        existing = fstab.read()
        for entry in entries:
            uuid = entry.split()[0]
            if uuid not in existing:
                fstab.write(f"\n{entry}\n")

    run("mount -a")
    print("fstab done")


# Swap memory (optional if not using zram-generator)
def create_swap() -> None:
    run("swapon -s")
    run("swapoff -a")
    run("dd if=/dev/zero of=/swapfile bs=1M count=4096")
    run("mkswap /swapfile")
    run("chmod 600 /swapfile")
    run("swapon /swapfile")

    swap_entry = "/swapfile none swap defaults 0 0"
    with open("/etc/fstab", "r+") as fstab:
        if "/swapfile" not in fstab.read():
            fstab.write(f"\n{swap_entry}\n")

    run("mount -a")
    print("Swap memory Done")


if __name__ == "__main__":
    user_input = input(
        "For Installing:1 | For Edit fstab:2 | For Create Swap:3 | For Everything:4 | For greetd:5 | For zram:6\n"
    ).strip()

    if user_input == "1":
        install()
    elif user_input == "2":
        edit_fstab()
    elif user_input == "3":
        create_swap()
    elif user_input == "4":
        install()
        edit_fstab()
        create_swap()
    elif user_input == "5":
        configure_greetd()
    elif user_input == "6":
        configure_zram()
    else:
        print("Wrong input")
