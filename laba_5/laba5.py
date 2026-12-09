from collections import deque

# Вариант 29: 29 % 4 = 1, цепочка 1 -> 2 -> 3 -> 4
n = 9

# (1) Матрица смежности
adjacency = [
    [0, 1, 0, 0, 0, 0, 0, 0, 0],
    [1, 0, 1, 1, 1, 0, 0, 0, 0],
    [0, 1, 0, 1, 0, 1, 1, 0, 0],
    [0, 1, 1, 0, 0, 0, 0, 1, 0],
    [0, 1, 0, 0, 0, 1, 0, 0, 1],
    [0, 0, 1, 0, 1, 0, 1, 0, 0],
    [0, 0, 1, 0, 0, 1, 0, 0, 1],
    [0, 0, 0, 1, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 1, 0, 1, 0, 0],
]

# (2) Матрица инцидентности (строки - вершины, столбцы - рёбра e1..e12)
incidence = [
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0],
    [0, 0, 1, 0, 1, 0, 0, 1, 0, 0, 0, 0],
    [0, 0, 0, 1, 0, 0, 0, 0, 1, 1, 0, 0],
    [0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 1, 0],
    [0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 1],
    [0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1],
]

# (3) Список инцидентных рёбер (пары концов рёбер)
incident_edges = [
    [(1, 2)],
    [(1, 2), (2, 3), (2, 4), (2, 5)],
    [(2, 3), (3, 4), (3, 6), (3, 7)],
    [(2, 4), (3, 4), (4, 8)],
    [(2, 5), (5, 6), (5, 9)],
    [(3, 6), (5, 6), (6, 7)],
    [(3, 7), (6, 7), (7, 9)],
    [(4, 8)],
    [(5, 9), (7, 9)],
]

# (4) Список смежных вершин
adj_list = [
    [2],
    [1, 3, 4, 5],
    [2, 4, 6, 7],
    [2, 3, 8],
    [2, 6, 9],
    [3, 5, 7],
    [3, 6, 9],
    [4],
    [5, 7],
]


def neighbors(v):
    return [u for u in range(n) if adjacency[v][u] == 1]


def bfs(start):
    visited = {start}
    queue = deque([start])
    order = []
    while queue:
        v = queue.popleft()
        order.append(v + 1)
        for u in neighbors(v):
            if u not in visited:
                visited.add(u)
                queue.append(u)
    return order


def dfs(v, visited, order):
    visited.add(v)
    order.append(v + 1)
    for u in neighbors(v):
        if u not in visited:
            dfs(u, visited, order)
    return order


print("ЧАСТЬ I. Преобразования графа (1 -> 2 -> 3 -> 4)")

print("\n(1) Матрица смежности")
print("     " + "".join(f"{v:>3}" for v in range(1, n + 1)))
for i, row in enumerate(adjacency, start=1):
    print(f"{i:>3}: " + "".join(f"{x:>3}" for x in row))

print("\n(2) Матрица инцидентности")
print("     " + "".join(f"{'e' + str(j):>4}" for j in range(1, 13)))
for i, row in enumerate(incidence, start=1):
    print(f"{i:>3}: " + "".join(f"{x:>4}" for x in row))

print("\n(3) Список инцидентных рёбер")
for i, row in enumerate(incident_edges, start=1):
    print(f"{i}: " + ", ".join(map(str, row)))

print("\n(4) Список смежных вершин")
for i, row in enumerate(adj_list, start=1):
    print(f"{i}: " + " ".join(map(str, row)))

print("\nЧАСТЬ II. Обходы графа")
print("в ширину с вершины 3:", " -> ".join(map(str, bfs(2))))
print("в глубину с вершины 5:", " -> ".join(map(str, dfs(4, set(), []))))
