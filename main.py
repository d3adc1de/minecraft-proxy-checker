from core.downloader import download_proxies
from core.checker import check_proxy
from core.exporter import save_results
from core.stats import stats
from core.threads import adjust_threads

import core.config as config

from concurrent.futures import ThreadPoolExecutor, as_completed
import time


def parse_server(inp: str):
    if ":" in inp:
        host, port = inp.split(":", 1)
        return host.strip(), int(port)

    return inp.strip(), 25565


def main():
    print("=== Minecraft Proxy Checker | MODULAR EDITION ===\n")

    # ===== MODE SELECT =====
    mode_input = input("Select mode (FAST/STRICT): ").strip().upper()

    if mode_input in ["FAST", "STRICT"]:
        config.MODE = mode_input

    print(f"\n[*] Running in {config.MODE} mode\n")

    # ===== SERVER INPUT =====
    server_input = input("Enter server (host or host:port): ")

    host, port = parse_server(server_input)

    # ===== DOWNLOAD =====
    proxies = download_proxies()

    print(f"\n[*] Total unique proxies loaded: {len(proxies)}\n")

    results = []

    # ===== SCAN =====
    for i in range(0, len(proxies), config.BATCH_SIZE):
        batch = proxies[i:i + config.BATCH_SIZE]

        adjust_threads()
        stats.dashboard()

        print(
            f"\n[*] Batch {i // config.BATCH_SIZE + 1} "
            f"| size={len(batch)}\n"
        )

        with ThreadPoolExecutor(
            max_workers=stats.current_threads
        ) as executor:

            futures = [
                executor.submit(
                    check_proxy,
                    proxy,
                    host,
                    port
                )
                for proxy in batch
            ]

            for future in as_completed(futures):
                result = future.result()

                if result:
                    results.append(result)

        time.sleep(config.BATCH_PAUSE)

    # ===== EXPORT =====
    save_results(results)

    # ===== FINAL STATS =====
    elapsed = round(
        time.time() - stats.start_time,
        2
    )

    print("\n========== DONE ==========")
    print(f"Mode    : {config.MODE}")
    print(f"Checked : {stats.checked}")
    print(f"Alive   : {stats.alive}")
    print(f"Dead    : {stats.dead}")
    print(f"CPS     : {stats.cps()}")
    print(f"Threads : {stats.current_threads}")
    print(f"Time    : {elapsed}s")

    input("\nPress Enter to exit...")


if __name__ == "__main__":
    main()