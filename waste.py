import time

try:
    while True:
        print("⚡ Keeping Lightning AI env alive...")
        time.sleep(500)
except KeyboardInterrupt:
    print("🔴 Stopped.")
