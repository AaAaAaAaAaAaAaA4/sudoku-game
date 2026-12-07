"""Логика головоломки «Судоку»: генерация, проверка и решение.

Модуль не зависит от графического интерфейса и содержит только
«чистую» логику игры: создание полного решения, удаление клеток
по уровню сложности и проверку введённых чисел.
"""

import random

SIZE = 9       # размер игрового поля (9x9)
BOX_SIZE = 3   # размер малого квадрата (3x3)
EMPTY = 0      # обозначение пустой клетки

# Количество открытых клеток (подсказок) для каждого уровня сложности
CLUES_BY_DIFFICULTY = {
    "Лёгкая": 40,
    "Средняя": 32,
    "Сложная": 26,
}


def is_valid(board, row, col, num):
    """Проверяет, можно ли поставить число num в клетку (row, col).

    Число не должно повторяться в строке, столбце и квадрате 3x3.
    """
    if num in board[row]:
        return False
    if num in (board[r][col] for r in range(SIZE)):
        return False
    box_row = row // BOX_SIZE * BOX_SIZE
    box_col = col // BOX_SIZE * BOX_SIZE
    for r in range(box_row, box_row + BOX_SIZE):
        for c in range(box_col, box_col + BOX_SIZE):
            if board[r][c] == num:
                return False
    return True


def find_empty(board):
    """Возвращает координаты (row, col) первой пустой клетки или None."""
    for r in range(SIZE):
        for c in range(SIZE):
            if board[r][c] == EMPTY:
                return r, c
    return None


def solve(board):
    """Решает судоку методом поиска с возвратом (backtracking).

    Изменяет переданное поле. Возвращает True, если решение найдено.
    """
    empty = find_empty(board)
    if empty is None:
        return True  # пустых клеток нет — судоку решено
    row, col = empty
    for num in range(1, SIZE + 1):
        if is_valid(board, row, col, num):
            board[row][col] = num
            if solve(board):
                return True
            board[row][col] = EMPTY  # откат при тупике
    return False


def generate_solution():
    """Генерирует полное корректное решение судоку со случайным порядком чисел."""
    board = [[EMPTY] * SIZE for _ in range(SIZE)]
    _fill_board(board)
    return board


def _fill_board(board):
    """Рекурсивно заполняет поле случайными допустимыми числами."""
    empty = find_empty(board)
    if empty is None:
        return True
    row, col = empty
    numbers = list(range(1, SIZE + 1))
    random.shuffle(numbers)  # случайный порядок — разные партии
    for num in numbers:
        if is_valid(board, row, col, num):
            board[row][col] = num
            if _fill_board(board):
                return True
            board[row][col] = EMPTY
    return False


def generate_puzzle(difficulty="Средняя"):
    """Создаёт головоломку заданной сложности.

    Возвращает кортеж (головоломка, решение). В головоломке часть
    клеток заменена на EMPTY — их предстоит заполнить игроку.
    """
    if difficulty not in CLUES_BY_DIFFICULTY:
        raise ValueError(f"Неизвестный уровень сложности: {difficulty}")
    solution = generate_solution()
    puzzle = [row[:] for row in solution]
    cells_to_remove = SIZE * SIZE - CLUES_BY_DIFFICULTY[difficulty]
    positions = [(r, c) for r in range(SIZE) for c in range(SIZE)]
    random.shuffle(positions)
    for r, c in positions[:cells_to_remove]:
        puzzle[r][c] = EMPTY
    return puzzle, solution


def count_errors(board, solution):
    """Возвращает список координат клеток с неверными числами."""
    errors = []
    for r in range(SIZE):
        for c in range(SIZE):
            if board[r][c] != EMPTY and board[r][c] != solution[r][c]:
                errors.append((r, c))
    return errors


def is_complete(board, solution):
    """Проверяет, что поле заполнено полностью и совпадает с решением."""
    return all(
        board[r][c] == solution[r][c]
        for r in range(SIZE)
        for c in range(SIZE)
    )
