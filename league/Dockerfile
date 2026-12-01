# The league's test machine: Debian with Flatpak for the desktop apps, and
# the terminal programs and services from Debian itself. The Flathub apps
# are installed when the container runs (install.sh), into a volume.
FROM debian:trixie
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 TERM=xterm-256color
RUN apt-get update && apt-get install -y --no-install-recommends \
      flatpak dbus dbus-x11 ca-certificates procps \
      tmux screen bash zsh fish vim neovim emacs-nox nano micro htop btop \
      ranger mc weechat irssi newsboat cmus neomutt less \
      cups-daemon cron openssh-server rsyslog chrony \
    && rm -rf /var/lib/apt/lists/* \
    && flatpak remote-add --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo \
    && useradd -m -s /bin/bash user
CMD ["sleep", "infinity"]
