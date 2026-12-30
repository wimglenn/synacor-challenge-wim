#!/usr/bin/env python3
import random
# _ + _ * _^2 + _^3 - _ = 399
coins = {
    "red": 2,
    "corroded": 3,
    "shiny": 5,
    "concave": 7,
    "blue": 9,
}
vals = list(coins.values())
while True:
    random.shuffle(vals)
    a, b, c, d, e = vals
    if a + b * c**2 + d**3 - e == 399:
        break
print(a, b, c, d, e, "\n")

icoins = {v: k for k, v in coins.items()}
for v in vals:
    print(icoins[v], "coin")
