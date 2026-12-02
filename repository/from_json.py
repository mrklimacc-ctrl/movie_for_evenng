from json import load, dump
from random import shuffle

from repository.repository import IFilmsDB
from repository.decorators import timeit
from repository.shemas import MoviesDBInfo, MovieData
from config import configs


class FilmsJSON(IFilmsDB):
    """Класс для работы со списком фильмов из json-файла"""
    def __init__(self):
        # считаем, что файлы лежат в той же диркетории
        self._file_path = configs.BASE_DIR / configs.NEW_FILMS_JSON
        self._removed_filmes_path = configs.BASE_DIR / configs.REMOVED_FILMS_JSON
        self._current_file = None
        self._movies_info: MoviesDBInfo | None = None
        self._list_of_movies: MovieData | None = None

        self._connection_attrs = ["_current_file"]

    def create_connection(self):
        self._current_file = open(self._file_path, mode='r', encoding='utf-8-sig')

    def disconnect(self) -> None:
        self._current_file.close()
        self._current_file = None

    def shuffle_films(self) -> list[str]:
        if self._movies_info:
            shuffle(self._movies_info.movies)
            movie_list = [movie.title_ru for movie in self._movies_info.movies]
            return movie_list
        return []

    @IFilmsDB.check_connection_decorator
    @timeit
    def read_films(self) -> list[str]:
        raw_data = load(self._current_file)
        self._movies_info = MoviesDBInfo.model_validate(raw_data)
        self._list_of_movies = self._movies_info.movies
        movie_list = [movie.title_ru for movie in self._movies_info.movies]
        return movie_list

    # В случае с json мы не дописываем в файл с просмотренными фильмами, 
    # а перезаписываем полностью, добавляя новый элемент 
    # И, как и с csv, перезаписываем обновленный исходный список
    @IFilmsDB.check_connection_decorator
    @timeit
    def remove_film(self, film: str) -> str:
        if self._removed_filmes_path.exists():
            with open(self._removed_filmes_path, mode='r', encoding='utf-8') as f:
                data: MoviesDBInfo = MoviesDBInfo.model_validate(load(f))
        else:
            data: MoviesDBInfo = MoviesDBInfo(
                database_name="Watched movies Collection DB",
                total_records=0,
                movies=[]
            )
            
        for i in range(self._movies_info.total_records):
            if self._list_of_movies[i].title_ru == film:
                cur_movie = self._list_of_movies.pop(i)
                data.movies.append(cur_movie)
                break
        
        data.total_records = len(data.movies)
        self._movies_info.total_records = len(self._list_of_movies)

        self.disconnect()
        try:
            with open(self._removed_filmes_path, mode='w', encoding='utf-8') as f:
                dump(data.model_dump(), f, indent=4, ensure_ascii=False)

            with open(self._file_path, mode='w', encoding='utf-8') as f:
                dump(self._movies_info.model_dump(), f, indent=4, ensure_ascii=False)
        finally:
            self.create_connection()

        return cur_movie.title_ru