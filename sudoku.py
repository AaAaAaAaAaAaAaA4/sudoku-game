"""Головоломка «Судоку» — приложение с графическим интерфейсом на Tkinter.

Лабораторная работа № 3 «Приложения с графическим интерфейсом».

Игра генерирует судоку трёх уровней сложности, позволяет вводить числа
с клавиатуры, проверять решение, получать подсказки и менять размер
окна через меню настроек.
"""

import random
import tkinter as tk
from tkinter import messagebox

from sudoku_logic import (
    BOX_SIZE,
    EMPTY,
    SIZE,
    count_errors,
    generate_puzzle,
    is_complete,
)

# --- Цветовая схема --------------------------------------------------------
COLOR_BG = "#fafafa"        # фон обычной клетки
COLOR_GIVEN = "#202020"     # цифры, заданные головоломкой
COLOR_USER = "#1a5fb4"      # цифры, введённые игроком
COLOR_ERROR = "#cc0000"     # ошибочные цифры
COLOR_HINT = "#2e7d32"      # цифры, поставленные подсказкой
COLOR_SELECTED = "#bbdefb"  # выбранная клетка
COLOR_PEER = "#e3f2fd"      # строка/столбец/квадрат выбранной клетки
COLOR_SAME = "#90caf9"      # клетки с таким же числом

# --- Доступные размеры окна -------------------------------------------------
WINDOW_SIZES = {
    "Маленький (540x600)": "540x600",
    "Средний (630x700)": "630x700",
    "Большой (720x800)": "720x800",
}

FONT_GIVEN = ("Arial", 16, "bold")
FONT_USER = ("Arial", 16)


