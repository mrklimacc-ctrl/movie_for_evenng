from repository.repository import IFilmsDB
from logger import logger
from repository.shemas import MovieData


class MovieManager:
    def __init__(self, db: IFilmsDB):
        # Используем экземпляр асбтрактного класса для доступа к БД 
        # В нашем случае это будет Google Sheets, 
        # но ничто не мешает использовать другую БД, реализующую этот интерфейс 
        self.db: IFilmsDB = db
        self._films: list[str] | None = None
        self.cur_film_name: str | None = None
        self.cur_film_full_info: MovieData | None = None

    def __enter__(self):
        try:
            self.db.create_connection()
            self._films = self.db.read_films()
            self._films = self.db.shuffle_films()
        except ConnectionError:
            logger.error("### Не удалось установить соединение! Возможно, проблемы с интернетом")
        except Exception:
            logger.debug("### При загрузке фильмов произошла непредвиденная ошибка!")
            raise
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type is not None:
            logger.exception("В процессе выбора фильма произошло непредвиденное исключение! Приносим извинения")
            logger.debug(f"### Exception Type: {exc_type.__name__}")
            logger.debug(f"### Exception Value: {exc}")
            logger.debug(f"### Traceback: {tb}")
        self.db.disconnect()
        logger.debug("### Соединение с таблицей закрыто!")

    def check_film_by_id(self, n: int) -> MovieData | None:
        if self._films != []:
            idx = (n-1) % len(self._films)
            self.cur_film_name = self._films[idx]
            self.cur_film_full_info = self.db.get_film_full_info(self.cur_film_name)
            return self.cur_film_full_info
        else:
            return None

    def choose_film(self) -> str | None:
        if self.cur_film_name is not None:
            name_of_removed = self.db.remove_film(film=self.cur_film_name)
            return name_of_removed
        return None