"""Графический интерфейс PySide6."""
from __future__ import annotations

import sys
from itertools import islice
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QTabWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QSpinBox, QTextEdit, QMessageBox,
)
from .core import (
    benchmark, common_even_coins, note_lists, parse_int_list, rectangle_areas,
    parallel_rectangle_areas,
)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Лабораторная работа №4 — вариант 18")
        self.resize(850, 620)
        tabs = QTabWidget()
        tabs.addTab(self._task1(), "1. Площади")
        tabs.addTab(self._task2(), "2. Ноты")
        tabs.addTab(self._task3(), "3. Монеты")
        tabs.addTab(self._benchmark_tab(), "Well-done: скорость")
        self.setCentralWidget(tabs)

    @staticmethod
    def _output() -> QTextEdit:
        output = QTextEdit()
        output.setReadOnly(True)
        return output

    def _task1(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel(
            "Генератор площадей: длина 200–10 000, ширина 500–100 000. "
            "Генерируются случайные целочисленные размеры."
        ))
        row = QHBoxLayout()
        row.addWidget(QLabel("Количество:"))
        count = QSpinBox()
        count.setRange(1, 1_000_000)
        count.setValue(100)
        row.addWidget(count)
        button = QPushButton("Сгенерировать")
        row.addWidget(button)
        layout.addLayout(row)
        output = self._output()
        layout.addWidget(output)

        def run() -> None:
            try:
                values = list(islice(rectangle_areas(count.value()), count.value()))
                output.setPlainText(
                    f"Первые {len(values)} значений:\n" +
                    "\n".join(f"{i + 1:>3}. {value}" for i, value in enumerate(values))
                )
            except (ValueError, OSError) as error:
                QMessageBox.warning(self, "Ошибка", str(error))
        button.clicked.connect(run)
        return page

    def _task2(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel("Двумерная коллекция 10×10 случайных нот."))
        button = QPushButton("Сформировать коллекцию")
        output = self._output()
        layout.addWidget(button)
        layout.addWidget(output)

        def run() -> None:
            rows = list(note_lists(rows=10, n=10))
            output.setPlainText("\n".join(" | ".join(row) for row in rows))
        button.clicked.connect(run)
        return page

    def _task3(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel("Введите номиналы каждого коллекционера через пробел."))
        first = QLineEdit()
        first.setPlaceholderText("Например: 1 2 5 10 10 25")
        second = QLineEdit()
        second.setPlaceholderText("Например: 2 10 20 25")
        layout.addWidget(QLabel("Список Саши:"))
        layout.addWidget(first)
        layout.addWidget(QLabel("Список Гали:"))
        layout.addWidget(second)
        button = QPushButton("Найти общие чётные номиналы")
        layout.addWidget(button)
        output = self._output()
        layout.addWidget(output)

        def run() -> None:
            try:
                result = common_even_coins(
                    parse_int_list(first.text()), parse_int_list(second.text())
                )
                output.setPlainText(f"Общие чётные номиналы: {result}")
            except ValueError as error:
                QMessageBox.warning(self, "Некорректный ввод", str(error))
        button.clicked.connect(run)
        return page

    def _benchmark_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel(
            "Сравнение последовательного и многопроцессного вычисления площадей. "
            "Оба режима получают одинаковые входные данные."
        ))
        row = QHBoxLayout()
        row.addWidget(QLabel("Количество прямоугольников:"))
        count = QSpinBox()
        count.setRange(1_000, 2_000_000)
        count.setSingleStep(50_000)
        count.setValue(300_000)
        row.addWidget(count)
        button = QPushButton("Запустить измерение")
        row.addWidget(button)
        layout.addLayout(row)
        output = self._output()
        layout.addWidget(output)

        def run() -> None:
            button.setEnabled(False)
            QApplication.processEvents()
            try:
                result = benchmark(count=count.value())
                output.setPlainText(
                    f"Количество задач: {result['count']}\n"
                    f"Последовательно: {result['sequential_seconds']:.4f} с\n"
                    f"Параллельно: {result['parallel_seconds']:.4f} с\n"
                    f"Ускорение: {result['speedup']:.3f}x\n"
                    f"Параллельная версия быстрее: {'да' if result['faster'] else 'нет'}\n"
                    f"Результаты совпадают: {'да' if result['results_match'] else 'нет'}\n\n"
                    "Примечание: при небольшом объёме данных накладные расходы "
                    "межпроцессного обмена могут сделать параллельный запуск медленнее."
                )
            except (ValueError, OSError) as error:
                QMessageBox.warning(self, "Ошибка измерения", str(error))
            finally:
                button.setEnabled(True)
        button.clicked.connect(run)
        return page


def main() -> None:
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
