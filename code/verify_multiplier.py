"""Python 3.9+. Run python3 -B verify_multiplier.py with no flags. Deterministic."""
from collections import Counter
from itertools import combinations
from math import comb

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def starters():
    # 97 represents infinity. No quotient on triples is used.
    H = [1,35,61]
    first = [(0,1,2,13), (0,-1,-12,30), (0,-1,-13,-31),
             (0,-2,-13,-44), (0,-2,-42,42)]
    pairs = [(0,1,5,30), (0,1,15,39), (0,1,14,57), (0,1,7,87)]
    single = [(0,1,3,4), (0,5,15,20)]
    for i in range(8):
        d = pow(2,i,97)
        for a in (18,15):
            yield (97, *((d*a*h)%97 for h in H))
            yield (0, *((-d*a*h)%97 for h in H))
        for h in H:
            for row in first + single:
                yield tuple((h*d*x)%97 for x in row)
            for s in (1,-1):
                for row in pairs:
                    yield tuple((s*h*d*x)%97 for x in row)

def shift(row,b):
    return tuple(sorted((x+b)%97 if x!=97 else 97 for x in row))

def main():
    print("command: python3 -B verify_multiplier.py")
    print("v=98, modulus=97, infinity=97, seed=none (exhaustive)")
    base = list(starters())
    print("translation starters:",len(base))
    require(len(base)==392,"number of starters")
    blocks=set()
    counts=Counter()
    for row in base:
        for b in range(97):
            B=shift(row,b)
            require(len(set(B))==len(B)==4 and 0<=B[0]<B[3]<=97,("block",B))
            require(B not in blocks,("repeated block",B))
            blocks.add(B)
            counts.update(combinations(B,3))
    print("distinct blocks:",len(blocks),"through infinity:",sum(97 in b for b in blocks))
    require(len(blocks)==comb(98,3)//4,"number of blocks")
    require(all(shift(B,1) in blocks for B in blocks),"translation")
    require(all(tuple(sorted(x*35%97 if x!=97 else 97 for x in B)) in blocks
                for B in blocks),"multiplier")
    print("translations and multiplier 35: closed")
    for n in (97,98):
        hist = Counter(counts[t] for t in combinations(range(n),3))
        print("triple multiplicities on",n,"points:",dict(sorted(hist.items())))
        require(hist=={1:comb(n,3)},"triple multiplicities")
    print("PASS")

if __name__=="__main__":
    main()
