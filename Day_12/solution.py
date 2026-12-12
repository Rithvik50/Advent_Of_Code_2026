
from collections import deque
import heapq
import re
import math


# ==========================================
# CONFIGURATION
# ==========================================

INPUT_FILE = "input.txt"
RECURSION_LEVELS = 9

SIDES = ("t", "r", "b", "l")

DIRECTIONS = {
    "t": (0, -1),
    "r": (1, 0),
    "b": (0, 1),
    "l": (-1, 0)
}

OPPOSITE = {
    "t": "b",
    "b": "t",
    "l": "r",
    "r": "l"
}


# ==========================================
# INPUT PARSING
# ==========================================

def parse_input(filename):

    with open(filename, "r") as file:
        content = file.read().replace("\r\n", "\n").strip()

    blocks = re.split(r"\n{3,}", content)

    rooms = {}

    for block in blocks:

        lines = block.splitlines()

        match = re.fullmatch(r'Room "(.+)":', lines[0])

        if not match:
            raise ValueError("Invalid room header")

        name = match.group(1)

        recursive_grid = lines[2:21]
        ordinary_maze = lines[22:41]

        if (
            len(recursive_grid) != 19
            or len(ordinary_maze) != 19
            or any(len(row) != 19 for row in recursive_grid)
            or any(len(row) != 19 for row in ordinary_maze)
        ):
            raise ValueError(f"Invalid grid dimensions in room {name}")

        rooms[name] = (
            recursive_grid,
            ordinary_maze
        )

    # Validate that every recursive cell refers
    # to a room defined in the input.
    room_names = set(rooms)

    for recursive_grid, maze in rooms.values():
        for row in recursive_grid:
            for cell in row:
                if cell not in room_names:
                    raise ValueError(f"Unknown nested room: {cell}")

    return rooms


# ==========================================
# COMMON ROOM COORDINATES
# ==========================================

def get_entrances(width):

    middle = width // 2

    return {
        "t": (middle, 0),
        "r": (width - 1, middle),
        "b": (middle, width - 1),
        "l": (0, middle)
    }


# ==========================================
# PART 1: BFS ON ORDINARY MAZES
# ==========================================

def calculate_base_costs(rooms):

    costs = {}

    first_maze = next(iter(rooms.values()))[1]
    width = len(first_maze)

    entrances = get_entrances(width)

    for room_name, (recursive_grid, maze) in rooms.items():

        # Run BFS from each entrance.
        for entry_side in SIDES:

            start = entrances[entry_side]

            queue = deque([start])
            distances = {start: 0}

            while queue:

                x, y = queue.popleft()

                for dx, dy in DIRECTIONS.values():

                    nx = x + dx
                    ny = y + dy

                    if (
                        0 <= nx < width
                        and 0 <= ny < width
                        and maze[ny][nx] == "."
                        and (nx, ny) not in distances
                    ):

                        distances[(nx, ny)] = (
                            distances[(x, y)] + 1
                        )

                        queue.append((nx, ny))

            # Record distances to other entrances.
            for exit_side in SIDES:

                if exit_side == entry_side:
                    continue

                target = entrances[exit_side]

                if target in distances:

                    key = room_name + entry_side + exit_side

                    costs[key] = distances[target]

    return costs


# ==========================================
# PART 2: RECURSIVE ROOM EXPANSION
# ==========================================

def calculate_recursive_costs(rooms, previous_costs):

    new_costs = {}

    first_grid = next(iter(rooms.values()))[0]
    width = len(first_grid)

    entrances = get_entrances(width)

    for room_name, (recursive_grid, maze) in rooms.items():

        # Find paths starting from each external entrance.
        for entry_side in SIDES:

            start_x, start_y = entrances[entry_side]

            start_state = (
                start_x,
                start_y,
                entry_side
            )

            # Dijkstra priority queue:
            # (distance, x, y, entry_side)
            pq = [
                (0, start_x, start_y, entry_side)
            ]

            distances = {
                start_state: 0
            }

            while pq:

                distance, x, y, side = heapq.heappop(pq)

                state = (x, y, side)

                if distance != distances[state]:
                    continue

                # ----------------------------------
                # TRANSITION 1:
                # Travel inside the nested room.
                # ----------------------------------

                nested_room = recursive_grid[y][x]

                for exit_side in SIDES:

                    if exit_side == side:
                        continue

                    key = (
                        nested_room
                        + side
                        + exit_side
                    )

                    weight = previous_costs.get(key)

                    if weight is None:
                        continue

                    next_state = (
                        x,
                        y,
                        exit_side
                    )

                    new_distance = distance + weight

                    if new_distance < distances.get(
                        next_state, math.inf
                    ):

                        distances[next_state] = new_distance

                        heapq.heappush(
                            pq,
                            (
                                new_distance,
                                x,
                                y,
                                exit_side
                            )
                        )

                # ----------------------------------
                # TRANSITION 2:
                # Move to an adjacent nested room.
                # ----------------------------------

                dx, dy = DIRECTIONS[side]

                nx = x + dx
                ny = y + dy

                if 0 <= nx < width and 0 <= ny < width:

                    next_side = OPPOSITE[side]

                    next_state = (
                        nx,
                        ny,
                        next_side
                    )

                    new_distance = distance + 1

                    if new_distance < distances.get(
                        next_state, math.inf
                    ):

                        distances[next_state] = new_distance

                        heapq.heappush(
                            pq,
                            (
                                new_distance,
                                nx,
                                ny,
                                next_side
                            )
                        )

            # ----------------------------------
            # Record distances to external exits.
            # ----------------------------------

            for exit_side in SIDES:

                if exit_side == entry_side:
                    continue

                target_x, target_y = entrances[exit_side]

                target_state = (
                    target_x,
                    target_y,
                    exit_side
                )

                if target_state in distances:

                    key = (
                        room_name
                        + entry_side
                        + exit_side
                    )

                    new_costs[key] = distances[target_state]

    return new_costs


# ==========================================
# MAIN SOLVER
# ==========================================

def solve(rooms):

    # Level 0: ordinary mazes.
    costs = calculate_base_costs(rooms)

    # Part 1: shortest path through ordinary Room T.
    part1 = costs["Tlr"]

    print("Part 1:", part1)

    # Part 2: recursively expand the rooms.
    for level in range(1, RECURSION_LEVELS + 1):

        costs = calculate_recursive_costs(
            rooms,
            costs
        )

        print(f"Completed recursion level {level}")

    # Shortest path from left to right through Room T.
    part2 = costs["Tlr"]

    print("Part 2:", part2)

    return part1, part2


# ==========================================
# PROGRAM ENTRY POINT
# ==========================================

def main():

    rooms = parse_input(INPUT_FILE)

    part1, part2 = solve(rooms)

    print()
    print("==============================")
    print(" ADVENT OF CODE 2026 - DAY 12")
    print("==============================")
    print("Part 1:", part1)
    print("Part 2:", part2)
    print("==============================")


if __name__ == "__main__":
    main()
