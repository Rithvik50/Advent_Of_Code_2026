
import re
from collections import deque


def parse_buttons(text):
    """Extract buttons such as [9], [*9], [/2], [1->9], [oct], [bksp]."""
    return re.findall(r"\[([^\]]+)\]", text)


def press(value, button):
    """Apply one button press to the current display value."""

    if button == "oct":
        return int(oct(value)[2:]) if value != 0 else 0

    if button == "bksp":
        return value // 10

    if "->" in button:
        a, b = button.split("->")
        return int(str(value).replace(a, b))

    if button.startswith("*"):
        return value * int(button[1:])

    if button.startswith("/"):
        divisor = int(button[1:])
        return value // divisor if divisor else value

    # Append a digit. A zero display behaves like an empty display.
    digit = int(button)
    return digit if value == 0 else value * 10 + digit


def part1(buttons):
    """Find distinct values reachable in at most 3 presses."""

    reachable = {0}
    frontier = {0}

    for _ in range(3):
        next_frontier = set()

        for value in frontier:
            for button in buttons:
                result = press(value, button)

                if result not in reachable:
                    next_frontier.add(result)

        reachable.update(next_frontier)
        frontier = next_frontier

    return sum(reachable)


def part2(buttons):
    """Find all distinct values reachable with unlimited presses."""

    visited = {0}
    queue = deque([0])

    while queue:
        value = queue.popleft()

        for button in buttons:
            result = press(value, button)

            # The display supports at most four digits.
            # An overflowing press leaves the display unchanged.
            if result > 9999:
                result = value

            if result not in visited:
                visited.add(result)
                queue.append(result)

    return sum(visited)


def solve():
    with open("input.txt", "r") as file:
        text = file.read()

    buttons = parse_buttons(text)

    print("Part 1:", part1(buttons))
    print("Part 2:", part2(buttons))


if __name__ == "__main__":
    solve()
