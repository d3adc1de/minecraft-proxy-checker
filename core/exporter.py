import json
from pathlib import Path

OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)


def save_results(results):
    txt_path = OUTPUT_DIR / "alive_proxies.txt"
    json_path = OUTPUT_DIR / "alive_proxies.json"
    csv_path = OUTPUT_DIR / "alive_proxies.csv"
    socks_path = OUTPUT_DIR / "alive_proxies_socks5.txt"

    results.sort(key=lambda x: x["ping"])

    with open(txt_path, "w", encoding="utf-8") as f:
        for r in results:
            f.write(
                f"{r['proxy']} | {r['ping']} ms | score={r['score']} | stability={r['stability']}\n"
            )

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4)

    with open(csv_path, "w", encoding="utf-8") as f:
        f.write("proxy,ping,score,stability,status\n")

        for r in results:
            f.write(
                f"{r['proxy']},{r['ping']},{r['score']},{r['stability']},{r['status']}\n"
            )

    with open(socks_path, "w", encoding="utf-8") as f:
        for r in results:
            f.write(r['proxy'] + "\n")

    print(f"\n[+] Saved TXT:   {txt_path}")
    print(f"[+] Saved JSON:  {json_path}")
    print(f"[+] Saved CSV:   {csv_path}")
    print(f"[+] Saved SOCKS: {socks_path}")