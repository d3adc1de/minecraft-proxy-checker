import requests
import socket
import time

import core.config as config

from core.cache import (
    load_cache,
    save_cache
)
# ================= STATIC SOURCES =================
PROXY_SOURCES = [

    # ProxyScrape
    "https://api.proxyscrape.com/v2/?request=getproxies&protocol=socks5&timeout=3000&country=all",

    # Proxifly
    "https://cdn.jsdelivr.net/gh/proxifly/free-proxy-list@main/proxies/protocols/socks5/data.txt",

    # TheSpeedX
    "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/socks5.txt",

    # hookzof
    "https://raw.githubusercontent.com/hookzof/socks5_list/master/proxy.txt",

    # r00tee
    "https://raw.githubusercontent.com/r00tee/Proxy-List/main/Socks5.txt",

    # vakhov
    "https://vakhov.github.io/fresh-proxy-list/socks5.txt",

    # openproxylist
    "https://raw.githubusercontent.com/roosterkid/openproxylist/main/SOCKS5_RAW.txt"
]

# ================= SOURCE STATS =================
SOURCE_STATS = {}


# ================= MAIN DOWNLOADER =================
def download_proxies():

    print("[*] Downloading proxy lists...\n")

    proxies = load_cache()

    if proxies:

        print(
            f"[*] Loaded "
            f"{len(proxies)} "
            f"proxies from cache\n"
        )

    # ===== DOWNLOAD LOOP =====
    for url in PROXY_SOURCES:

        SOURCE_STATS[url] = {
            "added": 0,
            "failed": False
        }

        try:

            success = False

            # ===== RETRIES =====
            for _ in range(3):

                try:

                    response = requests.get(
                        url,
                        timeout=10
                    )

                    response.raise_for_status()

                    success = True
                    break

                except:
                    time.sleep(1)

            if not success:

                raise Exception(
                    "All retries failed"
                )

            added = 0

            # ===== PARSE =====
            for line in response.text.splitlines():

                line = line.strip()

                if line.count(":") != 1:
                    continue

                ip, port = line.split(":")

                try:

                    socket.inet_aton(ip)

                    port = int(port)

                    # ===== FILTER BAD PORTS =====
                    if port in [
                        80,
                        8080,
                        3128
                    ]:
                        continue

                    # ===== FILTER LOCAL IPS =====
                    if ip.startswith((
                        "127.",
                        "10.",
                        "192.168.",
                        "172."
                    )):
                        continue

                    proxy = f"{ip}:{port}"

                    before = len(proxies)

                    proxies.add(proxy)

                    if len(proxies) > before:

                        added += 1

                        SOURCE_STATS[url][
                            "added"
                        ] += 1

                except:
                    continue

            print(
                f"[+] "
                f"+{added:<5} "
                f"| {url}"
            )

        except Exception as e:

            SOURCE_STATS[url][
                "failed"
            ] = True

            print(
                f"[!] Source failed: "
                f"{url}"
            )

            print(
                f"    Error: {e}"
            )

    # ===== SAVE CACHE =====
    save_cache(proxies)

    # ===== SOURCE STATS =====
    print(
        "\n========== SOURCE STATS =========="
    )

    for src, data in SOURCE_STATS.items():

        status = (
            "FAILED"
            if data["failed"]
            else "OK"
        )

        print(
            f"[{status}] "
            f"{data['added']:<5} "
            f"| {src}"
        )

    print()

    return list(proxies)