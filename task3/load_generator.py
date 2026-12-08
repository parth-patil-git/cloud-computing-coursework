import os
import time
import threading
import requests

TARGET = os.getenv("TARGET", "http://javabenchmark-service:8080/primecheck")
FREQUENCY = float(os.getenv("FREQUENCY", "1"))

total_requests = 0
failed_requests = 0
total_response_time = 0.0

lock = threading.Lock()


def make_request():
    global total_requests
    global failed_requests
    global total_response_time

    start = time.time()

    try:
        response = requests.get(TARGET, timeout=10)

        elapsed = time.time() - start

        with lock:
            total_requests += 1
            total_response_time += elapsed

            if response.status_code >= 400:
                failed_requests += 1

    except Exception as e:
        elapsed = time.time() - start

        with lock:
            total_requests += 1
            total_response_time += elapsed
            failed_requests += 1

        print(f"Request failed: {e}")


def print_stats():
    while True:
        time.sleep(5)

        with lock:
            avg = (
                total_response_time / total_requests
                if total_requests > 0
                else 0
            )

            print("\n=== Load Generator Statistics ===")
            print(f"Target: {TARGET}")
            print(f"Request Rate: {FREQUENCY}/sec")
            print(f"Total Requests: {total_requests}")
            print(f"Failures: {failed_requests}")
            print(f"Average Response Time: {avg:.4f} seconds")
            print("=================================\n")


if __name__ == "__main__":
    threading.Thread(target=print_stats, daemon=True).start()

    interval = 1.0 / FREQUENCY

    while True:
        threading.Thread(target=make_request).start()
        time.sleep(interval)
