from collections import deque

from .map import Map


Cell = tuple[int, int]


def find_path(game_map: Map, start: Cell, goal: Cell, blocked: set[Cell]) -> list[Cell]:
    """BFS: кратчайший путь"""
    queue = deque([start])
    previous = {start: start}
    while queue:
        cell = queue.popleft()
        if cell == goal:
            path = []
            while cell != start:
                path.append(cell)
                cell = previous[cell]
            return path[::-1]

        x, y = cell
        for neighbor in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if neighbor in previous or neighbor in blocked or game_map.is_wall(*neighbor):
                continue
            previous[neighbor] = cell
            queue.append(neighbor)
    return []
