"""Send N requests to the same route at the same moment and print how long they took.

    python tools/two_clients.py /slow/sync
    python tools/two_clients.py /slow/async 5
    python tools/two_clients.py /slow/async 5 http://127.0.0.1:8001
"""
import sys
import threading
import time
import urllib.request

path = sys.argv[1] if len(sys.argv) > 1 else "/slow/async"
count = int(sys.argv[2]) if len(sys.argv) > 2 else 2
base = sys.argv[3] if len(sys.argv) > 3 else "http://127.0.0.1:8000"
url = f"{base}{path}?seconds=1"


def one(n: int, start: float) -> None:
    with urllib.request.urlopen(url, timeout=30) as response:
        response.read()
    print(f"  client {n}: answered after {time.perf_counter() - start:.1f} s")


start = time.perf_counter()
threads = [threading.Thread(target=one, args=(n, start)) for n in range(1, count + 1)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(f"{count} clients, each route sleeps 1 s: all done in {time.perf_counter() - start:.1f} s")
