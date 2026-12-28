"""Download the public data with a shallow, sparse git clone.

Usage: python -m saudi_re.fetch
"""

import subprocess

from saudi_re import config


def fetch(dest=config.SOURCE_DIR) -> None:
    if (dest / ".git").exists():
        subprocess.run(["git", "-C", str(dest), "pull", "--ff-only"], check=True)
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["git", "clone", "--depth", "1", "--filter=blob:none", "--sparse", config.SOURCE_REPO, str(dest)],
        check=True,
    )
    subprocess.run(
        ["git", "-C", str(dest), "sparse-checkout", "set", "--no-cone", *config.SOURCE_PATHS],
        check=True,
    )


def list_files(source: str, root=config.SOURCE_DIR):
    return sorted(root.glob(config.SOURCES[source]))


if __name__ == "__main__":
    fetch()
    for name in config.SOURCES:
        print(name, len(list_files(name)), "files")
