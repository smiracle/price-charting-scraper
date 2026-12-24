import argparse
import concurrent.futures
import csv
import json
import os
import re
import time
from datetime import datetime
from videogame import VideoGame

# # all console names as they appear in pricecharting.com URLs
# CONSOLES = ["super-nintendo", "nes", "nintendo-64", "gamecube", "wii", "wii-u", "nintendo-switch", "gameboy",
#         "gameboy-advance", "nintendo-ds", "virtual-boy", "game-&-watch", "playstation", "playstation-2", "playstation-3",
#         "playstation-4", "sega-master-system", "sega-genesis", "sega-32x", "sega-saturn",
#         "sega-dreamcast", "sega-game-gear", "xbox", "xbox-360", "xbox-one", "atari-2600", "atari-5200"]

CONSOLES = ["super-nintendo"]

# produce exception "Failed to decode response from marionette" in main()
TROUBLE_CONSOLES_MARIONETTE = ["psp", "nintendo-3ds", "atari-7800", "jaguar"]

# produce exception "invalid argument: can't kill an exited process" in main()
TROUBLE_CONSOLES_KILL = ["sega-cd", "gameboy-color", "playstation-vita", "atari-lynx"]

SAMPLE_GAMES = [
    VideoGame("EarthBound", "super-nintendo", "352.34", "2029.69", "6495.00"),
    VideoGame("Chrono Trigger", "super-nintendo", "191.92", "637.64", "2040.00"),
    VideoGame("Zelda Link to the Past", "super-nintendo", "32.12", "188.75", "5185.87"),
    VideoGame("Super Mario World", "super-nintendo", "16.80", "492.50", "4200.00"),
    VideoGame("Super Mario RPG", "super-nintendo", "78.72", "322.08", "1725.86"),
]


def gameCsv(games):
    """Creates or appends to a csv file to store our scraped data.

    Args:
        games: (list of VideoGame objects) videogame data scraped in our program
    """
    dt = datetime.now().strftime("%d-%m-%Y_%H.%M.%S")
    dir_name = dt.split("_")[0]
    fn = "game_prices.csv"

    if not os.path.exists(dir_name):
        os.mkdir(dir_name)

    file_path = os.path.join(dir_name, fn)
    file_exists = os.path.isfile(file_path)

    with open(file_path, "a" if file_exists else "w", newline="") as csv_file:
        fieldnames = ["game", "console", "loose_val", "complete_val", "new_val", "date(D/M/Y)"]
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)

        if not file_exists:
            writer.writeheader()

        for g in games:
            writer.writerow({
                "game": g.getTitle(),
                "console": g.getConsole(),
                "loose_val": g.getLoosePrice(),
                "complete_val": g.getCompletePrice(),
                "new_val": g.getNewPrice(),
                "date(D/M/Y)": dir_name.replace("-", "/"),
            })


def saveToJson(games):
    """Saves or appends to a JSON file to store our scraped data.

    Args:
        games: (list of VideoGame objects) videogame data scraped in our program
    """
    dt = datetime.now().strftime("%d-%m-%Y_%H.%M.%S")
    dir_name = dt.split("_")[0]
    fn = "game_prices.json"

    if not os.path.exists(dir_name):
        os.mkdir(dir_name)

    file_path = os.path.join(dir_name, fn)

    data_to_save = [{
        "game": g.getTitle(),
        "console": g.getConsole(),
        "loose_val": g.getLoosePrice(),
        "complete_val": g.getCompletePrice(),
        "new_val": g.getNewPrice(),
        "date": dir_name.replace("-", "/"),
    } for g in games]

    existing_data = []
    if os.path.isfile(file_path) and os.path.getsize(file_path) > 0:
        with open(file_path, "r") as file:
            existing_data = json.load(file)

    data_to_save = existing_data + data_to_save

    with open(file_path, "w") as file:
        json.dump(data_to_save, file, indent=4)


def scrollBottom(console):
    """Scrolls to the bottom of webpage so all games for the console are loaded.

    Args:
        console: (string) game system name as it appears in the pricecharting URL

    Returns:
        (browser) Selenium WebDriver instance with all values loaded
    """
    from selenium import webdriver

    SCROLL_PAUSE_TIME = 5
    browser = webdriver.Firefox()

    browser.get("https://www.pricecharting.com/console/" + console)
    prevHeight = browser.execute_script("return document.body.scrollHeight")
    atBottom = False  # occasionally selenium lags, this ensures that we are truly at the bottom
    while True:
        time.sleep(SCROLL_PAUSE_TIME)
        browser.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        currHeight = browser.execute_script("return document.body.scrollHeight")
        if prevHeight == currHeight:
            if atBottom:
                break
            atBottom = True
        else:
            atBottom = False
        prevHeight = currHeight

    return browser


