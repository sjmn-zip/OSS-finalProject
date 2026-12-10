# [JoopGo] — Lost & Found Feed

Browse recently found items in Korea as a simple feed, instead of searching for one specific item.

> **Status:** Working demo. The app runs locally with real police data from the last 30 days.

---

## Purpose

Existing services such as LOST112 are built for **searching** for one specific lost item.
If you are not sure where or when you lost something, it is hard to look through
recently found items at a glance.

This project shows found items as a **feed of cards** that you can narrow down by
keyword, item type, and date.

## Intended Users

- People who lost something but are not sure exactly where or when
- Students and commuters who want to check recently found items near a certain area

## Features (MVP)

- [x] **Found-item feed:** cards with item name, category, found date, storage place, and photo (if available)
- [x] **Keyword search:** search by item name
- [x] **Filters:** item type and found date
- [x] **Map view:** show an item's storage place on a map
- [x] **Privacy protection:** hide photos for categories that may show personal information (ID cards, credit cards, passports)
- [x] **Automatic updates:** collect the last 30 days of data every 6 hours

### Out of Scope (v1)

- User accounts and login
- Reporting lost items
- Notifications
- Online deployment (the app runs locally)

## Tech Stack

- **Python 3.10+** (same version as our CI)
- **FastAPI** and **Uvicorn** for the web server
- **HTML, CSS, and JavaScript** for the web pages (no framework)
- **folium** (OpenStreetMap) for the map, and the **Kakao Local API** to find the coordinates of a storage place
- **GitHub Actions** for tests and scheduled data collection
- **pytest** and **flake8** for tests and linting

## Data Source

- **National Police Agency: Portal Institution Found Item Information Service**
  ([경찰청_포털기관 습득물정보 조회 서비스](https://www.data.go.kr/data/15057670/openapi.do), `LosPtfundInfoInqireService`)
- Format: XML (REST)
- Terms of use: no restrictions (이용허락범위 제한 없음), as listed on data.go.kr

### How the data is updated

A GitHub Actions workflow ([collect.yml](.github/workflows/collect.yml)) collects the last 30 days of items
for 18 regions every 6 hours and saves them to the [`data` branch](../../tree/data).
The app reads these files, so you do not need a police API key to run it.

```
data/
├── index.json               # update time and the list of dates
├── regions.json             # region codes and names
└── YYYY-MM/YYYY-MM-DD.json  # items found on that date
```

## Getting Started

You need **Python 3.10+** and **git**. Clone the repository instead of downloading the ZIP, because the data comes from a separate branch.

```bash
git clone https://github.com/sjmn-zip/OSS-finalProject.git
cd OSS-finalProject
```

### 1. Add a Kakao API key (optional)

The key is only used to find storage places on the map. Without it, the feed and search still work, but the map opens without a marker.

1. Create an app on [Kakao Developers](https://developers.kakao.com) and copy its REST API key
2. Copy `.env.example` to `.env` (never commit it) and set your key:

```
KAKAO_REST_API=your-key
```

### 2. Run

```bash
py run.py        # Windows
python3 run.py   # macOS / Linux
```

The script creates `.venv`, installs the packages, gets the latest data, starts the server, and opens `http://localhost:8000`.
Run it again to update the data. Press `Ctrl+C` to stop the server.

### Run the tests

```bash
python -m pip install pytest
python -m pytest
```

Run this inside the virtual environment. The tests do not call the real APIs, so no key is needed.

## Example Usage

1. Open `http://localhost:8000` and search for an item, such as `에어팟`
2. Narrow down the cards by keyword, item type, or found date
3. Click **지도 보기** on a card to see its storage place on a map

You can also open these addresses directly. `/api/items` returns JSON:

| Address | Result |
| --- | --- |
| `/api/items?q=에어팟` | Items with the keyword in the name or title |
| `/api/items?category=지갑` | Items in one category |
| `/api/items?start=2026-12-01` | Items found on or after a date |
| `/map?place=종로경찰서` | Map page for a storage place |

`q`, `category`, and `start` can be used together.

## Project Structure

```
├── app/                  # FastAPI server
│   ├── main.py           # entry point
│   ├── items_router.py   # /api/items
│   ├── filter.py         # keyword search and filters
│   ├── map_router.py     # /map
│   ├── map_view.py       # draws the map (folium)
│   └── geocode.py        # place name to coordinates (Kakao)
├── parsing/              # data collection
│   ├── collect.py        # collects 30 days and saves JSON files
│   ├── lost_client.py    # police API client
│   └── lost_parser.py    # XML to items
├── web/                  # landing page and feed page
├── tests/                # tests for the filters and /api/items
├── .github/workflows/    # CI and scheduled collection
├── run.py                # sets up and starts the app
└── data/                 # collected data (from the data branch, not in main)
```

Tests for the map and the collector are in `app/tests/` and `parsing/tests/`.

## Team

| Role | Member | Responsibility |
| --- | --- | --- |
| Data | @uyeonee | Fetch found-item data from the API, parse and clean it |
| Map | @ogang9999 | Show storage places on a map |
| Filter | @ITM-MSJ | Search by keyword and filter by item type and date |
| Web | @sjmn-zip | Build the feed page and connect the web pages |

## How We Work

- Every task is a GitHub issue with an owner and acceptance criteria
- Project board: Backlog → Ready → In progress → In review → Done
- Every change goes through a pull request and is reviewed by another teammate before merging
- Each member opens the pull request that connects their own part to the app
- See [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)

## AI Use

We use AI tools to help with bounded tasks (one issue at a time).
Each pull request notes which tool was used, what it helped with, and how a human checked the result.
Every change is reviewed by a teammate.

## Current Limitations

- Shows only items registered in the police portal system in the last 30 days; new items may appear with a delay
- The feed shows all matching items at once, so it can be slow without a search keyword
- The date filter uses a start date only (team decision for the newest-first feed)
- Keyword search is a simple text match; spacing differences ("검정지갑" vs "검정 지갑") and synonyms ("핸드폰" vs "휴대폰") are not handled
- The map searches by the name of the storage place, so it may show no marker or a different place with a similar name
- Without a Kakao API key, the map opens without a marker
- The JavaScript code has no automated tests; we check it in the browser
- Runs locally only; not deployed online

## Attribution

- Found-item data: National Police Agency, through [data.go.kr](https://www.data.go.kr/data/15057670/openapi.do)
- Map tiles: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
- Place search: [Kakao Local API](https://developers.kakao.com/docs/latest/en/local/dev-guide)
- Code of Conduct: adapted from the [scikit-learn Code of Conduct](https://github.com/scikit-learn/scikit-learn/blob/main/CODE_OF_CONDUCT.md) (BSD 3-Clause License)

## License

This project's code is licensed under the [MIT License](LICENSE).

We chose MIT because we want our code to be openly shared and easy for others to learn from and reuse.
We have no plans to commercialize this project, so a short, permissive license with minimal conditions fits our goals.

The found-item data is **not** covered by this license. It follows the terms of its original provider.
