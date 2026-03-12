import requests
from bs4 import BeautifulSoup
import re
from datetime import datetime, timezone

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "en-US,en;q=0.9",
}

FRUIT_DATA = {
    "Bomb":     {"beli": 5_000,      "robux": 50,   "rarity": "Common"},
    "Spike":    {"beli": 7_500,      "robux": 75,   "rarity": "Common"},
    "Chop":     {"beli": 30_000,     "robux": 100,  "rarity": "Common"},
    "Spring":   {"beli": 60_000,     "robux": 180,  "rarity": "Common"},
    "Kilo":     {"beli": 5_000,      "robux": 50,   "rarity": "Common"},
    "Smoke":    {"beli": 100_000,    "robux": 250,  "rarity": "Uncommon"},
    "Spin":     {"beli": 7_500,      "robux": 75,   "rarity": "Common"},
    "Falcon":   {"beli": 300_000,    "robux": 650,  "rarity": "Uncommon"},
    "Flame":    {"beli": 250_000,    "robux": 550,  "rarity": "Uncommon"},
    "Ice":      {"beli": 350_000,    "robux": 750,  "rarity": "Uncommon"},
    "Sand":     {"beli": 420_000,    "robux": 850,  "rarity": "Uncommon"},
    "Dark":     {"beli": 500_000,    "robux": 950,  "rarity": "Rare"},
    "Revive":   {"beli": 550_000,    "robux": 975,  "rarity": "Rare"},
    "Diamond":  {"beli": 600_000,    "robux": 1000, "rarity": "Rare"},
    "Light":    {"beli": 650_000,    "robux": 1100, "rarity": "Rare"},
    "Love":     {"beli": 700_000,    "robux": 1200, "rarity": "Rare"},
    "Rubber":   {"beli": 750_000,    "robux": 1250, "rarity": "Rare"},
    "Barrier":  {"beli": 800_000,    "robux": 1350, "rarity": "Rare"},
    "Magma":    {"beli": 850_000,    "robux": 1400, "rarity": "Rare"},
    "Quake":    {"beli": 1_000_000,  "robux": 1500, "rarity": "Rare"},
    "Human":    {"beli": 1_000_000,  "robux": 1500, "rarity": "Rare"},
    "Buddha":   {"beli": 1_250_000,  "robux": 1650, "rarity": "Legendary"},
    "String":   {"beli": 1_500_000,  "robux": 1800, "rarity": "Legendary"},
    "Bird":     {"beli": 1_500_000,  "robux": 1800, "rarity": "Legendary"},
    "Phoenix":  {"beli": 1_800_000,  "robux": 2000, "rarity": "Legendary"},
    "Rumble":   {"beli": 2_100_000,  "robux": 2100, "rarity": "Legendary"},
    "Paw":      {"beli": 2_200_000,  "robux": 2200, "rarity": "Legendary"},
    "Gravity":  {"beli": 2_500_000,  "robux": 2300, "rarity": "Legendary"},
    "Dough":    {"beli": 2_800_000,  "robux": 2400, "rarity": "Legendary"},
    "Shadow":   {"beli": 2_900_000,  "robux": 2425, "rarity": "Legendary"},
    "Venom":    {"beli": 3_000_000,  "robux": 2450, "rarity": "Legendary"},
    "Control":  {"beli": 3_200_000,  "robux": 2475, "rarity": "Legendary"},
    "Soul":     {"beli": 3_400_000,  "robux": 2550, "rarity": "Legendary"},
    "Dragon":   {"beli": 3_500_000,  "robux": 2600, "rarity": "Mythical"},
    "Leopard":  {"beli": 5_000_000,  "robux": 2900, "rarity": "Mythical"},
    "Kitsune":  {"beli": 4_000_000,  "robux": 2700, "rarity": "Mythical"},
    "T-Rex":    {"beli": 3_000_000,  "robux": 2500, "rarity": "Mythical"},
    "Spirit":   {"beli": 3_800_000,  "robux": 2650, "rarity": "Mythical"},
    "Mammoth":  {"beli": 5_000_000,  "robux": 2900, "rarity": "Mythical"},
    "Blizzard": {"beli": 2_800_000,  "robux": 2400, "rarity": "Legendary"},
    "Gas":      {"beli": 3_200_000,  "robux": 2500, "rarity": "Legendary"},
    "Portal":   {"beli": 1_500_000,  "robux": 1800, "rarity": "Legendary"},
    "Rocket":   {"beli": 5_000,      "robux": 50,   "rarity": "Common"},
    "Candy":    {"beli": 1_000_000,  "robux": 1500, "rarity": "Rare"},
    "Gravity":  {"beli": 2_500_000,  "robux": 2300, "rarity": "Legendary"},
    "Pilot":    {"beli": 600_000,    "robux": 1000, "rarity": "Rare"},
    "Flower":   {"beli": 2_800_000,  "robux": 2400, "rarity": "Legendary"},
    "Sound":    {"beli": 1_800_000,  "robux": 2000, "rarity": "Legendary"},
    "Quake":    {"beli": 1_000_000,  "robux": 1500, "rarity": "Rare"},
    "Pain":     {"beli": 2_900_000,  "robux": 2450, "rarity": "Legendary"},
    "Spider":   {"beli": 1_500_000,  "robux": 1800, "rarity": "Legendary"},
    "Smoke":    {"beli": 100_000,    "robux": 250,  "rarity": "Uncommon"},
    "Plasma":   {"beli": 3_000_000,  "robux": 2500, "rarity": "Legendary"},
    "Ope":      {"beli": 3_500_000,  "robux": 2600, "rarity": "Mythical"},
}

