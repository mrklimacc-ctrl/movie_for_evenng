import logging
from config import configs
from io import TextIOWrapper

logs_path = configs.BASE_DIR / configs.APP_LOGS

logger = logging.getLogger("Movie_app")
logger.setLevel(logging.DEBUG)

if not logger.handlers:
    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] [%(filename)s:%(lineno)d] - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(logging.Formatter("[%(levelname)s] - %(message)s"))
    logger.addHandler(console_handler)

    file_handler = logging.FileHandler(logs_path, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)


def read_row_by_row(file: TextIOWrapper):
    """Функция-генератор, которая считывает файл построчно и отдает по одной строке наружу"""
    # можно использовать стандартный итератор, но тогда вообще непонятно, в чем интерес задания
    current_row = file.readline()
    while current_row != "":
        if not current_row.isspace():
            yield current_row
        current_row = file.readline()

def print_logs(file_path=logs_path) -> None:
    """Функция для печати логов в консоль"""
    print("---------------Читаем текущие логи:------------------\n\n")
    if not file_path.exists():
        print("Файл с логами не найден!")
        return
    
    with open(file_path, "r", encoding="utf-8") as f:
        for row in read_row_by_row(f):
            print(f"--- {row}", end="")
    print("\n\n--------------------Вывод логов завершен----------------------")