"""Головоломка «Судоку» — графическое приложение на Tkinter.

Первая версия: окно приложения и отрисовка игрового поля 9x9
с примером головоломки. Логика игры будет добавлена позже.
"""

import tkinter as tk

SIZE = 9
BOX_SIZE = 3

# Пример головоломки (0 — пустая клетка)
SAMPLE_PUZZLE = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9],
]


def main():
    root = tk.Tk()
    root.title("Судоку")
    root.geometry("540x600")

    board_frame = tk.Frame(root, bg="#333333", padx=2, pady=2)
    board_frame.pack(pady=10)

    # Поле собирается из девяти квадратов 3x3 с тёмной окантовкой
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
                        font=("Arial", 16), bd=0, highlightthickness=0,
                    )
                    cell.grid(row=r, column=c, padx=1, pady=1, ipady=6)
                    value = SAMPLE_PUZZLE[row][col]
                    if value:
                        cell.insert(0, str(value))
                        cell.config(font=("Arial", 16, "bold"))

    root.mainloop()


if __name__ == "__main__":
    main()
