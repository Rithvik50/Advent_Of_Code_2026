
from collections import defaultdict, deque
from math import isqrt


def parse_input(data):
    graph = defaultdict(set)

    for line in data.strip().splitlines():
        light, connections = line.split("-")

        light = int(light)

        for neighbour in connections.split(","):
            neighbour = int(neighbour)
            graph[light].add(neighbour)
            graph[neighbour].add(light)

    return graph


def bfs(graph, start):
    distances = {start: 0}
    queue = deque([start])

    while queue:
        node = queue.popleft()

        for neighbour in graph[node]:
            if neighbour not in distances:
                distances[neighbour] = distances[node] + 1
                queue.append(neighbour)

    return distances


def solve(data):
    graph = parse_input(data)

    # Determine grid dimensions
    n = len(graph)
    width = isqrt(n)

    if width * width != n or width % 2 == 0:
        raise ValueError("Expected an odd-sized square grid")

    # Find the four corners (exactly 2 connections)
    corners = [
        node for node in graph
        if len(graph[node]) == 2
    ]

    if len(corners) != 4:
        raise ValueError("Expected exactly four corners")

    # Calculate distances from every corner
    all_distances = [
        bfs(graph, corner) for corner in corners
    ]

    target_distance = width - 1

    # Find the light at the centre
    for node in graph:
        if all(
            distances[node] == target_distance
            for distances in all_distances
        ):
            return node

    raise ValueError("Centre light not found")


if __name__ == "__main__":
    with open("input.txt") as f:
        data = f.read()

    print("Part 1:", solve(data))
