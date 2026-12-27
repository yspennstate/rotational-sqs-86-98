"""Independent arithmetic test on the undeveloped list of increasing base blocks."""
from pathlib import Path
from collections import Counter
import sys

def require(test):
    if not test:
        raise ArithmeticError('gap test failed')

def audit(v, rows):
    n=v-1
    def key(a,b,c):
        return min((a,b,c),(b,c,a),(c,a,b))
    expected={key(a,b,n-a-b) for a in range(1,n-1) for b in range(1,n-a)}
    distances=set(range(1,(n+1)//2))
    seen=Counter()
    pairs=Counter()
    special=0
    for row in rows:
        x,y,z,w=row
        require(0==x<y<z<w<=n)
        if w==n:
            a,b,c=y,z-y,n-z
            seen[key(a,b,c)]+=1
            if a==b==c:
                special+=1
                pairs[a]+=1
            else:
                for h in (a,b,c):
                    pairs[min(h,n-h)]+=1
        else:
            a,b,c,d=y,z-y,w-z,n-w
            for r,s,t in [(a+b,c,d),(a,b+c,d),(a,b,c+d),(b,c,d+a)]:
                seen[key(r,s,t)]+=1
    require(special==int(n%3==0))
    require(pairs==Counter({j:1 for j in distances}))
    require(seen==Counter({j:1 for j in expected}))
    return (f'v={v} finite_gap_classes={len(expected)} distances={len(distances)} '
            f'short_orbits={special} all_multiplicities_one=yes')

if __name__=='__main__':
    print('Deterministic gap enumeration. No seed or sampling.')
    for file in sys.argv[1:]:
        p=Path(file)
        data=[list(map(int,line.split())) for line in p.read_text().splitlines()]
        print(p.name,audit(int(p.stem.split('_')[-1]),data))
