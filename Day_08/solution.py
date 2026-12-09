
import re
from math import isqrt


def parse_input(data):
    seed = re.search(r"Seed:\s*(\w+)", data).group(1)
    start = int(re.search(r"Password start:\s*(\d+)", data).group(1))
    length = int(re.search(r"Password length:\s*(\d+)", data).group(1))
    return seed, start, length


# Part 1: Build the string directly
def part1(seed, start, length):
    s = seed
    step = 1

    while len(s) < start + length - 1:
        copied = s[step - 1:step - 1 + step]
        s += copied[::-1]
        step += 1

    return s[start - 1:start - 1 + length]


# Part 2: Find characters without building the huge string
def part2(seed, start, length):
    seed_len = len(seed)

    def char_at(pos):
        # Positions inside the original seed
        if pos <= seed_len:
            return seed[pos - 1]

        # Find the block containing this position
        x = pos - seed_len - 1
        m = (1 + isqrt(1 + 8 * x)) // 2

        # Start position of block m
        block_start = seed_len + m * (m - 1) // 2 + 1

        # Map position back to an earlier character
        offset = pos - block_start
        previous_pos = 2 * m - 1 - offset

        return char_at(previous_pos)

    return "".join(char_at(i) for i in range(start, start + length))


def main():
    with open("input.txt", "r") as f:
        data = f.read()

    seed, start, length = parse_input(data)

    print("Part 1:", part1(seed, start, length))
    print("Part 2:", part2(seed, start + 10**14, length))


if __name__ == "__main__":
    main()
