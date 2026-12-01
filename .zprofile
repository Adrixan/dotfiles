# Login shells: /etc/zprofile runs /etc/profile after ~/.zshenv and rebuilds PATH, so the File Accountant
# cut-over directory (see ~/.zshenv) goes in front again; it exists only where the cut-over ran.
path=("$HOME/.local/share/file-accountant-rs/bin"(N/) $path)
