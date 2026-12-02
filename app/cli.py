"""Консольный запуск трёх задач варианта 18."""
from itertools import islice
from .core import (
    benchmark, common_even_coins, note_lists, parse_int_list, rectangle_areas,
)


def main() -> None:
    print("Лабораторная работа №4 — вариант 18")
    print("\nЗадача 1. Первые 100 площадей прямоугольников:")
    print(list(islice(rectangle_areas(100), 100)))

    print("\nЗадача 2. Случайные списки нот (10x10):")
    for row in note_lists(rows=10, n=10, seed=42):
        print(row)

    print("\nЗадача 3. Общие чётные номиналы монет.")
    try:
        first = parse_int_list(input("Номиналы Саши: "))
        second = parse_int_list(input("Номиналы Гали: "))
        print("Результат:", common_even_coins(first, second))
    except ValueError as error:
        print("Ошибка ввода:", error)

    choice = input("\nЗапустить сравнение производительности? [д/н]: ").strip().lower()
    if choice in {"д", "да", "y", "yes"}:
        try:
            result = benchmark()
            print("\nСравнение генераторов:")
            for key, value in result.items():
                print(f"{key}: {value}")
        except (ValueError, OSError) as error:
            print("Не удалось выполнить benchmark:", error)


if __name__ == "__main__":
    main()
