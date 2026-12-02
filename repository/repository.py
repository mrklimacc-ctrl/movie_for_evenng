from abc import ABC, ABCMeta, abstractmethod
from functools import wraps

from logger import logger
from repository.shemas import MovieData


class MetaSingleton(ABCMeta):
    """Метакласс, реализующий паттерн "Синглтон", чтобы ограничить количество объектов любого из дочерних классов (отвечающих за подключению к конкретной БД) одним"""
    _instances = dict()

    def __call__(cls, *args, **kwds):
        if cls not in cls._instances:
            instance = super().__call__(*args, **kwds)
            cls._instances[cls] = instance

        return cls._instances[cls]


class IFilmsDB(ABC, metaclass=MetaSingleton):
    """Интерфейс, реализующий паттерн 'Репозиторий', для доступа к БД, в которой хранится список фильмов"""
    def __init__(self):
        # Список содержит имена полей, которые отвечают за соединение в классах, реализующих интерфейс 
        # Если не инициализировать его при создании объекта потомка, проверка соденинения будет всегда проваливаться
        # К падению кода это не приведет, ошибка пробросится только в логи
        self._connection_attrs: list[str] = []
        self._list_of_movies: list[MovieData] = None

    @abstractmethod
    def create_connection(self):
        """Подключение к БД"""
        pass

    @abstractmethod
    def read_films(self) -> list[str]:
        """Считать список фильмов из БД"""
        pass

    @abstractmethod
    def remove_film(self, film: str) -> str:
        """Переместить указанный фильм в просмотренные, удалить из изначальной БД"""
        pass

    @abstractmethod
    def shuffle_films(self) -> list[str]:
        """Перемешать фильмы в списке"""

    @abstractmethod
    def disconnect(self) -> None:
        """Закрыть подключение после окончания работы с БД (если требуется)"""
        pass

    @staticmethod
    def check_connection_decorator(func):
        """Декоратор для проверки подключения (его нужно установить до вызова остальных функций). 
        Для корректной работы требует инициализации поля _connection_attrs"""    
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            if not self._is_connected():
                logger.debug("### Подключение отсутствует!")
                return
            return func(self, *args, **kwargs)
        return wrapper

    def _is_connected(self) -> bool:
        if self._connection_attrs == []:
            return False
        
        return all(
            getattr(self, attr, None) is not None 
            for attr in self._connection_attrs
        )

    def get_film_full_info(self, film: str):
        """Метод для поиска фильма по названию. Одинаковый для всех трех классов-потомков"""
        for movie in self._list_of_movies:
            if movie.title_ru == film:
                return movie.model_copy()