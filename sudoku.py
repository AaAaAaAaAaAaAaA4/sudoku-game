"""Головоломка «Судоку» — графическое приложение на Tkinter.

Версия с игровой логикой: головоломка генерируется, игрок может
вводить числа с клавиатуры и проверять решение.
"""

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

COLOR_BG = "#fafafa"
COLOR_GIVEN = "#202020"
COLOR_USER = "#1a5fb4"
COLOR_ERROR = "#cc0000"
COLOR_SELECTED = "#bbdefb"
COLOR_PEER = "#e3f2fd"

FONT_GIVEN = ("Arial", 16, "bold")
FONT_USER = ("Arial", 16)


class SudokuApp:
    """Главное окно игры «Судоку»."""

    def __init__(self, root):
        self.root = root
        self.root.title("Судоку")
        self.root.geometry("540x600")

        self.cells = []
        self.given = []
        self.puzzle = []
        self.solution = []
        self.selected = None

        self._build_toolbar()
        self._build_grid()
        self.new_game()

    def _build_toolbar(self):
        toolbar = tk.Frame(self.root, pady=6)
        toolbar.pack()
        tk.Button(toolbar, text="Новая игра", width=11,
                  command=self.new_game).pack(side=tk.LEFT, padx=4)
        tk.Button(toolbar, text="Проверить", width=11,
                  command=self.check_solution).pack(side=tk.LEFT, padx=4)

    def _build_grid(self):
        """Создаёт сетку 9x9 из полей ввода, разбитую на квадраты 3x3."""
        board_frame = tk.Frame(self.root, bg="#333333", padx=2, pady=2)
        board_frame.pack(pady=4)
        self.cells = [[None] * SIZE for _ in range(SIZE)]

        for box_row in range(BOX_SIZE):
            for box_col in range(BOX_SIZE):
                block = tk.Frame(board_frame, bg="#333333", padx=1, pady=1)
                block.grid(row=box_row, column=box_col, padx=1, pady=1)
                for r in range(BOX_SIZE):
                    for c in range(BOX_SIZE):
                        row = box_row * BOX_SIZE + r
                        col = box_col * BOX_SIZE + c
                        cell = tk.Entry(
                            block, width=2, justify="center",
                            font=FONT_USER, bd=0, highlightthickness=0,
                            readonlybackground=COLOR_BG,
                        )
                        cell.grid(row=r, column=c, padx=1, pady=1, ipady=6)
                        cell.bind("<Key>", self._make_key_handler(row, col))
                        cell.bind("<Button-1>",
                                  self._make_select_handler(row, col))
                        self.cells[row][col] = cell

    def new_game(self):
        """Начинает новую партию."""
        self.puzzle, self.solution = generate_puzzle("Средняя")
        self.given = [
            [self.puzzle[r][c] != EMPTY for c in range(SIZE)]
            for r in range(SIZE)
        ]
        self.selected = None
        self._render_board()

    def check_solution(self):
        """Проверяет введённые числа и подсвечивает ошибки."""
        board = self._current_board()
        errors = count_errors(board, self.solution)
        self._render_board()
        for r, c in errors:
            if not self.given[r][c]:
                self.cells[r][c].config(fg=COLOR_ERROR)
        if errors:
            messagebox.showwarning(
                "Проверка", f"Найдено ошибок: {len(errors)}.")
        elif is_complete(board, self.solution):
            messagebox.showinfo("Победа!", "Поздравляем! Судоку решено.")
        else:
            messagebox.showinfo("Проверка", "Ошибок нет.")

    def _make_key_handler(self, row, col):
        def handler(event):
            if self.given[row][col]:
                return "break"
            if event.char.isdigit() and event.char != "0":
                self._set_cell(row, col, int(event.char))
            elif event.keysym in ("BackSpace", "Delete"):
                self._set_cell(row, col, EMPTY)
            return "break"

        return handler

    def _make_select_handler(self, row, col):
        def handler(_event):
            self.selected = (row, col)
            self._highlight()

        return handler

    def _set_cell(self, row, col, value):
        cell = self.cells[row][col]
        cell.config(state=tk.NORMAL)
        cell.delete(0, tk.END)
        if value != EMPTY:
            cell.insert(0, str(value))
            cell.config(fg=COLOR_USER)
        self._highlight()
        if is_complete(self._current_board(), self.solution):
            messagebox.showinfo("Победа!", "Поздравляем! Судоку решено.")

    def _current_board(self):
        board = [[EMPTY] * SIZE for _ in range(SIZE)]
        for r in range(SIZE):
            for c in range(SIZE):
                text = self.cells[r][c].get()
                board[r][c] = int(text) if text else EMPTY
        return board

    def _render_board(self):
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
        for r in range(SIZE):
            for c in range(SIZE):
                if (r == row or c == col
                        or (box_row <= r < box_row + BOX_SIZE
                            and box_col <= c < box_col + BOX_SIZE)):
                    self.cells[r][c].config(bg=COLOR_PEER)
        self.cells[row][col].config(bg=COLOR_SELECTED)


def main():
    root = tk.Tk()
    SudokuApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