def scrapeVals(console, browser, limit=None):
    """Scrapes titles and values for each videogame in our webpage.

    Args:
        console: (string) game system name as it appears in the pricecharting URL
        browser: (browser) Selenium WebDriver instance with all values loaded
        limit: (int | None) optional maximum number of games to return

    Returns:
        (list) VideoGame objects for our console
    """
    from bs4 import BeautifulSoup

    games = []
    soup = BeautifulSoup(browser.page_source, "html.parser")
    for EachPart in soup.select('tr[id*="product-"]'):
        title = "unknown"
        try:
            title = re.search(r">(.*?)</a>", str(EachPart.select('td[class="title"]'))).group(1)
            # Filtering out HTML special characters
            title = BeautifulSoup(title, "html.parser").text
        except AttributeError:
            print(" ".join(["Skipping", title, "..."]))
            continue  # Skip the game if the title is not found

        loosePrice = re.findall(r"\$\d{1,3}(?:,\d{3})*(?:\.\d+)?", str(EachPart.select('td[class="price numeric used_price"]')))
        loosePrice = loosePrice[0][1:].replace(",", "") if len(loosePrice) > 0 else "N/A"
        completePrice = re.findall(r"\$\d{1,3}(?:,\d{3})*(?:\.\d+)?", str(EachPart.select('td[class="price numeric cib_price"]')))
        completePrice = completePrice[0][1:].replace(",", "") if len(completePrice) > 0 else "N/A"
        newPrice = re.findall(r"\$\d{1,3}(?:,\d{3})*(?:\.\d+)?", str(EachPart.select('td[class="price numeric new_price"]')))
        newPrice = newPrice[0][1:].replace(",", "") if len(newPrice) > 0 else "N/A"
        newGame = VideoGame(title, console, loosePrice, completePrice, newPrice)
        games.append(newGame)
        if limit is not None and len(games) >= limit:
            break
    return games


def pullVals(console, limit=None):
    """Pulls values from pricecharting.com.

    Args:
        console: (string) game system name as it appears in the pricecharting URL
        limit: (int | None) optional maximum number of games to return

    Returns:
        (list) VideoGame objects
    """
    print("Pulling values for %s console\n" % (console))
    browser = scrollBottom(console)
    return scrapeVals(console, browser, limit=limit)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Scrape video game market prices from pricecharting.com."
    )
    parser.add_argument(
        "--consoles",
        nargs="+",
        default=CONSOLES,
        help="Console slugs to scrape (default: super-nintendo).",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Maximum number of games to keep per console.",
    )
    parser.add_argument(
        "--format",
        choices=["json", "csv", "both"],
        default="json",
        help="Output file format (default: json).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview sample output without launching Selenium or writing files.",
    )
    return parser.parse_args()


def main(consoles=None, limit=None, output_format="json", dry_run=False):
    """Scrape vals for each console then write output file(s)."""
    target_consoles = consoles or CONSOLES

    if dry_run:
        sample = SAMPLE_GAMES[:limit] if limit is not None else SAMPLE_GAMES
        print(f"[dry-run] Would scrape consoles: {', '.join(target_consoles)}")
        print(f"[dry-run] Output format: {output_format} (no files written)\n")
        print(f"{'Game':<26} {'Console':<16} {'Loose':>9} {'Complete':>10} {'New':>10}")
        print("-" * 75)
        for g in sample:
            print(
                f"{g.getTitle():<26} {g.getConsole():<16} "
                f"${g.getLoosePrice():>8} ${g.getCompletePrice():>9} ${g.getNewPrice():>9}"
            )
        return

    allGames = []
    with concurrent.futures.ThreadPoolExecutor() as executor:
        futureGames = {
            executor.submit(pullVals, console, limit): console
            for console in target_consoles
        }
        for future in concurrent.futures.as_completed(futureGames):
            scrapedConsole = futureGames[future]
            try:
                consoleGames = future.result()
                allGames += consoleGames
                gamesCount = len(consoleGames)
                print(
                    f"{scrapedConsole} console games successfully scraped, "
                    f"{gamesCount} games collected\n"
                )
            except Exception as exc:
                print(f"{scrapedConsole} console generated an exception: {exc}")

    if output_format in ("json", "both"):
        saveToJson(allGames)
    if output_format in ("csv", "both"):
        gameCsv(allGames)


if __name__ == "__main__":
    args = parse_args()
    print("Scraping values from pricecharting.com\n")
    main(
        consoles=args.consoles,
        limit=args.limit,
        output_format=args.format,
        dry_run=args.dry_run,
    )
    print("\nFinished scraping values from pricecharting.com")
