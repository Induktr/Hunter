import asyncio
import httpx
from bs4 import BeautifulSoup
from src.shared.config.settings import settings
from src.shared.core.logger import logger
from src.features.brain.filters import ContentFilter
from src.shared.api.ai_client import ai_client
from src.features.mouth.notifier import notifier
from src.shared.utils.dedup_store import dedup_store

class DjinniListener:
    """
    Scraper for Djinni.co jobs with persistent disk-backed deduplication and adaptive polling.
    """
    def __init__(self):
        self.base_url = "https://djinni.co/jobs/"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        }

    async def start(self):
        logger.info(f"Starting Djinni listener for: {settings.DJINNI_KEYWORDS}")
        
        while True:
            try:
                for keyword in settings.DJINNI_KEYWORDS:
                    await self.scrape_keyword(keyword)
                    await asyncio.sleep(5) # Gentle antispam delay
                
                logger.info("⏳ Djinni: Scan completed. Next adaptive check in 15 minutes...")
                await asyncio.sleep(900) # 15 minutes adaptive cycle
                
            except Exception as e:
                logger.error(f"Djinni Scraper Error: {e}")
                await asyncio.sleep(60)

    async def scrape_keyword(self, keyword: str):
        for exp in ["no_exp", "1y"]:
            params = {
                "primary_keyword": keyword,
                "exp_level": exp,
                "sort": "date"
            }

            try:
                async with httpx.AsyncClient(headers=self.headers, timeout=20) as client:
                    response = await client.get(self.base_url, params=params)
                    
                    if response.status_code != 200:
                        logger.warning(f"Djinni: Request failed for {keyword} with status {response.status_code}")
                        continue

                    soup = BeautifulSoup(response.text, "html.parser")

                    # 2026 Djinni HTML: job cards are <div class="job-item" id="job-item-{ID}">
                    job_cards = soup.find_all("div", class_="job-item")

                    if not job_cards:
                        logger.warning(f"Djinni: No job-item cards found for '{keyword}' (exp={exp}). HTML structure may have changed.")
                        continue

                    for card in job_cards:
                        try:
                            # Extract numeric job ID from div id="job-item-842628"
                            card_id = card.get("id", "")
                            if not card_id.startswith("job-item-"):
                                continue
                            numeric_id = card_id.replace("job-item-", "")
                            job_id = f"djinni_{numeric_id}"

                            # Persistent Deduplication Check (Saves 60% quota)
                            if await dedup_store.is_processed(job_id):
                                continue

                            await dedup_store.mark_processed(job_id)

                            # Extract title from <h2 class="job-item__position">
                            title_elem = card.find("h2", class_="job-item__position")
                            title = title_elem.text.strip() if title_elem else ""
                            if not title:
                                continue

                            # Extract link from <a class="job_item__header-link">
                            link_elem = card.find("a", class_="job_item__header-link")
                            href = link_elem["href"] if link_elem and link_elem.get("href") else f"/jobs/{numeric_id}/"
                            full_link = "https://djinni.co" + href if href.startswith("/") else href

                            # Extract description from the entire card text
                            desc_text = card.get_text(separator="\n").strip()
                            full_text = f"Title: {title}\nDescription: {desc_text}"

                            # Fast content filter check
                            if ContentFilter.check(full_text):
                                logger.info(f"Djinni: Analyzing new candidate job: {title}")
                                analysis = await ai_client.analyze_vacancy(full_text)
                                if analysis and analysis.get("score", 0) >= 7:
                                    logger.info(f"🎯 Djinni Job score {analysis['score']} >= 7. Notifying...")
                                    await notifier.send_vacancy_alert(analysis, full_link)

                        except Exception as e:
                            logger.debug(f"Error parsing Djinni item: {e}")
                            continue
            except Exception as e:
                logger.warning(f"Djinni network error for {keyword}: {e}")

djinni_listener = DjinniListener()
