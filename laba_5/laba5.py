from collections import deque

# Матрица смежности (вершины 1-9)
matrix = [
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
n = 9


def neighbors(v):
    return [u for u in range(n) if matrix[v][u] == 1]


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


print("Матрица смежности:")
print("   " + " ".join(str(i) for i in range(1, n + 1)))
for i, row in enumerate(matrix, start=1):
    print(f"{i}: " + " ".join(map(str, row)))

print("в ширину с вершины 3:", " -> ".join(map(str, bfs(2))))
print("в глубину с вершины 5:", " -> ".join(map(str, dfs(4, set(), []))))