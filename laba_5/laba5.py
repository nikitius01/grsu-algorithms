"""Лабораторная № 5: представления графа, BFS и DFS. Номер в журнале: 29.

Запуск: python3 laba5.py
Другой файл: python3 laba5.py --file examples/adjacency_matrix.json
Без интерактивного ввода: python3 laba5.py --start 1
"""

import argparse
import json
from collections import deque
from pathlib import Path


NAMES = {
    1: "Матрица смежности",
    2: "Матрица инцидентности",
    3: "Список инцидентных рёбер (пары концов рёбер)",
    4: "Список смежных вершин",
}
CHAINS = {
    1: (1, 2, 3, 4),
    2: (3, 1, 4, 2),
    3: (2, 4, 1, 3),
    0: (4, 3, 2, 1),
}
EXAMPLES = {
    1: "adjacency_matrix.json",
    2: "incidence_matrix.json",
    3: "edge_list.json",
    4: "adjacency_list.json",
}


def adjacency_to_edges(matrix):
    """Верхняя половина матрицы: каждое неориентированное ребро один раз."""
    n = len(matrix)
    return [[u + 1, v + 1] for u in range(n)
            for v in range(u + 1, n) if matrix[u][v] == 1]


def edges_to_incidence(edges, n):
    """Строки — вершины, столбцы — рёбра; у каждого ребра две единицы."""
    matrix = [[0] * len(edges) for _ in range(n)]
    for column, (u, v) in enumerate(edges):
        matrix[u - 1][column] = 1
        matrix[v - 1][column] = 1
    return matrix


def adjacency_to_incidence(matrix, n):
    return edges_to_incidence(adjacency_to_edges(matrix), n)


def incidence_to_edges(matrix):
    edges = []
    for column in range(len(matrix[0])):
        ends = [row + 1 for row in range(len(matrix))
                if matrix[row][column] == 1]
        edges.append(ends)
    return edges


def edges_to_neighbors(edges, n):
    neighbors = [[] for _ in range(n)]
    for u, v in edges:
        # Граф неориентированный: добавляем связь в обе стороны.
        neighbors[u - 1].append(v)
        neighbors[v - 1].append(u)
    return [sorted(row) for row in neighbors]


def neighbors_to_edges(neighbors):
    return [[u, v] for u, row in enumerate(neighbors, start=1)
            for v in sorted(row) if u < v]


def edges_to_adjacency(edges, n):
    matrix = [[0] * n for _ in range(n)]
    for u, v in edges:
        matrix[u - 1][v - 1] = 1
        matrix[v - 1][u - 1] = 1
    return matrix


def neighbors_to_adjacency(neighbors, n):
    matrix = [[0] * n for _ in range(n)]
    for u, row in enumerate(neighbors):
        for v in row:
            matrix[u][v - 1] = 1
    return matrix


def adjacency_to_neighbors(matrix):
    return [[v + 1 for v, value in enumerate(row) if value == 1]
            for row in matrix]


def original_neighbors(kind, data, n):
    """Получить соседей именно из исходных данных для части II."""
    if kind == 1:
        return adjacency_to_neighbors(data)
    if kind == 2:
        return edges_to_neighbors(incidence_to_edges(data), n)
    if kind == 3:
        return edges_to_neighbors(data, n)
    return [sorted(row) for row in data]


def convert(source, target, data, n):
    """Выполнить очередной переход выбранной цепочки."""
    if (source, target) == (1, 2):
        return adjacency_to_incidence(data, n)
    if (source, target) == (2, 3):
        return incidence_to_edges(data)
    if (source, target) == (3, 4):
        return edges_to_neighbors(data, n)
    if (source, target) == (3, 1):
        return edges_to_adjacency(data, n)
    if (source, target) == (1, 4):
        return adjacency_to_neighbors(data)
    if (source, target) == (4, 2):
        return edges_to_incidence(neighbors_to_edges(data), n)
    if (source, target) == (2, 4):
        return edges_to_neighbors(incidence_to_edges(data), n)
    if (source, target) == (4, 1):
        return neighbors_to_adjacency(data, n)
    if (source, target) == (1, 3):
        return adjacency_to_edges(data)
    if (source, target) == (4, 3):
        return neighbors_to_edges(data)
    if (source, target) == (3, 2):
        return edges_to_incidence(data, n)
    if (source, target) == (2, 1):
        return edges_to_adjacency(incidence_to_edges(data), n)
    raise ValueError(f"Неизвестный переход: {source} → {target}.")


