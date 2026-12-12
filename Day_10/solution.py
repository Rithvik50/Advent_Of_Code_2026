
from collections import deque
import heapq
from math import prod


DIRECTIONS = [
    (0, 1),    # Right
    (0, -1),   # Left
    (1, 0),    # Down
    (-1, 0)    # Up
]


# --------------------------------------------------
# INPUT PARSING
# --------------------------------------------------

def parse_input(filename):
    with open(filename, "r") as file:
        content = file.read().strip()

    return [
        block.splitlines()
        for block in content.split("\n\n")
        if block.strip()
    ]


# --------------------------------------------------
# CONNECTED COMPONENT
# --------------------------------------------------

def flood_fill(grid, start):
    rows = len(grid)
    cols = len(grid[0])

    queue = deque([start])
    visited = {start}

    while queue:
        r, c = queue.popleft()

        for dr, dc in DIRECTIONS:
            nr, nc = r + dr, c + dc
            nxt = (nr, nc)

            if (
                0 <= nr < rows
                and 0 <= nc < cols
                and grid[nr][nc] != '#'
                and nxt not in visited
            ):
                visited.add(nxt)
                queue.append(nxt)

    return visited


def get_components(grid):
    robots = []
    shelters = []

    for r in range(len(grid)):
        for c in range(len(grid[r])):
            if grid[r][c] == '@':
                robots.append((r, c))
            elif grid[r][c] == 'S':
                shelters.append((r, c))

    components = []

    for robot in robots:
        cells = flood_fill(grid, robot)

        matching = [
            shelter for shelter in shelters
            if shelter in cells
        ]

        if len(matching) != 1:
            raise ValueError(
                "Expected exactly one shelter in each robot component"
            )

        components.append({
            "start": robot,
            "goal": matching[0],
            "cells": cells
        })

    return components


# --------------------------------------------------
# PART 1: BREADTH-FIRST SEARCH
# --------------------------------------------------

def bfs(grid, start, goal):
    queue = deque([(start, 0)])
    visited = {start}

    while queue:
        position, distance = queue.popleft()

        if position == goal:
            return distance

        r, c = position

        for dr, dc in DIRECTIONS:
            nr, nc = r + dr, c + dc
            nxt = (nr, nc)

            if (
                0 <= nr < len(grid)
                and 0 <= nc < len(grid[0])
                and grid[nr][nc] != '#'
                and nxt not in visited
            ):
                visited.add(nxt)
                queue.append((nxt, distance + 1))

    return -1


def solve_part1(grid):
    components = get_components(grid)

    total = 0

    for component in components:
        distance = bfs(
            grid,
            component["start"],
            component["goal"]
        )

        if distance == -1:
            raise ValueError("Unreachable shelter")

        total += distance

    return total


# --------------------------------------------------
# PART 2: A* SEARCH
# --------------------------------------------------

def get_distances(grid, goal, component):
    queue = deque([goal])
    distances = {goal: 0}

    while queue:
        r, c = queue.popleft()

        for dr, dc in DIRECTIONS:
            nr, nc = r + dr, c + dc
            nxt = (nr, nc)

            if nxt in component and nxt not in distances:
                distances[nxt] = distances[(r, c)] + 1
                queue.append(nxt)

    return distances


def solve_part2(grid):
    components = get_components(grid)

    start_state = tuple(
        component["start"]
        for component in components
    )

    goal_state = tuple(
        component["goal"]
        for component in components
    )

    # Precompute distances to each shelter.
    distance_maps = [
        get_distances(
            grid,
            component["goal"],
            component["cells"]
        )
        for component in components
    ]

    # Admissible A* heuristic.
    def heuristic(state):
        return max(
            distance_maps[i][position]
            for i, position in enumerate(state)
        )

    # Priority queue: (f, g, state)
    pq = [
        (heuristic(start_state), 0, start_state)
    ]

    best_cost = {start_state: 0}

    while pq:
        f, cost, state = heapq.heappop(pq)

        if cost != best_cost[state]:
            continue

        if state == goal_state:
            return cost

        # One instruction moves every robot
        # in the same direction.
        for dr, dc in DIRECTIONS:
            next_positions = []

            for i, (r, c) in enumerate(state):
                nr, nc = r + dr, c + dc
                nxt = (nr, nc)

                if nxt in components[i]["cells"]:
                    next_positions.append(nxt)
                else:
                    next_positions.append((r, c))

            next_state = tuple(next_positions)

            if next_state == state:
                continue

            new_cost = cost + 1

            if new_cost < best_cost.get(
                next_state, float("inf")
            ):
                best_cost[next_state] = new_cost

                priority = (
                    new_cost + heuristic(next_state)
                )

                heapq.heappush(
                    pq,
                    (priority, new_cost, next_state)
                )

    return -1


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():
    regions = parse_input("input.txt")

    part1_results = []
    part2_results = []

    for index, grid in enumerate(regions, start=1):
        p1 = solve_part1(grid)
        p2 = solve_part2(grid)

        part1_results.append(p1)
        part2_results.append(p2)

        print(f"Region {index}:")
        print(f"  Part 1: {p1}")
        print(f"  Part 2: {p2}")

    print("\nFinal answers:")
    print("Part 1:", prod(part1_results))
    print("Part 2:", prod(part2_results))


if __name__ == "__main__":
    main()
