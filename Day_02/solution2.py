with open("input.txt", 'r') as f:
    pos = 0
    distance = 0
    waypoints = "roygbv"
    program = f.readline()
    rearranged = "".join(c * program.count(c) for c in "rvbgyo")
    for color in rearranged:
        target = waypoints.find(color)
        step = (target - pos) % 6
        distance += 6 if step == 0 else step
        pos = target
    print(distance)
