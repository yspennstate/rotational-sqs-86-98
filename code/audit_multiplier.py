"""Run python3 -B audit_multiplier.py in code/. No random input, no dependencies."""
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path
import re

def check(q, *where):
    if not q:
        raise ValueError(where)

def tables():
    tex=(Path(__file__).resolve().parents[1]/"paper.tex").read_text().split(r"\section{A multiplier at order 98}")[1]
    rows=[]
    links=[]
    for line in tex.splitlines():
        if re.match(r'^\d+\s*&',line):
            j,row,*tys=[x.strip(" $\\") for x in line.split("&")]
            check(int(j)==len(rows)+1,j)
            quad=tuple(map(int,row.strip("()").split(',')))
            check(len(set(x%97 for x in quad))==4,quad)
            rows.append((quad,[t.replace('^','') for t in tys]))
        if re.match(r'^\$\d+[a-d]\$&',line):
            vals=[x.strip(" $\\").replace('_{','').replace('}','') for x in line.split("&")]
            check(len(vals)==8,vals)
            for i in [0,4]:
                a,b,h,y=vals[i:i+4]
                links.append((a,b,int(h),int(y)))
    check(len(rows)==11 and len(links)==14,len(rows),len(links))
    return rows,links

def ty(triple):
    pairs=[((c-a)*pow(b-a,-1,97)%97,pow(b-a,48,97))
           for a,b,c in permutations(triple)]
    m=min(r for r,s in pairs)
    signs={s for r,s in pairs if r==m}
    check(len(signs)==1 and signs<={1,96},triple)
    return str(m)+('+' if signs=={1} else '-')

def types():
    rows,links=tables()
    faces={}
    for j,(row,tys) in enumerate(rows,1):
        actual=[]
        for c,f in zip("abcd",combinations(row,3)):
            faces[str(j)+c]=f
            actual.append(ty(f))
        check(tys==actual,j,tys,actual)
    faces.update(C15=(0,-15,-525),C18=(0,-18,-630))
    check(ty(faces['C15'])=='21+' and ty(faces['C18'])=='21-')
    print("paper: 11 rows, 44 face types and both center types correct")
    used=set()
    types=[]
    for a,b,h,y in links:
        check(h in {1,35,61} and a!=b and not {a,b}&used,a,b)
        check({(y-h*x)%97 for x in faces[a]}=={x%97 for x in faces[b]},a,b,h,y)
        check(ty(faces[a])==ty(faces[b]),a,b)
        used.update((a,b))
        types.append(ty(faces[a]))
    rest=set(faces)-used
    check(rest=={'1a','5c'}|{str(i)+c for i in range(8,12) for c in 'abcd'})
    types.extend(ty(faces[a]) for a in rest)
    check(len(set(types))==32)
    print("paper: 14 disjoint negative-slope identities, 2 progression and 16 full-slope faces")
    # Count translation orbits of triples by centering, independent of block generation.
    orbit=set()
    for x,y in combinations(range(1,97),2):
        b=((x+y)*pow(3,-1,97))%97
        orbit.add(tuple(sorted((i-b)%97 for i in (0,x,y))))
    hist=Counter(map(ty,orbit))
    check(set(hist)==set(types)|{'36+','36-'})
    check(all(n==(16 if k[:-1]=='36' else 24 if k[:-1]=='2' else 48) for k,n in hist.items()))
    print("centered finite triples:",len(orbit),"types:",len(hist),"type sizes:",dict(sorted(Counter(hist.values()).items())))
    return rows

def canonical(B):
    # ∞ = -1. Anchor at each finite vertex and take lexicographic minimum.
    return min(tuple(sorted((x-b)%97 if x!=-1 else -1 for x in B)) for b in B if b!=-1)

def quotient(rows):
    H={x for x in range(97) if x**3%97==1}
    U={x*x%97 for x in range(1,97)}
    D={2**j%97 for j in range(8)}
    L={x*h%97 for x in D for h in H}
    check(H=={1,35,61} and len(L)==24 and U==L|{-i%97 for i in L})
    def build(scalars,center=True):
        starters=[]
        for a in (15,18):
            for d in D:
                starters.append((-1,)+tuple(d*a*h%97 for h in H))
                starters.append((0,)+tuple((-1 if center else 1)*d*a*h%97 for h in H))
        for j,(quad,_) in enumerate(rows):
            for s in (scalars if j<7 else U):
                starters.append(tuple(x*s%97 for x in quad))
        return Counter(canonical(q) for b in starters for q in combinations(b,3))
    targets={canonical(t) for t in combinations(range(-1,97),3) if 0 in t}
    got=build(L)
    check(len(targets)==1568 and got==Counter(targets))
    print("all 1568 translation orbits including 48 through infinity: multiplicity one")
    # Deliberate defects test orientation and the transversal condition.
    bad=(L-H)|{(-2*h)%97 for h in H}
    check(len(bad)==24 and build(bad)!=got and build(L,False)!=got)
    print("negative controls: repeated opposite class and same sign at both centers detected")
    # Smallest rotational examples: 3-cycle on F3, cyclic Fano triples on F7.
    for p,starts in [(3,[(0,1,2,3)]),(7,[(0,1,3,7),(2,4,5,6)])]:
        blocks={tuple(sorted(p if x==p else (x+b)%p for x in row))
                for row in starts for b in range(p)}
        c=Counter(t for B in blocks for t in combinations(B,3))
        check(c==Counter(combinations(range(p+1),3)))
        print("small case v =",p+1,"distinct blocks =",len(blocks),"triples =",len(c))
    print("PASS")

if __name__=="__main__":
    print("command: python3 -B audit_multiplier.py")
    print("modulus=97, seed=none, exhaustive finite orbit and paper table checks")
    quotient(types())
