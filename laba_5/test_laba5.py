"""Проверки сохранения графа при преобразованиях и корректности обходов."""

import itertools
import unittest
from pathlib import Path

import laba5 as lab


class GraphTests(unittest.TestCase):
    def test_examples_and_traversals(self):
        for kind, filename in lab.EXAMPLES.items():
            with self.subTest(kind=kind):
                loaded_kind, n, data = lab.load_graph(Path(__file__).parent / "examples" / filename)
                self.assertEqual(loaded_kind, kind)
                neighbors = lab.original_neighbors(kind, data, n)
                self.assertEqual(lab.bfs(neighbors, 1), [1, 2, 3, 4, 5, 6])
                self.assertEqual(lab.dfs(neighbors, 1), [1, 2, 4, 6, 5, 3])

    def test_every_simple_graph_up_to_five_vertices_in_all_chains(self):
        # Независимый эталон — множество пар концов рёбер.
        for n in range(1, 6):
            possible_edges = list(itertools.combinations(range(1, n + 1), 2))
            for mask in range(1 << len(possible_edges)):
                expected = {edge for i, edge in enumerate(possible_edges) if mask & (1 << i)}
                matrix = [[int(tuple(sorted((u, v))) in expected) for v in range(1, n + 1)]
                          for u in range(1, n + 1)]
                for chain in lab.CHAINS.values():
                    # Начальное представление строим напрямую из эталона.
                    edges = sorted(expected)
                    initial = {
                        1: matrix,
                        2: [[int(u in edge) for edge in edges] for u in range(1, n + 1)],
                        3: [list(edge) for edge in edges],
                        4: [[v for v in range(1, n + 1) if tuple(sorted((u, v))) in expected]
                            for u in range(1, n + 1)],
                    }
                    current = initial[chain[0]]
                    for i, kind in enumerate(chain):
                        if i:
                            current = lab.convert(chain[i - 1], kind, current, n)
                        lab.validate_graph(kind, current, n)
                        neighbors = lab.original_neighbors(kind, current, n)
                        actual = {(u, v) for u, row in enumerate(neighbors, start=1)
                                  for v in row if u < v}
                        self.assertEqual(actual, expected, (n, mask, chain, kind))

    def test_disconnected_graph_cycle_and_isolated_vertex(self):
        neighbors = [[2, 3], [1, 3], [1, 2], [5], [4], []]
        self.assertEqual(lab.bfs(neighbors, 1), [1, 2, 3])
        self.assertEqual(lab.dfs(neighbors, 1), [1, 2, 3])
        self.assertEqual(lab.bfs(neighbors, 4), [4, 5])
        self.assertEqual(lab.dfs(neighbors, 4), [4, 5])
        self.assertEqual(lab.bfs(neighbors, 6), [6])
        self.assertEqual(lab.dfs(neighbors, 6), [6])

    def test_ten_vertices_and_degree_eight(self):
        edges = [[1, v] for v in range(2, 10)]
        lab.validate_graph(3, edges, 10)
        neighbors = lab.original_neighbors(3, edges, 10)
        self.assertEqual(lab.bfs(neighbors, 1), list(range(1, 10)))
        self.assertEqual(lab.dfs(neighbors, 10), [10])
        with self.assertRaises(ValueError):
            lab.validate_graph(3, edges + [[1, 10]], 10)

    def test_invalid_input(self):
        invalid = [
            (1, [[0, 1], [0, 0]], 2),  # Асимметричная матрица.
            (1, [[1]], 1),  # Петля.
            (1, [[0, 2], [2, 0]], 2),
            (1, [[0]], 2),
            (2, [[1], [0]], 2),  # Только один конец ребра.
            (2, [[1, 1], [1, 1]], 2),  # Два одинаковых ребра.
            (3, [[1, 2], [2, 1]], 2),
            (3, [[1, 3]], 2),
            (3, [[1]], 2),
            (4, [[2], []], 2),  # Связь указана только с одной стороны.
            (4, [[2, 2], [1]], 2),
            (4, [[1]], 1),
            (1, [[False]], 1),
            (3, [], 0),
            (3, [], 11),
        ]
        for kind, data, n in invalid:
            with self.subTest(kind=kind, data=data, n=n):
                with self.assertRaises(ValueError):
                    lab.validate_graph(kind, data, n)


if __name__ == "__main__":
    unittest.main()
