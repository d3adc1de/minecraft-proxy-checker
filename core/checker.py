import socks
import time

import core.config as config

from core.stats import stats
from core.cache import (
    append_good_proxy,
    append_dead_proxy
)

# ================= MODE CONFIG =================
def get_mode_config():

    if config.MODE == "STRICT":
        return {
            "timeout": config.STRICT_TIMEOUT,
            "ping_limit": config.STRICT_PING_LIMIT,
            "rechecks": 3,
            "tag": "STRICT_OK"
        }

    return {
        "timeout": config.FAST_TIMEOUT,
        "ping_limit": config.FAST_PING_LIMIT,
        "rechecks": 1,
        "tag": "FAST_OK"
    }


# ================= SCORE =================
def calculate_score(ping, success_count):

    score = 100

    score -= min(ping // 10, 50)
    score += success_count * 5

    return max(1, min(score, 100))


# ================= CHECKER =================
def check_proxy(proxy, host, port):

    config_data = get_mode_config()

    timeout = config_data["timeout"]
    ping_limit = config_data["ping_limit"]
    rechecks = config_data["rechecks"]
    tag = config_data["tag"]

    try:

        ip, p = proxy.split(":")

        success_count = 0
        total_ping = 0

        # ===== RECHECK LOOP =====
        for _ in range(rechecks):

            test = socks.socksocket()

            test.set_proxy(
                socks.SOCKS5,
                ip,
                int(p)
            )

            test.settimeout(timeout)

            start = time.perf_counter()

            try:

                test.connect((host, port))

                ping = int(
                    (time.perf_counter() - start) * 1000
                )

                if ping <= ping_limit:

                    success_count += 1
                    total_ping += ping

            except socks.ProxyError as e:
                pass
            except ConnectionRefusedError as e:
                pass
            except Exception as e:
                pass
            try:
                test.close()

            except:
                pass

        # ===== FINAL VALIDATION =====
        stats.checked += 1

        if success_count == 0:

            stats.dead += 1

            append_dead_proxy(proxy)

            return None

        avg_ping = total_ping // success_count

        # ===== SCORE =====
        if config.MODE == "STRICT":

            score = calculate_score(
                avg_ping,
                success_count
            )

        else:
            score = 0

        stats.alive += 1

        # ===== LIVE OUTPUT =====
        print(
            f"[{tag}] "
            f"{proxy:<22} "
            f"{avg_ping}ms "
            f"| stability={success_count}/{rechecks} "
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

    except Exception as e:
        pass

        stats.checked += 1
        stats.dead += 1

        append_dead_proxy(proxy)

        return None