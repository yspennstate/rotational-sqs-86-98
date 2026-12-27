"""Check a rotational SQS by building its entire incidence function. Python >= 3.8."""
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
import sys

def check(ok, why):
    if not ok:
        raise ValueError(why)

def verify(v, bases):
    n = v-1  # fixed symbol n
    check(v >= 4 and v % 6 in (2, 4), 'inadmissible order')
    all_blocks = set()
    through = 0
    orbits = Counter()
    for q in bases:
        check(len(q)==4 and len(set(q))==4 and all(0<=x<=n for x in q),
              'malformed block')
        orbit = {tuple(sorted(n if x==n else (x+i)%n for x in q)) for i in range(n)}
        check(all_blocks.isdisjoint(orbit), 'duplicate block orbit')
        all_blocks.update(orbit)
        orbits[len(orbit)] += 1
        through += int(n in q)
    check(len(all_blocks)*4 == comb(v,3), 'wrong number of blocks')
    hit = Counter(t for q in all_blocks for t in combinations(q,3))
    for t in combinations(range(v),3):
        check(hit[t]==1, 'triple %s has multiplicity %d' % (t,hit[t]))
    for q in all_blocks:
        image = tuple(sorted({x+1 if x<n-1 else 0 if x==n-1 else n for x in q}))
        check(image in all_blocks, 'not invariant')
    return (f'v={v} fixed={n} bases={len(bases)} through_fixed={through} '
            f'length:count={sorted(orbits.items())} blocks={len(all_blocks)} '
            f'triples={len(hit)} multiplicities={sorted(set(hit.values()))} invariant=yes')

if __name__ == '__main__':
    print('Deterministic exhaustive test. No seed or sampling.')
    for arg in sys.argv[1:]:
        path = Path(arg)
        v = int(path.stem.split('_')[-1])
        rows = [tuple(map(int,s.split())) for s in path.read_text().splitlines()]
        print(path.name, verify(v,rows))
