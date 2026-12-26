"""Word list from the OR-Tools repository.

It is not part of this repository, because OR-Tools does not state its origin. It is downloaded on first use, checked
against a hash and kept in data/cache.
"""

import hashlib
import os
import tempfile
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parents[2] / "data" / "cache"
SOURCE = "https://raw.githubusercontent.com/google/or-tools/017b6e219a35be26bc8ae6ce5b23218e8f606549"
FILES = {
    "examples/contrib/words_list.txt": "22d53f3e677f16f732b24984fbd77b5384d7bef903ec199843be6b7cfd39109f",
}


def fetch(name: str) -> Path:
    url, target = f"{SOURCE}/{name}", CACHE / Path(name).name
    if not target.exists():
        with urllib.request.urlopen(url, timeout=120) as response:
            content = response.read()
        if hashlib.sha256(content).hexdigest() != FILES[name]:
            raise RuntimeError(f"{url} has changed since the reference values were recorded")
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as file:
            file.write(content)
        os.replace(file.name, target)  # atomic, because several tests may download at the same time
    return target
