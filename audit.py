from engine import *
from benchmark import scenario
from collections import deque
from itertools import product
import csv, math
from pathlib import Path

def reachable(s,a,b):
    q=deque([a]); seen={a}
    while q:
        p=q.popleft()
        if p==b:return True
        for dx,dy in MOVES:
            n=p[0]+dx,p[1]+dy
            if s.free(n) and n not in seen:seen.add(n);q.append(n)
    return False

def exact(s):
    q=deque([(s.starts,0)]); seen={s.starts}
    while q:
        state,t=q.popleft()
        if state==s.goals:return t
        opts=[[p]+[(p[0]+dx,p[1]+dy) for dx,dy in MOVES if s.free((p[0]+dx,p[1]+dy))] for p in state]
        for nxt in product(*opts):
            if nxt in seen or len(set(nxt))!=len(nxt) or any(nxt[i]==state[j] and nxt[j]==state[i] for i,j in combinations(range(len(state)),2)):continue
            seen.add(nxt);q.append((nxt,t+1))
    return None

def main():
    rows=list(csv.DictReader(open('results/benchmark_time.csv'))); failures=[r for r in rows if r['mode']=='multi' and r['success']=='0']; disconnected=0
    for r in failures:
        s=scenario(int(r['size']),int(r['agents']),float(r['density']),int(r['seed'])); disconnected+=not all(reachable(s,a,b) for a,b in zip(s.starts,s.goals))
    print('multi failures',len(failures),'disconnected',disconnected,'remaining',len(failures)-disconnected)
    out=[]
    for size in (3,4):
        for density in (0,.25):
            for seed in range(30):
                s=scenario(size,2,density,seed); opt=exact(s)
                for mode in ('independent','fixed','far','near','multi'):
                    r=solve(s,mode,horizon=4*size,trials=4); out.append(dict(size=size,density=density,seed=seed,mode=mode,optimum=opt,success=int(r.success),makespan=r.makespan))
    with open('results/exact.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
    for mode in ('independent','fixed','far','near','multi'):
        a=[r for r in out if r['mode']==mode]; b=[r for r in a if r['success']]; print(mode,'solvable',sum(r['optimum'] is not None for r in a),'success',len(b),'optimal',sum(r['makespan']==r['optimum'] for r in b),'mean gap',sum(r['makespan']-r['optimum'] for r in b)/len(b))
    for mode in ('independent','fixed','far','near','multi'):
        a=[r for r in rows if r['mode']==mode]; n=len(a); p=sum(int(r['success']) for r in a)/n; z=1.96; c=(p+z*z/(2*n))/(1+z*z/n); h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n); print(mode,'Wilson',round(100*(c-h),2),round(100*(c+h),2))
if __name__=='__main__':main()
