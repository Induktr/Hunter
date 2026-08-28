import sys
import os

# Ensure project root is in python path
sys.path.insert(0, os.path.abspath("."))

import asyncio
import threading
import time
import httpx
import gradio as gr
from src.app.main import main as run_hunter
from src.shared.core.logger import logger
from src.sensors.search_engine import search_engine
from src.brain.ai_client import ai_researcher
from src.shared.utils.excel_manager import excel_manager

# Explicit Hugging Face ZeroGPU support
try:
    import spaces
    gpu_decorator = spaces.GPU
except Exception:
    def gpu_decorator(func):
        return func

# ---------------------------------------------------------------------------
# 1. Background Hunter Engine Worker
# ---------------------------------------------------------------------------
def start_background_hunter():
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        logger.info("🚀 Background Hunter Engine Thread starting...")
        loop.run_until_complete(run_hunter())
    except Exception as e:
        logger.error(f"Hunter background loop error: {e}")

worker_thread = threading.Thread(target=start_background_hunter, daemon=True)
worker_thread.start()

# ---------------------------------------------------------------------------
# 2. Internal 24/7 Self-Heartbeat & Keep-Alive Daemon
# ---------------------------------------------------------------------------
def start_internal_heartbeat():
    """
    Self-pinging loop running 24/7 inside the container to generate continuous activity
    and prevent idle sleeps.
    """
    logger.info("💓 Internal Self-Ping Heartbeat Daemon initialized...")
    time.sleep(15)
    
    space_name = os.getenv("SPACE_ID", "Nikits3/hunter-sniper")
    hf_token = os.getenv("HF_TOKEN", "")
    
    headers = {"User-Agent": "Hunter-Self-Pinger/1.0"}
    if hf_token:
        headers["Authorization"] = f"Bearer {hf_token}"

    while True:
        try:
            with httpx.Client(timeout=10.0) as client:
                res = client.get("http://127.0.0.1:7860/")
                logger.info(f"💓 [Self-Heartbeat] Local ping OK ({res.status_code})")
                
                if hf_token:
                    api_url = f"https://huggingface.co/api/spaces/{space_name}"
                    res_api = client.get(api_url, headers=headers)
                    logger.info(f"💓 [HF-API Heartbeat] Space status: {res_api.status_code}")
        except Exception as e:
            logger.debug(f"Heartbeat tick: {e}")
            
        time.sleep(10 * 60)

heartbeat_thread = threading.Thread(target=start_internal_heartbeat, daemon=True)
heartbeat_thread.start()

# ---------------------------------------------------------------------------
# 3. Gradio Web Control Dashboard (Decorated with @spaces.GPU for ZeroGPU)
# ---------------------------------------------------------------------------
@gpu_decorator
def perform_web_research_sync(topic: str):
    if not topic or not topic.strip():
        return "⚠️ Please enter a topic for research."
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        search_data = loop.run_until_complete(search_engine.search(topic))
        results = loop.run_until_complete(ai_researcher.perform_research(topic, search_data['content']))
        if results:
            filepath = excel_manager.generate(results, filename=f"research_{topic.replace(' ', '_')}.xlsx")
            return f"✅ TSD Lead Matrix Generated! Found {len(results)} leads. File: {filepath}"
        return "❌ No structured leads found."
    except Exception as e:
        return f"Error: {e}"

def get_status():
    return "🟢 **Hunter AI Sniper Status:** RUNNING 24/7 (Djinni, LinkedIn, Upwork, Telegram Listeners & Heartbeat Active)"

with gr.Blocks(title="Hunter AI Job Sniper", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🎯 Hunter AI Job Sniper — Control Dashboard")
    gr.Markdown("### Socratic Dialogue Protocol (TSD v27.2.2) Cognitive Engine")
    
    status_box = gr.Markdown(get_status())
    
    with gr.Tab("🔍 Deep B2B Research (TSD Matrix)"):
        with gr.Row():
            topic_input = gr.Textbox(label="Research Topic / Target Market", placeholder="e.g. FinTech startups hiring React developers Europe", scale=4)
            submit_btn = gr.Button("🚀 Run TSD Research", variant="primary", scale=1)
        
        output_box = gr.Textbox(label="Research Result", interactive=False)
        submit_btn.click(fn=perform_web_research_sync, inputs=topic_input, outputs=output_box)

    with gr.Tab("ℹ️ System Info"):
        gr.Markdown("""
        **Active Scrapers & Listeners:**
        - 🟢 **Djinni.co Scraper:** 15-min adaptive polling with DedupStore
        - 🟢 **LinkedIn Jobs Scraper:** European remote feed with 2-stage AI cascade
        - 🟢 **Telegram Listener:** Real-time MTProto channel socket
        - 🟢 **TSD Cognitive Engine:** 19-point First Principles & Chris Voss Negotiation
        - 🟢 **Heartbeat Daemon:** Continuous 24/7 self-ping keep-alive
        """)

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)
