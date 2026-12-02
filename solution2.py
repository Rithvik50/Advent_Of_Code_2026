from collections import Counter
from math import prod

with open("input.txt", 'r') as f:
    freqs = Counter([int(n) for n in f.readlines()])
    print(prod(n for n, count in freqs.most_common()[-3:]))
