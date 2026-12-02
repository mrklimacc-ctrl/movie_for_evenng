from functools import wraps, lru_cache, partial, partialmethod, reduce
from time import perf_counter, sleep

from logger import logger


def timeit(func):
    """Декоратор, который выводит в логи время выполнения функции"""
    @wraps(func)
    def wrapper(*args, **kwargs):

        start_time = perf_counter()
        result = func(*args, **kwargs)
        end_time = perf_counter()
        total_time = end_time - start_time

        logger.debug(f"### Выполнение функции {func.__name__} заняло {total_time} секунды.")

        return result
    
    return wrapper

def retry(num: int, delay: float):
    """Декоратор, который в случае исключения в работе обернутой функции
    повторяет попытку выполнить её num раз с задержкой delay"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for i in range(num):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if i == (num - 1):
                        logger.debug(f"Исчерпаны все попытки. Функция {func.__name__} завершилась с ошибкой.")
                        raise e
                    logger.debug(f"Возникла ошибка {e} При выполнении {func.__name__}\tПовторяем попытку...")
                    sleep(delay)
        return wrapper
    return decorator