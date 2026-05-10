import socks
import time
import socket

from core.config import *
from core.stats import stats
from core.cache import append_good_proxy, append_dead_proxy


def get_mode_config():
    if MODE == "STRICT":
        return {
            "timeout": STRICT_TIMEOUT,
            "ping_limit": STRICT_PING_LIMIT,
            "rechecks": 3,
            "tag": "STRICT_OK"
        }

    return {
        "timeout": FAST_TIMEOUT,
        "ping_limit": FAST_PING_LIMIT,
        "rechecks": 1,
        "tag": "FAST_OK"
    }


def calculate_score(ping, success_count):
    score = 100

    score -= min(ping // 10, 50)
    score += success_count * 5

    return max(1, min(score, 100))


def check_proxy(proxy, host, port):
    config = get_mode_config()

    timeout = config["timeout"]
    ping_limit = config["ping_limit"]
    rechecks = config["rechecks"]
    tag = config["tag"]

    try:
        ip, p = proxy.split(":")

        success_count = 0
        total_ping = 0

        for _ in range(rechecks):
            test = socks.socksocket()
            test.set_proxy(socks.SOCKS5, ip, int(p))
            test.settimeout(timeout)

            start = time.perf_counter()

            try:
                test.connect((host, port))

                ping = int((time.perf_counter() - start) * 1000)

                if ping <= ping_limit:
                    success_count += 1
                    total_ping += ping

            except:
                pass

            try:
                test.close()
            except:
                pass

        stats.checked += 1

        if success_count == 0:
            stats.dead += 1
            append_dead_proxy(proxy)
            return None

        avg_ping = total_ping // success_count

        if MODE == "STRICT":
            score = calculate_score(avg_ping, success_count)
        else:
            score = 0

        stats.alive += 1

        print(
            f"[{tag}] {proxy:<22} {avg_ping}ms "
            f"| alive={stats.alive} "
            f"| checked={stats.checked} "
            f"| cps={stats.cps()}"
        )

        append_good_proxy(proxy)

        return {
            "proxy": proxy,
            "ping": avg_ping,
            "score": score,
            "stability": f"{success_count}/{rechecks}",
            "status": "tcp_alive"
        }

    except:
        stats.dead += 1
        append_dead_proxy(proxy)
        return None