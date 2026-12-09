
from collections import defaultdict, deque
from math import isqrt
import re


def parse_input(data):
    graph = defaultdict(set)

    for line in data.strip().splitlines():
        nums = list(map(int, re.findall(r"\d+", line)))

        if not nums:
            continue

        node = nums[0]
        graph[node]  # Ensure isolated entries are included

        for neighbour in nums[1:]:
            graph[node].add(neighbour)
            graph[neighbour].add(node)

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


def reconstruct_coordinates(graph):
    n = len(graph)
    width = isqrt(n)

    if width * width != n:
        raise ValueError("Grid is not square")

    # Find the four corner lights
    corners = [
        node for node in graph
        if len(graph[node]) == 2
    ]

    if len(corners) != 4:
        raise ValueError("Expected four corners")

    # Pick any corner as the origin
    corner_a = corners[0]
    dist_a = bfs(graph, corner_a)

    # Find an adjacent corner
    corner_b = next(
        (c for c in corners[1:]
         if dist_a[c] == width - 1),
        None
    )

    if corner_b is None:
        raise ValueError("Adjacent corner not found")

    dist_b = bfs(graph, corner_b)

    # Reconstruct each light's relative (x, y)
    coordinates = {}

    for node in graph:
        da = dist_a[node]
        db = dist_b[node]

        x = (da - db + width - 1) // 2
        y = (da + db - width + 1) // 2

        coordinates[node] = (x, y)

    return coordinates


def solve_part2(data):
    coordinates = reconstruct_coordinates(
        parse_input(data)
    )

    # Required positions
    targets = {
        1: (47, 30),
        2: (29, 59),
        3: (56, 35)
    }

    # Eight possible rotations/reflections
    def transform(x, y, orientation):
        options = [
            (x, y),
            (-y, x),
            (-x, -y),
            (y, -x),
            (-x, y),
            (x, -y),
            (y, x),
            (-y, -x)
        ]

        return options[orientation]

    # Try all eight orientations
    for orientation in range(8):

        transformed = {
            node: transform(x, y, orientation)
            for node, (x, y) in coordinates.items()
        }

        # Translation required to position light 1
        x1, y1 = transformed[1]
        dx = 47 - x1
        dy = 30 - y1

        # Check whether lights 2 and 3 also match
        valid = all(
            (
                transformed[node][0] + dx,
                transformed[node][1] + dy
            ) == target
            for node, target in targets.items()
        )

        if valid:
            x, y = transformed[2026]

            return (x + dx, y + dy)

    raise ValueError("Could not determine correct orientation")


if __name__ == "__main__":
    with open("input.txt", "r") as file:
        data = file.read()

    answer = solve_part2(data)

    print("Part 2:", answer)
    print(f"Light 2026 coordinates: {answer[0]}, {answer[1]}")
