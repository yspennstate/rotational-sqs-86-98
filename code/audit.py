"""Parse seed tables from the paper, check them and run small and negative tests."""
import re
from pathlib import Path
from itertools import combinations
from math import gcd
import verify
import gaps

def need(b):
    if not b:
        raise ValueError("unexpected audit result")

def normal(n,Q):
    return min(tuple(sorted((x-a)%n if x<n else n for x in Q)) for a in Q if a<n)

def run():
    print("Deterministic checks. No seed or sampling.")
    txt=Path("../paper.tex").read_text()
    lists=re.findall(r"\\begin\{verbatim\}\s*(.*?)\s*\\end\{verbatim\}",txt,re.S)
    need(len(lists)==4)
    for i,n in enumerate((85,97)):
        H=list(map(int,re.search(r'H_\{'+str(n)+r'\}=\\\{([0-9,]+)\\\}',txt).group(1).split(',')))
        need(all(gcd(h,n)==1 for h in H))
        full=set()
        for j in (0,1):
            rows=set()
            data=[n if x=='*' else int(x) for x in lists[2*i+j].split()]
            need(len(data)%3==0)
            for z in range(0,len(data),3):
                block=[0]+data[z:z+3]
                need(len(set(block))==4 and all(0<=x<=n for x in block))
                for h in H if j==0 else H+[-u for u in H]:
                    rows.add(normal(n,[n if x==n else h*x%n for x in block]))
            need(full.isdisjoint(rows))
            full.update(rows)
            f=set()
            d=set()
            for q in rows:
                for x,y,z in combinations(q,3):
                    if z==n:
                        d.add(min(y-x,n-y+x))
                    else:
                        a,b,c=y-x,z-y,n+x-z
                        f.add(min((a,b,c),(b,c,a),(c,a,b)))
            stats=(len(rows),sum(n in q for q in rows),len(f),sum(len(set(k))<3 for k in f),len(d))
            print(n,"AB"[j],"seeds",len(data)//3,"orbits through_fixed finite equal_gaps distances",stats)
            need('&'.join(map(str,stats)) in txt)
            need(len(f)+len(d)==4*len(rows))
        src=Path('blocks_%d.txt'%(n+1))
        saved=[tuple(map(int,line.split())) for line in src.read_text().splitlines()]
        need(len(saved)==len(full) and full=={normal(n,q) for q in saved})
        print('seed expansion equals the base list up to translation')
        print(verify.verify(n+1,sorted(full)))
        print(gaps.audit(n+1,sorted(full)))
        for name,bad in [('missing',saved[:-1]),('repeated orbit',saved+[saved[0]]),
                         ('repeated point',[(0,0,1,n)]+saved[1:]),
                         ('out of range',[(0,1,2,n+1)]+saved[1:]),
                         ('one face changed',[(0,1,2,3)]+saved[1:])]:
            try:
                verify.verify(n+1,bad)
            except ValueError as e:
                print('rejected',name,'-',str(e))
            else:raise ArithmeticError('bad witness accepted')
        # The opposite orientations of a scalene triple must stay distinct.
        need(normal(n,(0,1,3))!=normal(n,(0,n-1,n-3)))
        print('ordered cyclic gaps distinguish opposite scalene triples')
    for v,B in [(4,[(0,1,2,3)]),(8,[(0,1,3,7),(0,2,3,4)])]:
        print(verify.verify(v,B))
        print(gaps.audit(v,B))
    for n,t,q in [(4,2,(0,2,4)),(9,3,(0,3,6))]:
        need({(x+t)%n if x<n else n for x in q}==set(q))
        print('short triple orbit at modulus',n,'translation',t,'triple',q)
if __name__=='__main__':run()
