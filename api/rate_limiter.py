import time
from collections import defaultdict, deque

REQUEST_LIMIT = 10
TIME_WINDOW = 1.0

request_history = defaultdict(deque)


def is_rate_limited(ip_address):
    current_time = time.time()

    requests = request_history[ip_address]

    while requests and current_time - requests[0] > TIME_WINDOW:
        requests.popleft()

    if len(requests) >= REQUEST_LIMIT:
        return True

    requests.append(current_time)

    return False