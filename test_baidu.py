import random


x = [1, 2, 3, 4, 5, 6]
random.shuffle(x)

pids = list(range(0, len(x)))

examples = {pid: x[pid] for pid in pids}

print(examples)
