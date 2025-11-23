from fastapi import FastAPI
from fastapi.responses import JSONResponse
from threading import Thread
from time import sleep
import requests
from bs4 import BeautifulSoup
from datetime import datetime

app = FastAPI()
matches = []

# Listan med ligor/turneringar
LEAGUES = [
    "premier-league", "la-liga", "serie-a", "bundesliga", "ligue-1",
    "eredivisie", "primeira-liga", "super-lig", "uefa-champions-league",
    "uefa-europa-league", "international"
]

# Lista med bookmakers (exempel)
BOOKMAKERS = ["Bet365", "Unibet", "Pinnacle"]

def scrape_odds():
    global matches
    while True:
        try:
            new_matches = []
            for league in LEAGUES:
                url = f"https://www.oddsportal.com/matches/soccer/{league}/"
                headers = {"User-Agent": "Mozilla/5.0"}
                res = requests.get(url, headers=headers)
                soup = BeautifulSoup(res.text, "html.parser")

                for row in soup.select(".table-main tr.deactivate"):
                    teams_elem = row.select("td.name a")
                    time_elem = row.select("td.time")
                    if not teams_elem or not time_elem:
                        continue

                    match_time_str = time_elem[0].text.strip()
                    hour, minute = map(int, match_time_str.split(":"))
                    now = datetime.now()
                    match_time = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
                    if match_time < now:
                        continue

                    teams = teams_elem[0].text.strip()
                    odds_cells = row.select("td.odds-nowrp")
                    odds_list = [cell.text.strip() for cell in odds_cells if cell.text.strip() != '']
                    if len(odds_list) == 3:
                        new_matches.append({
                            "league": league,
                            "match": teams,
                            "start_time": match_time_str,
                            "odds": odds_list,
                            "bookmakers": BOOKMAKERS
                        })
            matches = new_matches
            print(f"Uppdaterade {len(matches)} matcher")
        except Exception as e:
            print("Fel vid scraping:", e)
        sleep(60)  # Uppdaterar var minut

# Starta scraper i bakgrunden
Thread(target=scrape_odds, daemon=True).start()

# API-endpoint som returnerar matcher som JSON
@app.get("/matches.json")
def get_matches():
    return JSONResponse(content=matches)
