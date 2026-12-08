import os
import subprocess


def run(cmd: str) -> int:
    return subprocess.run(cmd, shell=True).returncode


# Programs
def install() -> None:
    run("cp global/pacman.conf /etc/pacman.conf")
    run("pacman -S --needed artix-archlinux-support")
    run("pacman-key --populate archlinux")
    run(
        "pacman -Syu --needed ffmpeg ffmpeg4.4 xf86-input-synaptics torbrowser-launcher "
        "xorg-xbacklight lxappearance fzf telegram-desktop firefox neovim fish pavucontrol "
        "python-pywal alacritty pulseaudio pulseaudio-bluetooth blueman bluez bluez-utils "
        "feh flameshot gvfs-mtp btop mtpfs nemo nodejs npm noto-fonts-emoji noto-fonts "
        "tlp unrar unzip mpv git base-devel"
    )
    print("Programs done")


def edit_fstab() -> None:
    for mount_point in ("/code", "/films", "/misc"):
        os.makedirs(mount_point, exist_ok=True)

    entries = [
        "UUID=09623b5a-e8e9-4741-91ed-7be4cb21d51a /films ext4 defaults,noatime 0 1",
        "UUID=ae9107a9-8577-46f4-8d24-049005d88bed /misc ext4 defaults,noatime 0 1",
        "UUID=651cd300-434e-4e80-80fa-9e964a330c8b /code ext4 defaults,noatime 0 1",
    ]
    with open("/etc/fstab", "r+") as fstab:
        existing = fstab.read()
        for entry in entries:
            uuid = entry.split()[0]
            if uuid not in existing:
                fstab.write(f"\n{entry}\n")

    run("mount -a")
    print("fstab done")


# Swap memory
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
        "For Installing:1 | For Edit fstab:2 | For Create Swap:3 | For Everything:4\n"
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
    else:
        print("Wrong input")
