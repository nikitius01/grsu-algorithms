"""Минимальное количество белых ладей и слонов на шахматной доске.

ЛОГИКА АЛГОРИТМА

1. Занятые клетки (-1) считаем неподвижными препятствиями.
   На свободные клетки (0) можно ставить новые фигуры и ходить по ним.
   Черная фигура остается на выбранном поле до взятия.

2. Нужно найти отдельные области свободных клеток. Внутри одной области
   фигура может добраться из любой клетки в любую другую за несколько
   ходов. Между разными областями пройти невозможно.

3. Нумеруем свободные клетки и создаем таблицу reachable.
   reachable[i][j] = True означает, что из клетки i можно попасть в j.
   Сначала отмечаем переходы только между соседними свободными клетками:
   для ладьи — вверх, вниз, влево и вправо, для слона — по диагоналям.
   Длинный ход можно разбить на короткие: количество ходов не ограничено.

4. Постепенно находим остальные пути по простому правилу:
   если из А можно попасть в К, а из К — в Б, то из А можно попасть в Б.
   Перебираем каждую клетку К как возможную промежуточную и сохраняем
   найденные пути в таблице. К обозначает клетку, а не количество ходов.
   Это алгоритм Флойда — Уоршелла.

   Динамическое программирование здесь в том, что мы запоминаем найденные
   ответы и используем их для получения новых: из двух известных путей
   получаем путь через промежуточную клетку.

5. После заполнения таблицы считаем отдельные области. Берем еще
   не учтенную клетку, увеличиваем счетчик областей и отмечаем все клетки,
   до которых из нее можно добраться. Повторяем, пока не учтем все клетки.

6. Количество областей — минимальное количество фигур.
   В каждой области нужна хотя бы одна фигура: из другой области
   добраться туда невозможно. Одной достаточно, потому что она сможет
   добраться до любой клетки своей области. Фигуры из разных областей
   не мешают друг другу.

Расчет выполняем дважды: отдельно для ладей и отдельно для слонов.
Пример: на пустой доске нужна 1 ладья и 2 слона, потому что слоны
перемещаются каждый по клеткам своего цвета.

ЗАПУСК
python3 solution.py — показать и проверить все готовые тестовые примеры.
python3 solution.py --manual — ввести свою доску: 8 строк по 8 чисел.
В каждом примере выводятся доска, ожидаемый ответ и результат программы.

Формула динамики: D[k][i][j] — можно ли пройти из i в j, используя
промежуточные клетки только с номерами меньше k.
База: D[0][i][j] истинно для i == j и соседних свободных клеток.
Переход: D[k + 1][i][j] = D[k][i][j] or (D[k][i][k] and D[k][k][j]).
В программе слои хранятся в одной таблице, цикл по k идет первым.
Для F свободных клеток время O(F ** 3), память O(F ** 2), F <= 64.
"""

import argparse
import sys
from collections.abc import Sequence


BOARD_SIZE = 8
ROOK_DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))
BISHOP_DIRECTIONS = ((-1, -1), (-1, 1), (1, -1), (1, 1))


def minimum_pieces(
    board: Sequence[Sequence[int]],
    directions: Sequence[tuple[int, int]],
) -> int:
    """Вычислить число компонент для заданных направлений движения."""
    cells = [
        (row, col)
        for row in range(BOARD_SIZE)
        for col in range(BOARD_SIZE)
        if board[row][col] == 0
    ]
    indices = {cell: index for index, cell in enumerate(cells)}
    count = len(cells)
    reachable = [[False] * count for _ in range(count)]

    # Базовый слой: оставаться на месте или перейти на соседнее поле.
    for i, (row, col) in enumerate(cells):
        reachable[i][i] = True
        for dr, dc in directions:
            j = indices.get((row + dr, col + dc))
            if j is not None:
                reachable[i][j] = True

    # Динамика: разрешаем очередную промежуточную вершину k.
    for k in range(count):
        for i in range(count):
            if reachable[i][k]:
                for j in range(count):
                    reachable[i][j] = reachable[i][j] or reachable[k][j]

    # Каждая еще не учтенная вершина представляет новую компоненту.
    covered = [False] * count
    answer = 0
    for i in range(count):
        if not covered[i]:
            answer += 1
            for j in range(count):
                if reachable[i][j]:
                    covered[j] = True

    return answer


def solve(board: Sequence[Sequence[int]]) -> tuple[int, int]:
    """Вернуть минимальное число ладей и минимальное число слонов."""
    if len(board) != BOARD_SIZE or any(
        len(row) != BOARD_SIZE for row in board
    ):
        raise ValueError("Доска должна содержать 8 строк по 8 чисел.")
    if any(cell not in (-1, 0) for row in board for cell in row):
        raise ValueError("Допустимы только -1 (занято) и 0 (свободно).")

    rooks = minimum_pieces(board, ROOK_DIRECTIONS)
    bishops = minimum_pieces(board, BISHOP_DIRECTIONS)
    return rooks, bishops


