import asyncio
import os
import sys
import time
import httpx
from datetime import datetime

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

# Settings / Configuration
SPACE_NAME = "Nikits3/hunter-sniper"
DIRECT_URL = "https://nikits3-hunter-sniper.hf.space"
WEB_URL = f"https://huggingface.co/spaces/{SPACE_NAME}"
API_RESTART_URL = f"https://huggingface.co/api/spaces/{SPACE_NAME}/restart"
HF_TOKEN = os.getenv("HF_TOKEN", "")

PING_INTERVAL_SECONDS = 15 * 60  # 15 minutes

def log(msg: str):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        print(f"[{now}] {msg}", flush=True)
    except Exception:
        print(f"[{now}] {msg.encode('ascii', 'replace').decode('ascii')}", flush=True)

async def wake_up_space():
    """
    Sends HTTP requests to wake up and keep Hugging Face Space active.
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    if HF_TOKEN:
        headers["Authorization"] = f"Bearer {HF_TOKEN}"

    async with httpx.AsyncClient(timeout=45.0, follow_redirects=True) as client:
        # 1. Try Direct App Ping
        try:
            log(f"[PING] Direct Space URL: {DIRECT_URL}...")
            resp = await client.get(DIRECT_URL, headers=headers)
            log(f"[RESPONSE] Status Code: {resp.status_code}")
            if resp.status_code == 200:
                log("[SUCCESS] Space is AWAKE and responding healthy (200 OK)!")
                return True
            elif resp.status_code in [401, 403, 302, 307]:
                log(f"[INFO] Received HTTP {resp.status_code}. Space is Private or redirecting.")
        except Exception as e:
            log(f"[WARN] Direct ping encountered: {e}")

        # 2. Try Web Page Ping
        try:
            log(f"[PING] Web Page URL: {WEB_URL}...")
            resp = await client.get(WEB_URL, headers=headers)
            log(f"[RESPONSE] Web Page Status: {resp.status_code}")
            if resp.status_code == 200:
                log("[SUCCESS] Web Page request reached Hugging Face Space!")
        except Exception as e:
            log(f"[WARN] Web page ping encountered: {e}")

        # 3. If token is provided and space is sleeping, trigger API restart
        if HF_TOKEN:
            try:
                log(f"[API] Triggering HF API wake-up / restart for {SPACE_NAME}...")
                resp = await client.post(API_RESTART_URL, headers=headers)
                if resp.status_code in [200, 201]:
                    log("[SUCCESS] Space restart/wake-up signal sent successfully via API!")
                    return True
                else:
                    log(f"[API] Response: {resp.status_code} - {resp.text}")
            except Exception as e:
                log(f"[ERROR] API restart failed: {e}")

    return False

async def main():
    log(f"Starting Hugging Face Space Keeper for {SPACE_NAME}")
    log(f"Interval: Every {PING_INTERVAL_SECONDS // 60} minutes")
    
    # Run first ping immediately
    await wake_up_space()

    # Continuous loop
    while True:
        await asyncio.sleep(PING_INTERVAL_SECONDS)
        await wake_up_space()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        log("Space keeper stopped by user.")