# All known fruit names as a set for fast lookup
ALL_FRUIT_NAMES = set(k.lower() for k in FRUIT_DATA.keys())


def enrich_fruit(name: str) -> dict:
    key = name.strip().title()
    data = FRUIT_DATA.get(key, {})
    return {
        "name": key,
        "beli": data.get("beli", "Unknown"),
        "robux": data.get("robux", "Unknown"),
        "rarity": data.get("rarity", "Unknown"),
    }


def scrape_fandom_wiki() -> dict:
    """
    Scrape Fandom wiki using their MediaWiki parse API.
    Returns actual HTML that we can parse reliably.
    """
    api_url = (
        "https://blox-fruits.fandom.com/api.php"
        "?action=parse&page=Blox_Fruits_%22Stock%22&prop=wikitext&format=json"
    )
    normal = []
    mirage = []

    try:
        resp = requests.get(api_url, headers=HEADERS, timeout=20)
        resp.raise_for_status()
        data = resp.json()
        wikitext = data.get("parse", {}).get("wikitext", {}).get("*", "")

        if not wikitext:
            return {"source": "fandom_api", "normal": [], "mirage": [], "error": "Empty wikitext"}

        # Parse sections - find Current Stock section
        lines = wikitext.split("\n")
        in_current = False
        in_mirage = False

        for line in lines:
            # Detect section headers
            if "== Current Stock ==" in line or "==Current Stock==" in line:
                in_current = True
                in_mirage = False
            elif "== Mirage ==" in line or "==Mirage==" in line or "mirage" in line.lower() and "==" in line:
                in_mirage = True
                in_current = True
            elif line.startswith("==") and "==" in line[2:]:
                # Another top-level section - stop
                if in_current:
                    break

            if not in_current:
                continue

            # Look for fruit links: [[Fruit Name]] or [[Fruit Name|...]]
            matches = re.findall(r"\[\[([^\]|]+)(?:\|[^\]]*)?\]\]", line)
            for match in matches:
                clean = match.strip().title()
                # Remove "Blox Fruit/" prefix if present
                clean = re.sub(r"^Blox Fruit[s]?/", "", clean).strip()
                if clean in FRUIT_DATA:
                    e = enrich_fruit(clean)
                    if in_mirage:
                        if e not in mirage:
                            mirage.append(e)
                    else:
                        if e not in normal:
                            normal.append(e)

        return {"source": "fandom_api", "normal": normal, "mirage": mirage}

    except Exception as ex:
        return {"source": "fandom_api", "normal": [], "mirage": [], "error": str(ex)}


