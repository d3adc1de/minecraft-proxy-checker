from pathlib import Path

CACHE_DIR = Path("cache")
CACHE_DIR.mkdir(exist_ok=True)

CACHE_FILE = CACHE_DIR / "proxy_cache.txt"
GOOD_CACHE = CACHE_DIR / "good_proxies.txt"
DEAD_CACHE = CACHE_DIR / "dead_proxies.txt"


def load_cache():
    if not CACHE_FILE.exists():
        return set()

    with open(CACHE_FILE, "r", encoding="utf-8") as f:
        return set(
            line.strip()
            for line in f.readlines()
            if line.strip()
        )


def save_cache(proxies):
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        for proxy in proxies:
            f.write(proxy + "\n")


def append_good_proxy(proxy):
    with open(GOOD_CACHE, "a", encoding="utf-8") as f:
        f.write(proxy + "\n")


def append_dead_proxy(proxy):
    with open(DEAD_CACHE, "a", encoding="utf-8") as f:
        f.write(proxy + "\n")