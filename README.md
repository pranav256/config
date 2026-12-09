# Dotfiles & System Setup

Lightweight **Wayland (Sway - Tokyo Night)** main desktop setup inspired by [Syndrizzle/hotfiles](https://github.com/Syndrizzle/hotfiles), tuned for **low idle RAM** alongside fallback **X11 (`bspwm` / `i3`)** and **Pywal** setups across three distribution branches.

## Branches

| Branch | Distro | Init System | Package Manager |
|---|---|---|---|
| `artix-linux` *(default)* | Artix Linux | `runit` | `pacman` + `yay` + Chaotic-AUR |
| `arch-linux` | Arch Linux | `systemd` | `pacman` + `yay` |
| `void-linux` | Void Linux | `runit` | `xbps` |
| `fedora-sway` | Fedora Sway | `systemd` | `dnf` + COPR + RPM Fusion |

---

## Quick Start

1. **System packages, services, `greetd`, `zram`, & `fstab`** *(run as `root` / `sudo`)*:
   ```bash
   sudo python3 modify_system.py
   ```
   - `1`: Install packages, configure `greetd` (`tuigreet` + `sway`), and enable system services
   - `2`: Configure `/etc/fstab` mount points
   - `3`: Create a 4 GB swapfile *(optional when using `zramen` / `zram-generator`)*
   - `4`: Run all of the above

2. **User dotfiles, themes, shell & AUR** *(run as your regular user)*:
   ```bash
   python3 config.py
   ```
   - `1`: **Wayland (Sway - Main)** — choose **Tokyo Night** (`1`, default) or **Gruvbox** (`2`) (`sway`, `waybar`, `mako`, `foot`, `wofi`, `rofi`, `lf`, `custom_scripts`, `walls`, `btop`)
   - `2`: Configure shell (`zsh` with Oh My Zsh + plugins, or `fish`)
   - `3`: Set up `pywal` dynamic theming + `fastfetch` + Brave/Alacritty theme generators
   - `4`: Install X11 themes (`bspwm` / `i3` / `polybar` / `alacritty` / `rofi`)
   - `5`: Install `yay` and AUR packages *(Artix / Arch)* or Python deps *(Void)*
   - `6`: Install Dev Tools (`rust`, `uv`, `bun`, `opencode`, `antigravity-cli`)
   - `7`: SSH Keymaker (`ed25519` + `ssh-agent` + clipboard copy)

---

## Wayland Main Stack (Tokyo Night & Low Idle RAM)

- **Compositor**: `sway` (`swaybg`, `swayidle`, `swaylock`, `xdg-desktop-portal-wlr`)
- **Bar & Notifications**: `waybar` (floating Tokyo Night pills, tuned 3–30s polling intervals), `mako`
- **Terminal & Launcher**: `foot --server` + `footclient` (5,000-line scrollback), `rofi`, `wofi`, `rofimoji`
- **Audio & Brightness**: `pipewire`, `pamixer`, `wiremix` (TUI), `brightnessctl`
- **Utilities**: `satty` (screenshots), `wl-clipboard`, `wlsunset`, `nwg-look`, `btop`, `fastfetch`, `lf`, `zramen`

---

## X11 Themes

| Theme | Wallpaper | GTK | Icons |
|---|---|---|---|
| **Nord** | [Nord-Theme-Ports-and-Assets](https://github.com/midnitefox/Nord-Theme-Ports-and-Assets) | [Nordic](https://github.com/EliverLara/Nordic) | [gnome-look](https://www.gnome-look.org/p/1360398/) |
| **Gruvbox** | [exorcist365/wallpapers](https://gitlab.com/exorcist365/wallpapers/) | [Gruvbox-GTK-Theme](https://github.com/Fausto-Korpsvart/Gruvbox-GTK-Theme) | [gnome-look](https://www.gnome-look.org/p/1681460) |
| **Dracula** | [dracula/wallpaper](https://github.com/dracula/wallpaper/) | [dracula/gtk](https://github.com/dracula/gtk) | [Dracula.zip](https://github.com/dracula/gtk/files/5214870/Dracula.zip) |
| **Catppuccin** | [catppuccin/wallpapers](https://github.com/catppuccin/wallpapers) | [catppuccin/gtk](https://github.com/catppuccin/gtk) | [xfce-look](https://www.xfce-look.org/p/1715570/) |
| **Rose Pine** | [rose-pine/wallpapers](https://github.com/rose-pine/wallpapers) | [rose-pine/gtk](https://github.com/rose-pine/gtk) | [rose-pine/gtk](https://github.com/rose-pine/gtk) |
| **Ayu** | [catppuccin/wallpapers](https://github.com/catppuccin/wallpapers) | [Mayu_dark_gtk_theme](https://github.com/mrbrownstone07/Mayu_dark_gtk_theme) | [Dracula.zip](https://github.com/dracula/gtk/files/5214870/Dracula.zip) |
| **Black & White (`bw`)** | — | — | — |
