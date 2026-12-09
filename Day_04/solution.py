def min_instructions(barcode: str) -> int:
    for size in range(1, len(barcode) + 1):
        if all(len(set(barcode[offset::size]) - {"?"}) <= 1 for offset in range(size)):
            return size
    raise ValueError("No valid instruction length found")


def solve_part_1(lines: list[str]) -> int:
    return sum(min_instructions(line.strip()) for line in lines if line.strip())


def solve_part_2(lines: list[str]) -> int:
    combined = "".join(line.strip() for line in lines if line.strip())
    return min_instructions(combined)

if __name__ == "__main__":
    with open("input.txt", 'r') as f:
        lines = f.readlines()
        print(solve_part_1(lines))
        print(solve_part_2(lines))