def validate_graph(kind, data, n):
    """Проверить простой неориентированный граф без петель и кратных рёбер."""
    if type(n) is not int or not 1 <= n <= 10:
        raise ValueError("Количество вершин должно быть целым числом от 1 до 10.")
    if type(kind) is not int or kind not in NAMES:
        raise ValueError("Тип представления должен быть от 1 до 4.")
    if not isinstance(data, list) or any(not isinstance(row, list) for row in data):
        raise ValueError("Поле data должно быть списком списков.")
    if any(type(value) is not int for row in data for value in row):
        raise ValueError("Все элементы data должны быть целыми числами.")

    if kind in (1, 2):
        if len(data) != n:
            raise ValueError("Число строк матрицы должно совпадать с n.")
        width = n if kind == 1 else len(data[0])
        if any(len(row) != width for row in data):
            raise ValueError("Неверное количество столбцов матрицы.")
        if any(value not in (0, 1) for row in data for value in row):
            raise ValueError("Матрица должна содержать только 0 и 1.")
        if kind == 1:
            if any(data[u][u] != 0 for u in range(n)):
                raise ValueError("Петли не поддерживаются: диагональ должна быть нулевой.")
            if any(data[u][v] != data[v][u] for u in range(n) for v in range(n)):
                raise ValueError("Матрица смежности должна быть симметричной.")
        else:
            if any(sum(data[u][e] for u in range(n)) != 2 for e in range(width)):
                raise ValueError("В каждом столбце матрицы инцидентности нужны две единицы.")
            edges = incidence_to_edges(data)
            if len({tuple(edge) for edge in edges}) != len(edges):
                raise ValueError("Кратные рёбра не поддерживаются.")
    elif kind == 3:
        seen = set()
        for edge in data:
            if len(edge) != 2 or any(not 1 <= v <= n for v in edge):
                raise ValueError("Ребро — пара номеров вершин от 1 до n.")
            u, v = edge
            if u == v:
                raise ValueError("Петли не поддерживаются.")
            key = tuple(sorted(edge))
            if key in seen:
                raise ValueError("Кратные рёбра не поддерживаются.")
            seen.add(key)
    else:
        if len(data) != n:
            raise ValueError("Список смежности должен содержать n списков.")
        for u, row in enumerate(data, start=1):
            if any(not 1 <= v <= n for v in row):
                raise ValueError("Номера соседей должны быть от 1 до n.")
            if u in row or len(set(row)) != len(row):
                raise ValueError("Петли и повторяющиеся соседи не поддерживаются.")
        for u, row in enumerate(data, start=1):
            if any(u not in data[v - 1] for v in row):
                raise ValueError("Связь в списке смежности должна быть указана в обе стороны.")

    if any(len(row) > 8 for row in original_neighbors(kind, data, n)):
        raise ValueError("Степень каждой вершины должна быть не больше 8.")


def load_graph(path):
    document = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(document, dict) or not {"type", "n", "data"} <= document.keys():
        raise ValueError("В JSON-файле нужны поля type, n и data.")
    kind, n, data = document["type"], document["n"], document["data"]
    validate_graph(kind, data, n)
    return kind, n, data


def bfs(neighbors, start):
    """Обход в ширину: сначала ближайшие вершины, затем более далёкие."""
    visited = {start}
    queue = deque([start])
    order = []
    while queue:
        vertex = queue.popleft()
        order.append(vertex)
        for neighbor in sorted(neighbors[vertex - 1]):
            if neighbor not in visited:
                # Отмечаем при добавлении, чтобы не положить вершину дважды.
                visited.add(neighbor)
                queue.append(neighbor)
    return order


