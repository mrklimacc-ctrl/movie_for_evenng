from os import getenv
from json import loads
from dotenv import load_dotenv
from dataclasses import dataclass
from pathlib import Path

load_dotenv()


@dataclass(frozen=True)
class AppConfig():
    GOOGLE_API = loads(getenv("GOOGLE_API", default="{}").replace(r"\\n", r"\n"))
    TABLE_LINK = r'https://docs.google.com/spreadsheets/d/1hR9wrPz6BAL9Ok_8g8UxCqnwbrkOSpNJPaCluwY7pzs'
    NEW_FILMS_WS_TITLE = "films"
    REMOVED_FILMS_WS_TITLE = "removed"

    NEW_FILMS = "new"

    NEW_FILMS_CSV = "movies_database.csv"
    REMOVED_FILMS_CSV = "wathced_movies_database.csv"
    NEW_FILMS_JSON = "movies_database.json"
    REMOVED_FILMS_JSON = "wathced_movies_database.json"
    APP_LOGS = "app.log"
    BASE_DIR = Path(__file__).parent

    QUOTES_PAGES_URLS = {
        "Page 1": "http://quotes.toscrape.com/page/1/",
        "Page 2": "http://quotes.toscrape.com/page/2/",
        "Page 3": "http://quotes.toscrape.com/page/3/",
        "Page 4": "http://quotes.toscrape.com/page/4/",
        "Page 5": "http://quotes.toscrape.com/page/5/",
        "Page 6": "http://quotes.toscrape.com/page/6/",
        "Page 7": "http://quotes.toscrape.com/page/7/",
        "Page 8": "http://quotes.toscrape.com/page/8/",
        "Page 9": "http://quotes.toscrape.com/page/9/",
        "Page 10": "http://quotes.toscrape.com/page/10/",
    }


configs = AppConfig()