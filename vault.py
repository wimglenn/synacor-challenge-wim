#!/usr/bin/env python3
from collections import deque

grid = [
    ("*", "8", "-", "1"),
    ("4", "*", "11", "*"),
    ("+", "4", "-", "18"),
    ("22", "-", "9", "*"),
]

dirs = {
    "N": (-1, 0),
    "S": (1, 0),
    "E": (0, 1),
    "W": (0, -1),
}
q = deque([(3, 0, "", 0, "")])
path = ""
while q:
    y0, x0, s, depth, s_path = q.popleft()
    s += grid[y0][x0]
    if grid[y0][x0].isdigit():
        n = eval(s)
        if n < 0:
            continue
        s = str(n)
    if (y0, x0) == (0, 3) and s == "30":
        path = s_path
        break
    elif (y0, x0) != (0, 3):
        for d, (dy, dx) in dirs.items():
            y1 = y0 + dy
            x1 = x0 + dx
            if (y1, x1) == (3, 0):
                # orb vanishes if we go back to antechamber
                continue
            if 0 <= x1 < 4 and 0 <= y1 < 4:
                q.append((y1, x1, s, depth + 1, s_path + d))

print(*path)
# N E E N W S E E W N N E
y, x = 3, 0
print("  " + grid[y][x])
for direction in path:
    print(direction, end=" ")
    dy, dx = dirs[direction]
    y += dy
    x += dx
    print(grid[y][x])

"""
  22
N +
E 4
E -
N 11
W *
S 4
E -
E 18
W -
N 11
N -
E 1
"""