def scrape_fandom_html() -> dict:
    """Fallback: scrape the rendered HTML page."""
    normal = []
    mirage = []
    try:
        resp = requests.get(
            "https://blox-fruits.fandom.com/wiki/Blox_Fruits_%22Stock%22",
            headers=HEADERS, timeout=20
        )
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")

        content = soup.find("div", class_="mw-parser-output")
        if not content:
            return {"source": "fandom_html", "normal": [], "mirage": [], "error": "No content div"}

        in_current = False
        in_mirage = False

        for el in content.children:
            tag = getattr(el, "name", None)
            text = el.get_text(strip=True) if hasattr(el, "get_text") else str(el)

            if tag in ("h2", "h3"):
                heading = text.lower()
                if "current stock" in heading:
                    in_current = True
                    in_mirage = False
                elif "mirage" in heading:
                    in_mirage = True
                elif in_current and tag == "h2":
                    break  # Left the current stock section

            if not in_current:
                continue

            # Find all links in this element
            if hasattr(el, "find_all"):
                for link in el.find_all("a"):
                    title = link.get("title", "").strip().title()
                    ltext = link.get_text(strip=True).strip().title()
                    for candidate in [title, ltext]:
                        if candidate in FRUIT_DATA:
                            e = enrich_fruit(candidate)
                            if in_mirage:
                                if e not in mirage:
                                    mirage.append(e)
                            else:
                                if e not in normal:
                                    normal.append(e)

        return {"source": "fandom_html", "normal": normal, "mirage": mirage}

    except Exception as ex:
        return {"source": "fandom_html", "normal": [], "mirage": [], "error": str(ex)}


def scrape_beebom() -> dict:
    """Scrape beebom.com which manually updates Blox Fruits stock."""
    normal = []
    mirage = []
    try:
        resp = requests.get(
            "https://beebom.com/blox-fruits-stock/",
            headers=HEADERS, timeout=20
        )
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")

        article = soup.find("article") or soup.find("div", class_=re.compile(r"content|article|post", re.I))
        if not article:
            return {"source": "beebom", "normal": [], "mirage": [], "error": "No article"}

        full_text = article.get_text(separator="\n")
        in_mirage = False

        for line in full_text.splitlines():
            l = line.strip()
            if re.search(r"\bmirage\b", l, re.I):
                in_mirage = True
            elif re.search(r"\bnormal\b.*stock", l, re.I):
                in_mirage = False

            # Check exact fruit name match
            for name in FRUIT_DATA:
                if re.search(rf"(?<!\w){re.escape(name)}(?!\w)", l, re.I):
                    e = enrich_fruit(name)
                    if in_mirage:
                        if e not in mirage:
                            mirage.append(e)
                    else:
                        if e not in normal:
                            normal.append(e)

        return {"source": "beebom", "normal": normal, "mirage": mirage}
    except Exception as ex:
        return {"source": "beebom", "normal": [], "mirage": [], "error": str(ex)}


def get_stock() -> dict:
    """Try all scrapers, return best result."""
    scrapers = [
        scrape_fandom_wiki,    # Most reliable - uses API
        scrape_fandom_html,    # HTML fallback
        scrape_beebom,         # Community site fallback
    ]

    best = {"normal": [], "mirage": [], "source": "none"}
    all_results = []

    for scraper in scrapers:
        result = scraper()
        all_results.append({
            "source": result.get("source"),
            "normal_count": len(result.get("normal", [])),
            "mirage_count": len(result.get("mirage", [])),
            "error": result.get("error"),
        })
        total_new = len(result.get("normal", [])) + len(result.get("mirage", []))
        total_best = len(best["normal"]) + len(best["mirage"])
        if total_new > total_best:
            best = result

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "normal_stock": best.get("normal", []),
        "mirage_stock": best.get("mirage", []),
        "normal_refresh_every": "4 hours",
        "mirage_refresh_every": "2 hours",
        "source_used": best.get("source", "none"),
        "scraper_results": all_results,
    }
