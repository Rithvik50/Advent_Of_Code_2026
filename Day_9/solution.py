
SHAPES = {
    "|": (2, {-1j, 1j}),
    "-": (3, {-1, 1}),
    "F": (5, {1j, 1}),
    "7": (7, {1j, -1}),
    "L": (11, {-1j, 1}),
    "J": (13, {-1j, -1}),
}

DIRS = [1j**k for k in range(4)]

CONN = {s: ds for s, (_, ds) in SHAPES.items()}
CONN["#"] = set()

FITS = {
    s: {
        d: {
            t for t in CONN
            if (d in CONN[s]) == (-d in CONN[t])
        }
        for d in DIRS
    }
    for s in SHAPES
}


def cut(dom):
    adj = {
        q: [
            q + d for d in DIRS
            if not [s for s in dom[q] if d not in CONN[s]]
        ]
        for q in dom
    }

    todo, seen = [], set()

    for a in dom:
        if len(adj[a]) != 1 or a in seen:
            continue

        prev, b, path = a, adj[a][0], {a}

        while len(adj[b]) == 2:
            path.add(b)
            prev, b = b, [q for q in adj[b] if q != prev][0]

        seen |= path | {b}

        if b - a in DIRS and len(path) + 1 < len(dom):
            dom[a] = {
                s for s in dom[a]
                if b - a not in CONN[s]
            }

            dom[b] = {
                s for s in dom[b]
                if a - b not in CONN[s]
            }

            todo.extend([
                q + d
                for q in (a, b)
                for d in DIRS
                if q + d in dom
            ])

    ring = [
        q for q in dom
        if len(adj[q]) == 2 and q not in seen
    ]

    if ring:
        prev, b, size = ring[0], adj[ring[0]][0], 1

        while b != ring[0]:
            prev, b = b, [
                q for q in adj[b] if q != prev
            ][0]
            size += 1

        if size != len(dom):
            return None

    return todo


def fill(dom, todo, loop):
    dom = {p: set(v) for p, v in dom.items()}

    while todo:
        p = todo.pop()

        keep = {
            s for s in dom[p]
            if not [
                d for d in DIRS
                if not FITS[s][d] & dom.get(p + d, {"#"})
            ]
        }

        if not keep:
            return None

        if keep != dom[p]:
            dom[p] = keep
            todo.extend([
                p + d for d in DIRS
                if p + d in dom
            ])

        if not todo and loop:
            todo = cut(dom)

            if todo is None:
                return None

    open_cells = [
        p for p in dom
        if len(dom[p]) > 1
    ]

    if not loop or not open_cells:
        return dom

    p = min(open_cells, key=lambda q: len(dom[q]))

    for s in sorted(dom[p]):
        res = fill(
            dom | {p: {s}},
            [p] + [
                p + d for d in DIRS
                if p + d in dom
            ],
            loop
        )

        if res:
            return res

    return None


def solve(data, loop):
    dom = {
        complex(c, r): set(SHAPES) if ch == "." else {ch}
        for r, row in enumerate(data.splitlines())
        for c, ch in enumerate(row)
        if ch != "#"
    }

    dom = fill(dom, list(dom), loop)

    total = 0

    for p, v in dom.items():
        if len(v) == 1:
            total += (
                SHAPES[min(v)][0]
                * (1 + int(p.imag) + 1000 * int(p.real))
            )

    return total


def part_1(data):
    return solve(data, False)


def part_2(data):
    return solve(data, True)


if __name__ == "__main__":
    with open("input.txt", "r") as f:
        data = f.read().strip()

    print("Part 1:", part_1(data))
    print("Part 2:", part_2(data))
