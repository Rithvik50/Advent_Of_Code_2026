
import re


# ==========================================
# INPUT PARSING
# ==========================================

def parse_input(filename):
    instructions = []

    pattern = re.compile(
        r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)"
        r"(?: if acc ([<>]) (-?\d+))?"
    )

    with open(filename, "r") as file:
        for line in file:
            line = line.strip()

            if not line:
                continue

            match = pattern.fullmatch(line)

            if not match:
                raise ValueError(f"Invalid instruction: {line}")

            add, subtract, condition, threshold = match.groups()

            if add is not None:
                operation = "+"
                value = int(add)
            else:
                operation = "-"
                value = int(subtract)

            instructions.append((
                operation,
                value,
                condition,
                int(threshold) if threshold is not None else None
            ))

    return instructions


# ==========================================
# PART 1: FORWARD SIMULATION
# ==========================================

def solve_part1(instructions):
    acc = 2026

    for operation, value, condition, threshold in instructions:

        # Check condition
        if condition == "<" and not acc < threshold:
            continue

        if condition == ">" and not acc > threshold:
            continue

        # Execute instruction
        if operation == "+":
            acc += value
        else:
            acc = value - acc

    return acc


# ==========================================
# PART 2: INTERVAL HELPERS
# ==========================================

def clip_interval(lo, hi, lower=None, upper=None):

    if lower is not None:
        lo = max(lo, lower)

    if upper is not None:
        hi = min(hi, upper)

    if lo <= hi:
        return (lo, hi)

    return None


def merge_intervals(intervals):

    if not intervals:
        return []

    intervals.sort()

    merged = [intervals[0]]

    for lo, hi in intervals[1:]:

        prev_lo, prev_hi = merged[-1]

        if lo <= prev_hi + 1:
            merged[-1] = (
                prev_lo,
                max(prev_hi, hi)
            )
        else:
            merged.append((lo, hi))

    return merged


# ==========================================
# PART 2: BACKWARD INTERVAL PROPAGATION
# ==========================================

def solve_part2(instructions):

    # Final accumulator must equal 2026.
    intervals = [(2026, 2026)]

    # Process instructions in reverse order.
    for operation, value, condition, threshold in reversed(instructions):

        new_intervals = []

        for lo, hi in intervals:

            # ----------------------------------
            # Branch 1: Instruction is executed
            # ----------------------------------

            if operation == "+":
                # Reverse acc = acc + value
                fired_lo = lo - value
                fired_hi = hi - value

            else:
                # Reverse acc = value - acc
                fired_lo = value - hi
                fired_hi = value - lo

            # Apply the condition to the input range.
            if condition == "<":

                fired = clip_interval(
                    fired_lo,
                    fired_hi,
                    upper=threshold - 1
                )

            elif condition == ">":

                fired = clip_interval(
                    fired_lo,
                    fired_hi,
                    lower=threshold + 1
                )

            else:
                fired = (fired_lo, fired_hi)

            if fired is not None:
                new_intervals.append(fired)

            # ----------------------------------
            # Branch 2: Instruction is skipped
            # ----------------------------------

            if condition == "<":

                # Condition fails when acc >= threshold.
                skipped = clip_interval(
                    lo,
                    hi,
                    lower=threshold
                )

            elif condition == ">":

                # Condition fails when acc <= threshold.
                skipped = clip_interval(
                    lo,
                    hi,
                    upper=threshold
                )

            else:
                skipped = None

            if skipped is not None:
                new_intervals.append(skipped)

        # Merge overlapping and adjacent intervals.
        intervals = merge_intervals(new_intervals)

    # Count all integer starting values.
    return sum(
        hi - lo + 1
        for lo, hi in intervals
    )


# ==========================================
# MAIN
# ==========================================

def main():

    instructions = parse_input("input.txt")

    part1 = solve_part1(instructions)
    part2 = solve_part2(instructions)

    print("==============================")
    print(" ADVENT OF CODE 2026 - DAY 11")
    print("==============================")

    print("Part 1:", part1)
    print("Part 2:", part2)

    print("==============================")


if __name__ == "__main__":
    main()
