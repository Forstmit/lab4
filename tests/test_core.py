import pytest
from app.core import (
    NOTES, benchmark, common_even_coins, note_lists, parallel_rectangle_areas,
    parse_int_list, rectangle_areas, rectangle_dimensions,
)


def test_rectangle_area_count_and_ranges():
    dimensions = list(rectangle_dimensions(100, seed=7))
    areas = list(rectangle_areas(100, seed=7))
    assert len(areas) == 100
    assert all(200 <= length <= 10_000 for length, _ in dimensions)
    assert all(500 <= width <= 100_000 for _, width in dimensions)
    assert areas == [length * width for length, width in dimensions]


def test_rectangle_generator_is_reproducible():
    assert list(rectangle_areas(20, seed=10)) == list(rectangle_areas(20, seed=10))


@pytest.mark.parametrize("count", [-1, 1.5, True])
def test_rectangle_invalid_count(count):
    with pytest.raises(ValueError):
        list(rectangle_areas(count))


def test_note_lists_shape_and_values():
    result = list(note_lists(rows=10, n=10, seed=1))
    assert len(result) == 10
    assert all(len(row) == 10 for row in result)
    assert all(note in NOTES for row in result for note in row)


def test_note_lists_reproducible():
    assert list(note_lists(3, 4, seed=9)) == list(note_lists(3, 4, seed=9))


def test_common_even_coins():
    assert common_even_coins([1, 2, 4, 4, 7, 10], [2, 3, 4, 8, 10]) == [2, 4, 10]


def test_common_even_coins_empty():
    assert common_even_coins([1, 3], [2, 4]) == []


def test_parse_int_list():
    assert parse_int_list("1 -2 30") == [1, -2, 30]


@pytest.mark.parametrize("raw", ["", "  ", "1 two 3"])
def test_parse_int_list_invalid(raw):
    with pytest.raises(ValueError):
        parse_int_list(raw)


def test_parallel_matches_sequential():
    assert list(parallel_rectangle_areas(100, seed=123, workers=2)) == list(
        rectangle_areas(100, seed=123)
    )


def test_benchmark_results_match():
    result = benchmark(count=2_000, workers=2, chunksize=100)
    assert result["results_match"] is True
    assert result["count"] == 2_000
