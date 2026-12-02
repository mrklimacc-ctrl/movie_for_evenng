from gspread import Client, Spreadsheet, service_account_from_dict, WorksheetNotFound, SpreadsheetNotFound
from random import shuffle

from repository.repository import IFilmsDB
from repository.shemas import MovieData

from config import configs
from logger import logger
from repository.decorators import retry


class FilmsGSheets(IFilmsDB):
    """Класс для работы со списком фильмов через Google Sheets"""
    def __init__(self):
        self._client: Client | None = None
        self._sheet: Spreadsheet | None = None
        self._list_of_movies: list[MovieData] | None = None

        self._connection_attrs = ["_client", "_sheet"]

    def create_connection(self):
        self._client = self._client_init()
        self._sheet = self._get_table_by_url(self._client)

    def _client_init(self, credentials: dict = configs.GOOGLE_API) -> Client:
        """Создание клиента для работы с Google Sheets."""
        return service_account_from_dict(info=credentials)

    def disconnect(self):
        pass

    def _get_table_by_url(self, client: Client, table_url=configs.TABLE_LINK) -> Spreadsheet:
        """Получение таблицы из Google Sheets по ссылке."""
        try:
            return client.open_by_url(table_url)
        except SpreadsheetNotFound:
            print("### Не удалось подвключиться к таблице!")

    @IFilmsDB.check_connection_decorator
    @retry(3, 10)
    def read_films(self) -> list[str]:
        try:
            worksheet = self._sheet.worksheet(configs.NEW_FILMS_WS_TITLE)
        except WorksheetNotFound:
            logger.debug("### Нет такого листа")
            return None

        data_dicts = worksheet.get_all_records()
        self._list_of_movies = [MovieData.model_validate(row) for row in data_dicts]        

        films = [film.title_ru for film in self._list_of_movies]
        return films

    @IFilmsDB.check_connection_decorator
    @retry(3, 5)
    def remove_film(self, film: str) -> str | None:
        try:
            worksheet_films = self._sheet.worksheet(configs.NEW_FILMS_WS_TITLE)
            worksheet_removed = self._sheet.worksheet(configs.REMOVED_FILMS_WS_TITLE)
        except WorksheetNotFound:
            logger.debug("### Один из листов не найден.")
            return None
        
        # сохраняем заголовки до удаления на случай, если был один элемент
        all_data = [list(self._list_of_movies[0].model_dump(exclude_none=True).keys())]
        cur_film = None

        # достаем искомый фильм
        for i in range(len(self._list_of_movies)):
            if self._list_of_movies[i].title_ru == film:
                cur_film = self._list_of_movies.pop(i)
                break
        
        if cur_film is None:
            return None

        # если лист пустой, записываем сперва заголовки
        data_in_removed = worksheet_removed.acell("A1").value
        if not data_in_removed:
            worksheet_removed.append_row(all_data[0])

        cur_film = list(cur_film.model_dump(exclude_none=True).values())
        worksheet_removed.append_row(cur_film)
        
        for el in self._list_of_movies:
            all_data.append(list(el.model_dump(exclude_none=True).values()))
        # как и в случае с json, полностью перезаписываем
        worksheet_films.clear()
        worksheet_films.update("A1", all_data)

        return film

    def shuffle_films(self) -> list[str]:
        if self._list_of_movies:
            shuffle(self._list_of_movies)
        return [movie.title_ru for movie in self._list_of_movies]

    # def _import_data_from_csv_to_gsheets(self, headers: list[str], films: list[FilmsInfo]) -> str:
    #     """Служебный метод для переноса таблицы из csv в гугл-таблицу"""
    #     worksheet_films = self._sheet.worksheet(configs.NEW_FILMS)

    #     all_data = [headers]
    #     for row in films:
    #         temp = [str(el) for el in row]
    #         all_data.append(temp)

    #     worksheet_films.clear()
    #     worksheet_films.update("A1", all_data)
    
    #     return None