class SudokuApp:
    """Главное окно игры «Судоку»."""

    def __init__(self, root):
        """Создаёт окно, меню, игровое поле и запускает новую игру."""
        self.root = root
        self.root.title("Судоку")

        self.difficulty = tk.StringVar(value="Средняя")
        self.window_size = tk.StringVar(value="Средний (630x700)")

        self.cells = []       # двумерный список виджетов Entry
        self.given = []       # флаги «клетка задана головоломкой»
        self.hinted = []      # флаги «клетка заполнена подсказкой»
        self.puzzle = []      # текущая головоломка
        self.solution = []    # её полное решение
        self.selected = None  # координаты выбранной клетки
        self._seconds = 0     # время текущей партии в секундах
        self._timer_job = None

        self._build_menu()
        self._build_toolbar()
        self._build_grid()
        self._build_statusbar()

        # Перехват необработанных исключений: показываем окно с ошибкой,
        # но не завершаем программу
        self.root.report_callback_exception = self._on_unexpected_error

        self._apply_window_size()
        self.new_game()

    # ------------------------------------------------------------------ #
    # Построение интерфейса
    # ------------------------------------------------------------------ #
    def _build_menu(self):
        """Создаёт главное меню приложения."""
        menu_bar = tk.Menu(self.root)

        game_menu = tk.Menu(menu_bar, tearoff=0)
        game_menu.add_command(label="Новая игра", command=self.new_game)
        game_menu.add_separator()
        game_menu.add_command(label="Выход", command=self.root.destroy)
        menu_bar.add_cascade(label="Игра", menu=game_menu)

        difficulty_menu = tk.Menu(menu_bar, tearoff=0)
        for name in ("Лёгкая", "Средняя", "Сложная"):
            difficulty_menu.add_radiobutton(
                label=name, variable=self.difficulty, command=self.new_game
            )
        menu_bar.add_cascade(label="Сложность", menu=difficulty_menu)

        settings_menu = tk.Menu(menu_bar, tearoff=0)
        for name in WINDOW_SIZES:
            settings_menu.add_radiobutton(
                label=name,
                variable=self.window_size,
                command=self._apply_window_size,
            )
        menu_bar.add_cascade(label="Настройки", menu=settings_menu)

        help_menu = tk.Menu(menu_bar, tearoff=0)
        help_menu.add_command(label="О программе", command=self._show_about)
        menu_bar.add_cascade(label="Справка", menu=help_menu)

        self.root.config(menu=menu_bar)

    def _build_toolbar(self):
        """Создаёт панель кнопок под меню."""
        toolbar = tk.Frame(self.root, pady=6)
        toolbar.pack()
        buttons = (
            ("Новая игра", self.new_game),
            ("Проверить", self.check_solution),
            ("Подсказка", self.give_hint),
            ("Решить", self.show_solution),
        )
        for text, command in buttons:
            tk.Button(toolbar, text=text, width=11, command=command).pack(
                side=tk.LEFT, padx=4
            )

    def _build_grid(self):
        """Создаёт сетку 9x9 из полей ввода, разбитую на квадраты 3x3."""
        board_frame = tk.Frame(self.root, bg="#333333", padx=2, pady=2)
        board_frame.pack(pady=4)
        self.cells = [[None] * SIZE for _ in range(SIZE)]

        for box_row in range(BOX_SIZE):
            for box_col in range(BOX_SIZE):
                # каждый квадрат 3x3 — отдельная рамка с тёмной окантовкой
                block = tk.Frame(board_frame, bg="#333333", padx=1, pady=1)
                block.grid(row=box_row, column=box_col, padx=1, pady=1)
                for r in range(BOX_SIZE):
                    for c in range(BOX_SIZE):
                        row = box_row * BOX_SIZE + r
                        col = box_col * BOX_SIZE + c
                        cell = tk.Entry(
                            block,
                            width=2,
                            justify="center",
                            font=FONT_USER,
                            bd=0,
                            highlightthickness=0,
                            readonlybackground=COLOR_BG,
                        )
                        cell.grid(row=r, column=c, padx=1, pady=1, ipady=6)
                        cell.bind("<Key>", self._make_key_handler(row, col))
                        cell.bind(
                            "<Button-1>", self._make_select_handler(row, col)
                        )
                        cell.bind(
                            "<FocusIn>", self._make_select_handler(row, col)
                        )
                        self.cells[row][col] = cell

    def _build_statusbar(self):
        """Создаёт строку состояния с уровнем сложности и таймером."""
        status = tk.Frame(self.root, pady=4)
        status.pack(fill=tk.X, side=tk.BOTTOM)
        self.status_label = tk.Label(status, text="")
        self.status_label.pack(side=tk.LEFT, padx=10)
        self.timer_label = tk.Label(status, text="Время: 00:00")
        self.timer_label.pack(side=tk.RIGHT, padx=10)

    # ------------------------------------------------------------------ #
    # Игровой процесс
    # ------------------------------------------------------------------ #
    def new_game(self):
        """Начинает новую партию: генерирует головоломку и очищает поле."""
        try:
            self.puzzle, self.solution = generate_puzzle(self.difficulty.get())
        except Exception as exc:  # защита от сбоя генерации
            messagebox.showerror(
                "Ошибка", f"Не удалось создать головоломку:\n{exc}"
            )
            return
        self.given = [
            [self.puzzle[r][c] != EMPTY for c in range(SIZE)]
            for r in range(SIZE)
        ]
        self.hinted = [[False] * SIZE for _ in range(SIZE)]
        self.selected = None
        self._seconds = 0
        self._render_board()
        self._update_status()
        self._restart_timer()

    def check_solution(self):
        """Проверяет введённые числа и подсвечивает ошибки."""
        board = self._current_board()
        errors = count_errors(board, self.solution)
        self._render_board()  # сбросить прошлую подсветку ошибок
        for r, c in errors:
            if not self.given[r][c]:
                self.cells[r][c].config(fg=COLOR_ERROR)
        if errors:
            messagebox.showwarning(
                "Проверка", f"Найдено ошибок: {len(errors)}. "
                "Ошибочные клетки выделены красным."
            )
        elif is_complete(board, self.solution):
            self._stop_timer()
            messagebox.showinfo(
                "Победа!",
                f"Поздравляем! Судоку решено за "
                f"{self._format_time(self._seconds)}.",
            )
        else:
            messagebox.showinfo(
                "Проверка", "Ошибок нет. Продолжайте заполнять поле!"
            )

    def give_hint(self):
        """Заполняет одну случайную пустую клетку правильным числом."""
        board = self._current_board()
        empty_cells = [
            (r, c)
            for r in range(SIZE)
            for c in range(SIZE)
            if board[r][c] == EMPTY
        ]
        if not empty_cells:
            messagebox.showinfo("Подсказка", "Пустых клеток не осталось.")
            return
        row, col = random.choice(empty_cells)
        self.hinted[row][col] = True
        self._set_cell(row, col, self.solution[row][col], color=COLOR_HINT)

    def show_solution(self):
        """Показывает полное решение текущей головоломки."""
        if not messagebox.askyesno(
            "Решение", "Показать полное решение? Партия будет завершена."
        ):
            return
        for r in range(SIZE):
            for c in range(SIZE):
                if not self.given[r][c]:
                    self._set_cell(r, c, self.solution[r][c])
        self._stop_timer()

    # ------------------------------------------------------------------ #
    # Обработка ввода
    # ------------------------------------------------------------------ #
    def _make_key_handler(self, row, col):
        """Возвращает обработчик нажатий клавиш для клетки (row, col)."""

        def handler(event):
            try:
                if self.given[row][col]:
                    return "break"  # заданные клетки изменять нельзя
                if event.char.isdigit() and event.char != "0":
                    self._set_cell(row, col, int(event.char))
                elif event.keysym in ("BackSpace", "Delete"):
                    self._set_cell(row, col, EMPTY)
                return "break"  # блокируем стандартный ввод символов
            except Exception as exc:  # ошибка ввода не должна ронять игру
                self._on_unexpected_error(type(exc), exc, None)
                return "break"

        return handler

    def _make_select_handler(self, row, col):
        """Возвращает обработчик выбора клетки (клик или фокус)."""

        def handler(_event):
            self.selected = (row, col)
            self._highlight()

        return handler

    def _set_cell(self, row, col, value, color=COLOR_USER):
        """Записывает число в клетку и обновляет её оформление."""
        cell = self.cells[row][col]
        cell.config(state=tk.NORMAL)
        cell.delete(0, tk.END)
        if value != EMPTY:
            cell.insert(0, str(value))
            if self.hinted[row][col]:
                color = COLOR_HINT
            cell.config(fg=color)
        if not self.given[row][col]:
            cell.config(state=tk.NORMAL)
        self._highlight()
        # победа проверяется автоматически после каждого хода
        board = self._current_board()
        if is_complete(board, self.solution):
            self._stop_timer()
            messagebox.showinfo(
                "Победа!",
                f"Поздравляем! Судоку решено за "
                f"{self._format_time(self._seconds)}.",
            )

    def _current_board(self):
        """Считывает текущее содержимое поля в двумерный список чисел."""
        board = [[EMPTY] * SIZE for _ in range(SIZE)]
        for r in range(SIZE):
            for c in range(SIZE):
                text = self.cells[r][c].get()
                board[r][c] = int(text) if text else EMPTY
        return board

    # ------------------------------------------------------------------ #
    # Оформление поля
    # ------------------------------------------------------------------ #
    def _render_board(self):
        """Перерисовывает поле по данным текущей головоломки."""
        for r in range(SIZE):
            for c in range(SIZE):
                cell = self.cells[r][c]
                cell.config(state=tk.NORMAL, bg=COLOR_BG)
                cell.delete(0, tk.END)
                value = self.puzzle[r][c]
                if value != EMPTY:
                    cell.insert(0, str(value))
                    cell.config(font=FONT_GIVEN, fg=COLOR_GIVEN)
                    cell.config(state="readonly")
                else:
                    cell.config(font=FONT_USER, fg=COLOR_USER)
        self._highlight()

    def _highlight(self):
        """Подсвечивает выбранную клетку, её строку, столбец и квадрат."""
        for r in range(SIZE):
            for c in range(SIZE):
                self.cells[r][c].config(bg=COLOR_BG)
        if self.selected is None:
            return
        row, col = self.selected
        box_row = row // BOX_SIZE * BOX_SIZE
        box_col = col // BOX_SIZE * BOX_SIZE
        board = self._current_board()
        selected_value = board[row][col]
        for r in range(SIZE):
            for c in range(SIZE):
                same_area = (
                    r == row
                    or c == col
                    or (box_row <= r < box_row + BOX_SIZE
                        and box_col <= c < box_col + BOX_SIZE)
                )
                if same_area:
                    self.cells[r][c].config(bg=COLOR_PEER)
                if (
                    selected_value != EMPTY
                    and board[r][c] == selected_value
                ):
                    self.cells[r][c].config(bg=COLOR_SAME)
        self.cells[row][col].config(bg=COLOR_SELECTED)

    # ------------------------------------------------------------------ #
    # Настройки и служебные методы
    # ------------------------------------------------------------------ #
    def _apply_window_size(self):
        """Применяет выбранный в меню размер окна."""
        size = WINDOW_SIZES.get(self.window_size.get())
        if size:
            self.root.geometry(size)

    def _update_status(self):
        """Обновляет строку состояния."""
        self.status_label.config(
            text=f"Сложность: {self.difficulty.get()}"
        )

    def _restart_timer(self):
        """Перезапускает таймер партии."""
        self._stop_timer()
        self._tick()

    def _stop_timer(self):
        """Останавливает таймер."""
        if self._timer_job is not None:
            self.root.after_cancel(self._timer_job)
            self._timer_job = None

    def _tick(self):
        """Обновляет таймер раз в секунду."""
        self.timer_label.config(
            text=f"Время: {self._format_time(self._seconds)}"
        )
        self._seconds += 1
        self._timer_job = self.root.after(1000, self._tick)

    @staticmethod
    def _format_time(seconds):
        """Форматирует секунды в вид «мм:сс»."""
        return f"{seconds // 60:02d}:{seconds % 60:02d}"

    def _show_about(self):
        """Показывает окно «О программе»."""
        messagebox.showinfo(
            "О программе",
            "Головоломка «Судоку»\n\n"
            "Лабораторная работа № 3\n"
            "«Приложения с графическим интерфейсом»\n\n"
            "Python, библиотека Tkinter.",
        )

    def _on_unexpected_error(self, exc_type, exc, _tb):
        """Обрабатывает любые непредвиденные ошибки без выхода из игры."""
        messagebox.showerror(
            "Ошибка",
            f"Произошла непредвиденная ошибка:\n{exc}\n\n"
            "Можно продолжить игру.",
        )


def main():
    """Точка входа: создаёт окно и запускает главный цикл."""
    root = tk.Tk()
    SudokuApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