def dfs(neighbors, start):
    """Обход в глубину: рекурсивно идём к первому непосещённому соседу."""
    visited = set()
    order = []

    def visit(vertex):
        visited.add(vertex)
        order.append(vertex)
        for neighbor in sorted(neighbors[vertex - 1]):
            if neighbor not in visited:
                visit(neighbor)

    visit(start)
    return order


def print_representation(kind, data, n):
    print(f"\n({kind}) {NAMES[kind]}")
    if kind in (1, 2):
        columns = [str(v) for v in range(1, n + 1)] if kind == 1 else [
            f"e{e + 1}" for e in range(len(data[0]))]
        print("     " + "".join(f"{column:>4}" for column in columns))
        for vertex, row in enumerate(data, start=1):
            print(f"{vertex:>3}: " + "".join(f"{value:>4}" for value in row))
        if kind == 2 and not columns:
            print("Рёбер нет: матрица имеет n строк и 0 столбцов.")
    elif kind == 3:
        for number, (u, v) in enumerate(data, start=1):
            print(f"e{number}: ({u}, {v})")
        if not data:
            print("Рёбер нет.")
    else:
        for vertex, row in enumerate(data, start=1):
            print(f"{vertex}: " + (" ".join(map(str, row)) or "нет соседей"))


def read_start(n):
    while True:
        try:
            start = int(input(f"\nВведите начальную вершину (1–{n}): "))
            if 1 <= start <= n:
                return start
        except ValueError:
            pass
        print(f"Нужно ввести целое число от 1 до {n}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--number", type=int, default=29, help="номер в журнале (по умолчанию 29)")
    parser.add_argument("--file", type=Path, help="путь к JSON-файлу графа")
    parser.add_argument("--start", type=int, help="начальная вершина; без параметра вводится с клавиатуры")
    args = parser.parse_args()
    try:
        if args.number < 1:
            raise ValueError("Номер в журнале должен быть положительным.")
        chain = CHAINS[args.number % 4]
        path = args.file or Path(__file__).parent / "examples" / EXAMPLES[chain[0]]
        kind, n, original = load_graph(path)
        if kind != chain[0]:
            raise ValueError(f"Для номера {args.number} исходный тип должен быть {chain[0]}, а в файле {kind}.")
        if args.start is not None and not 1 <= args.start <= n:
            raise ValueError(f"Начальная вершина должна быть от 1 до {n}.")

        print(f"Номер в журнале: {args.number}; остаток от деления на 4: {args.number % 4}")
        print("Цепочка: " + " → ".join(map(str, chain)))
        print(f"Исходный файл: {path}")
        print("\nЧАСТЬ I. Преобразования графа")
        current = original
        print_representation(kind, current, n)
        for source, target in zip(chain, chain[1:]):
            current = convert(source, target, current, n)
            print_representation(target, current, n)

        print("\nЧАСТЬ II. Обходы исходного графа")
        start = args.start if args.start is not None else read_start(n)
        neighbors = original_neighbors(kind, original, n)
        breadth_order = bfs(neighbors, start)
        depth_order = dfs(neighbors, start)
        print("BFS (в ширину): " + " → ".join(map(str, breadth_order)))
        print("DFS (в глубину): " + " → ".join(map(str, depth_order)))
        unreachable = sorted(set(range(1, n + 1)) - set(breadth_order))
        if unreachable:
            print("Недоступны из начальной вершины: " + ", ".join(map(str, unreachable)))
    except (OSError, ValueError, RecursionError) as error:
        parser.exit(1, f"Ошибка: {error}\n")
    except (EOFError, KeyboardInterrupt):
        parser.exit(1, "\nВвод прерван. Можно указать вершину параметром --start.\n")


if __name__ == "__main__":
    main()
