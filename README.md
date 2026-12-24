# Pricecharting Scraper

This program uses web scraping to pull market values for video games from [PriceCharting.com](https://www.pricecharting.com/).

PriceCharting uses eBay's APIs to query transactions over the past three months for the vast majority of video games and associated consoles. The data gathered represents an average fair market value for **loose** cartridges, **complete in box (CIB)** games (typically including manual and box), and **sealed (new)** games.

All data scraped by this script is publicly available without payment. Web scraping must be done responsibly with sufficient intervals between requests and should only be used for personal projects.

## Sample Output

Below is a snippet of real SNES data scraped into [`10-12-2023/game_prices.json`](10-12-2023/game_prices.json):

| Game | Console | Loose | Complete (CIB) | New (Sealed) | Date |
| --- | --- | ---: | ---: | ---: | --- |
| EarthBound | `super-nintendo` | $352.34 | $2,029.69 | $6,495.00 | 10/12/2023 |
| Chrono Trigger | `super-nintendo` | $191.92 | $637.64 | $2,040.00 | 10/12/2023 |
| Zelda Link to the Past | `super-nintendo` | $32.12 | $188.75 | $5,185.87 | 10/12/2023 |
| Super Mario World | `super-nintendo` | $16.80 | $492.50 | $4,200.00 | 10/12/2023 |
| Super Mario RPG | `super-nintendo` | $78.72 | $322.08 | $1,725.86 | 10/12/2023 |

### JSON format (`DD-MM-YYYY/game_prices.json`)

```json
[
    {
        "game": "EarthBound",
        "console": "super-nintendo",
        "loose_val": "352.34",
        "complete_val": "2029.69",
        "new_val": "6495.00",
        "date": "10/12/2023"
    }
]
```

### CSV format (`DD-MM-YYYY/game_prices.csv`)

```csv
game,console,loose_val,complete_val,new_val,date(D/M/Y)
EarthBound,super-nintendo,352.34,2029.69,6495.00,10/12/2023
Chrono Trigger,super-nintendo,191.92,637.64,2040.00,10/12/2023
```

## Prerequisites

- [Python 3](https://www.python.org/downloads/)
- [Firefox](https://www.mozilla.org/en-US/firefox/new/)
- [Selenium and geckodriver](https://selenium.dev/selenium/docs/api/py/) + `beautifulsoup4` *(not required for `--dry-run`)*

## Run

Preview the output format without installing Selenium or launching Firefox:

```bash
python scraper.py --dry-run
python scraper.py --dry-run --limit 3
```

Run a real scrape (outputs to `DD-MM-YYYY/game_prices.json` by default):

```bash
python scraper.py
python scraper.py --consoles super-nintendo nes --limit 25 --format both
```

### CLI Options

| Flag | Description |
| --- | --- |
| `--dry-run` | Print sample scraped output without launching Selenium or writing files |
| `--limit N` | Cap the number of games kept per console |
| `--consoles ...` | One or more PriceCharting console slugs (default: `super-nintendo`) |
| `--format {json,csv,both}` | Output format (default: `json`) |
