"""Логика лабораторной работы №4, вариант 18."""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from itertools import islice
from random import Random
import time
from typing import Iterable, Iterator, Sequence

NOTES = ("до", "ре", "ми", "фа", "соль", "ля", "си")


def rectangle_dimensions(count: int, seed: int = 42) -> Iterator[tuple[int, int]]:
    """Выдаёт count пар (длина, ширина) в заданных условием диапазонах."""
    if not isinstance(count, int) or isinstance(count, bool) or count < 0:
        raise ValueError("Количество прямоугольников должно быть целым числом >= 0.")
    rng = Random(seed)
    for _ in range(count):
        yield rng.randint(200, 10_000), rng.randint(500, 100_000)


def rectangle_areas(count: int, seed: int = 42) -> Iterator[int]:
    """Задача 1: генератор площадей случайных прямоугольников."""
    for length, width in rectangle_dimensions(count, seed):
        yield length * width


def _calculate_area(pair: tuple[int, int]) -> int:
    """Функция верхнего уровня нужна для сериализации в multiprocessing."""
    length, width = pair
    return length * width


def parallel_rectangle_areas(
    count: int,
    seed: int = 42,
    workers: int | None = None,
    chunksize: int = 2_000,
) -> Iterator[int]:
    """Многопроцессный генератор площадей; результаты идут в исходном порядке.

    Входные размеры генерируются детерминированно, а вычисления площади
    распределяются между процессами. Результаты не накапливаются целиком.
    """
    if not isinstance(count, int) or isinstance(count, bool) or count < 0:
        raise ValueError("Количество прямоугольников должно быть целым числом >= 0.")
    if chunksize < 1:
        raise ValueError("Размер блока должен быть положительным.")
    with ProcessPoolExecutor(max_workers=workers) as executor:
        yield from executor.map(
            _calculate_area,
            rectangle_dimensions(count, seed),
            chunksize=chunksize,
        )


def note_lists(
    rows: int,
    n: int,
    seed: int | None = None,
) -> Iterator[list[str]]:
    """Задача 2: генератор списков случайных нот."""
    if not isinstance(rows, int) or isinstance(rows, bool) or rows < 0:
        raise ValueError("Количество строк должно быть целым числом >= 0.")
    if not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise ValueError("Длина списка должна быть целым числом >= 0.")
    rng = Random(seed)
    for _ in range(rows):
        yield [rng.choice(NOTES) for _ in range(n)]


def common_even_coins(first: Sequence[int], second: Sequence[int]) -> list[int]:
    """Задача 3: общие для двух коллекций номиналы, оставляя только чётные."""
    common = set(first).intersection(second)
    return sorted(filter(lambda value: value % 2 == 0, common))


def parse_int_list(raw: str) -> list[int]:
    """Разбирает строку целых чисел с понятной ошибкой ввода."""
    if not raw.strip():
        raise ValueError("Введите хотя бы одно целое число.")
    try:
        return [int(token) for token in raw.split()]
    except ValueError as exc:
        raise ValueError("Допустимы только целые числа, разделённые пробелами.") from exc


def benchmark(
    count: int = 300_000,
    workers: int | None = None,
    chunksize: int = 5_000,
) -> dict[str, float | int | bool]:
    """Сравнивает последовательную и многопроцессную обработку одинаковых данных."""
    if not isinstance(count, int) or isinstance(count, bool) or count < 1:
        raise ValueError("Для теста производительности count должен быть >= 1.")
    if chunksize < 1:
        raise ValueError("Размер блока должен быть положительным.")

    # Подготовка одинаковых входных данных не входит во время вычислений.
    pairs = list(rectangle_dimensions(count, seed=2026))

    started = time.perf_counter()
    sequential = list(rectangle_areas(count, seed=2026))
    sequential_seconds = time.perf_counter() - started

    started = time.perf_counter()
    with ProcessPoolExecutor(max_workers=workers) as executor:
        parallel = list(executor.map(_calculate_area, pairs, chunksize=chunksize))
    parallel_seconds = time.perf_counter() - started

    speedup = sequential_seconds / parallel_seconds if parallel_seconds else 0.0
    return {
        "count": count,
        "sequential_seconds": sequential_seconds,
        "parallel_seconds": parallel_seconds,
        "speedup": speedup,
        "faster": parallel_seconds < sequential_seconds,
        "results_match": sequential == parallel,
    }


def first_values(values: Iterable[int], amount: int = 100) -> list[int]:
    """Вспомогательная функция для получения первых amount элементов."""
    if amount < 0:
        raise ValueError("Количество элементов не может быть отрицательным.")
    return list(islice(values, amount))
