from itertools import combinations


def solve(puzzle_input: str) -> tuple[int, int]:
    lines = puzzle_input.strip().splitlines()

    # Store tree coordinates as complex numbers: (col + row * 1j)
    trees = {
        complex(c, r)
        for r, line in enumerate(lines)
        for c, ch in enumerate(line)
        if ch == "#"
    }

    part1_squares = set()
    part2_squares = set()

    # Check every unique pair of trees as one side (edge) of a square
    for p1, p2 in combinations(trees, 2):
        edge = p2 - p1

        # Rotating the edge vector by +90° (* 1j) and -90° (* -1j)
        # gives the two perpendicular sides of the two possible squares
        for rot in (1j, -1j):
            perp = edge * rot
            p3 = p1 + perp
            p4 = p2 + perp

            if p3 in trees and p4 in trees:
                # Sort the 4 corners canonically so each square is counted once
                square = tuple(sorted((p1, p2, p3, p4), key=lambda z: (z.real, z.imag)))
                part2_squares.add(square)

                # Part 1 only counts axis-aligned squares (horizontal/vertical edges)
                if edge.real == 0 or edge.imag == 0:
                    part1_squares.add(square)

    return len(part1_squares), len(part2_squares)


if __name__ == "__main__":
    with open("input.txt") as f:
        p1, p2 = solve(f.read())
    print(f"Part 1: {p1}")
    print(f"Part 2: {p2}")
