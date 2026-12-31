from statistics import median
from timeit import repeat

from analyze import analyze


def benchmark():
    files = {f'm{i}.py': (f'import m{i-1}\n' if i else '') +
             ''.join(f'def f{j}(x): return x + {j}\n' for j in range(20))
             for i in range(100)}
    nodes = analyze(files)
    assert sum(len(n['deps']) for n in nodes) == 99
    times = repeat(lambda: analyze(files), number=1, repeat=11)
    print(f'100 modules / 2000 functions / 99 edges: {median(times)*1000:.1f} ms median')


if __name__ == '__main__':
    benchmark()