def test_examples() -> list[tuple[str, list[list[int]], tuple[int, int]]]:
    """Готовые доски и ожидаемые ответы (количество ладей, слонов)."""
    single = [[-1] * BOARD_SIZE for _ in range(BOARD_SIZE)]
    single[3][3] = 0

    adjacent = [row[:] for row in single]
    adjacent[3][4] = 0

    diagonal_pair = [row[:] for row in single]
    diagonal_pair[4][4] = 0

    return [
        (
            "Пустая доска",
            [[0] * BOARD_SIZE for _ in range(BOARD_SIZE)],
            (1, 2),
        ),
        (
            "Все клетки заняты",
            [[-1] * BOARD_SIZE for _ in range(BOARD_SIZE)],
            (0, 0),
        ),
        ("Одна свободная клетка", single, (1, 1)),
        ("Две свободные клетки рядом по горизонтали", adjacent, (1, 2)),
        ("Две свободные клетки рядом по диагонали", diagonal_pair, (2, 1)),
        (
            "Доска разделена занятым столбцом на две части",
            [
                [-1 if col == 3 else 0 for col in range(BOARD_SIZE)]
                for _ in range(BOARD_SIZE)
            ],
            (2, 4),
        ),
        (
            "Свободна только главная диагональ",
            [
                [0 if row == col else -1 for col in range(BOARD_SIZE)]
                for row in range(BOARD_SIZE)
            ],
            (8, 1),
        ),
        (
            "Свободны только клетки одного цвета",
            [
                [0 if (row + col) % 2 == 0 else -1 for col in range(BOARD_SIZE)]
                for row in range(BOARD_SIZE)
            ],
            (32, 1),
        ),
    ]


def run_examples() -> None:
    """Запустить все шаблоны, показать доски и сверить ответы."""
    examples = test_examples()
    passed = 0
    print("Готовые тестовые примеры. 0 — свободно, -1 — занято.")
    for number, (name, board, expected) in enumerate(examples, start=1):
        print(f"\nПример {number}. {name}")
        for row in board:
            print(" ".join(f"{cell:2}" for cell in row))

        rooks, bishops = solve(board)
        print(f"Ожидается: ладей — {expected[0]}, слонов — {expected[1]}.")
        print(f"Получено:  ладей — {rooks}, слонов — {bishops}.")
        if (rooks, bishops) == expected:
            passed += 1
            print("Результат: верно.")
        else:
            print("Результат: ошибка, ответ не совпал с ожидаемым.")

    print(f"\nПройдено примеров: {passed} из {len(examples)}.")
    if passed != len(examples):
        sys.exit(1)


def manual_input() -> None:
    """Прочитать доску из стандартного ввода и вывести оба ответа."""
    try:
        if sys.stdin.isatty():
            print("Введите 8 строк по 8 чисел через пробел.")
            print("0 — свободная клетка, -1 — занятая клетка.")
            tokens = []
            for row in range(BOARD_SIZE):
                print(f"Строка {row + 1}: ", end="", flush=True)
                line = sys.stdin.readline()
                if not line:
                    raise ValueError("Ввод завершен раньше, чем введены все 8 строк.")
                row_tokens = line.split()
                if len(row_tokens) != BOARD_SIZE:
                    raise ValueError(f"В строке {row + 1} должно быть 8 чисел.")
                tokens.extend(row_tokens)
        else:
            # При чтении из файла подсказки не нужны.
            tokens = sys.stdin.read().split()
        if len(tokens) != BOARD_SIZE * BOARD_SIZE:
            raise ValueError("Введите 64 числа: 8 строк по 8 чисел.")
        try:
            values = [int(token) for token in tokens]
        except ValueError:
            raise ValueError("Все поля должны быть целыми числами -1 или 0.") from None
        board = [
            values[start : start + BOARD_SIZE]
            for start in range(0, len(values), BOARD_SIZE)
        ]
        rooks, bishops = solve(board)
    except ValueError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        sys.exit(1)

    print(f"Минимальное количество ладей: {rooks}")
    print(f"Минимальное количество слонов: {bishops}")


def main() -> None:
    """Выбрать готовые тесты или ручной ввод доски."""
    parser = argparse.ArgumentParser(
        description="Расчет минимального количества ладей и слонов."
    )
    parser.add_argument(
        "--manual", action="store_true", help="ввести свою доску вместо готовых примеров"
    )
    args = parser.parse_args()
    if args.manual:
        manual_input()
    else:
        run_examples()


if __name__ == "__main__":
    main()
