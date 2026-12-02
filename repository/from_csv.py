from csv import DictReader, DictWriter
from random import shuffle

from repository.repository import IFilmsDB
from repository.shemas import MovieData
from config import configs


class FilmsCSV(IFilmsDB):
    def __init__(self):
        # считаем, что файлы лежат в той же диркетории
        self._file_path = configs.BASE_DIR / configs.NEW_FILMS_CSV
        self._removed_filmes_path = configs.BASE_DIR / configs.REMOVED_FILMS_CSV
        self._current_file = None
        self._list_of_movies: list[MovieData] | None = None

        self._connection_attrs = ["_current_file"]

    def create_connection(self):
        self._current_file = open(self._file_path, mode='r', encoding='utf-8-sig')

    def disconnect(self) -> None:
        self._current_file.close()
        self._current_file = None

    def shuffle_films(self) -> list[str]:
        if self._list_of_movies:
            shuffle(self._list_of_movies)
            movie_list = [movie.title_ru for movie in self._list_of_movies]
            return movie_list
        return []

    @IFilmsDB.check_connection_decorator
    def read_films(self) -> list[str]:
        self._list_of_movies = [
            MovieData.model_validate(raw) 
            for raw in list(DictReader(self._current_file, delimiter=';'))
        ]
        
        movie_list = [movie.title_ru for movie in self._list_of_movies]
        return movie_list

    @IFilmsDB.check_connection_decorator
    def remove_film(self, film: str) -> str:
        for i in range(len(self._list_of_movies)):
            if film == self._list_of_movies[i].title_ru:
                cur_film = self._list_of_movies.pop(i)
                break

        titles = list(MovieData.model_fields.keys())
        if self._removed_filmes_path.exists():
            with open(self._removed_filmes_path, mode='a', newline='', encoding='utf-8-sig') as f:
                DictWriter(f, fieldnames=titles, delimiter=';').writerow(cur_film.model_dump())
        else:
            with open(self._removed_filmes_path, mode='a', newline='', encoding='utf-8-sig') as f:
                writer = DictWriter(f, fieldnames=titles, delimiter=';')
                writer.writeheader()
                writer.writerow(cur_film.model_dump())

        self.disconnect()
        # закрываем файл, презаписываем его и открываем снова на чтение, 
        # так как для файла это самая логичная реализация требуемой интерфейсом логики
        try:
            with open(self._file_path, mode='w', newline='', encoding='utf-8-sig') as f:
                writer = DictWriter(f, fieldnames=titles, delimiter=';')
                writer.writeheader()
                writer.writerows([movie.model_dump() for movie in self._list_of_movies])

        finally:
            self.create_connection()

        return cur_film.title_ru