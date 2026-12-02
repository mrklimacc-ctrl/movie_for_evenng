from films import MovieManager
from repository.from_gsheets import FilmsGSheets
from repository.from_csv import FilmsCSV
from repository.from_json import FilmsJSON
from repository.repository import MovieData
from logger import logger

def main():
    print("Добро пожаловать в приложение для выбора фильма на вечер!")
    while True:
        how_to_read = int(input("Откуда читать список фильмов? (1 - gsheets, 2 - csv, 3 - json): "))
        match how_to_read:
            case 1:
                branch = "gsheets"
                db = FilmsGSheets()
                break
            case 2:
                branch = "csv"
                db = FilmsCSV()
                break
            case 3:
                branch = "json"
                db = FilmsJSON()
                break
            case _:
                print("Попробуй ещё раз :(")

    with MovieManager(db=db) as catalog:
        logger.info("### Соединение с таблицей установлено, список фильмов загружен успешно!")
        while True:
            n = int(input("Введи любое число: "))
            
            film: MovieData = catalog.check_film_by_id(n)
            if film is None:
                logger.error("### Не удалось получить фильм.")
                break
            print(f"Тебе выпал {"новый" if film.is_new else "не новый"} фильм под названием \"{film.title_ru}\"({film.title_en})")
            print(f"Год: {film.year}\nДлительность: {film.duration_min} минут(-ы)\nСтрана: {film.country}\nЖанр: {film.genre}\nСредний рейтинг: {film.avg_rating:.1f}\nРежиссер: {film.director}")
            answer = int(input("Он тебя устраивает? Это твой окончательный выбор? (1 - Да / 0 - Нет) "))
            if answer == 1:
                removed_film = catalog.choose_film()
                print(f"Фильм под названием \"{removed_film}\" перемещен в просмотренные")
                logger.debug(f"При использовании {branch} фильм под названием \"{removed_film}\" перемещен в просмотренные")
                print(f"Наша компания желает Вам приятного просмотра!")
                break

            print("Тогда повторим процедуру...")

    input("\nНажмите Enter, чтобы выйти...")


if __name__ == "__main__":
    main()