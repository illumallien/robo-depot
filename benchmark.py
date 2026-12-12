import csv, random, argparse, tracemalloc
from pathlib import Path
from engine import Scenario, solve

def scenario(size,n,density,seed):
    rng=random.Random(seed); cells=[(x,y) for x in range(size) for y in range(size)]; points=rng.sample(cells,2*n); rest=[p for p in cells if p not in points]; walls=rng.sample(rest,min(len(rest),int(size*size*density))); return Scenario(size,size,frozenset(walls),tuple(points[:n]),tuple(points[n:]))
def main():
    p=argparse.ArgumentParser(); p.add_argument('--repeats',type=int,default=3); p.add_argument('--memory',action='store_true'); p.add_argument('--output',type=Path,default=Path('results/benchmark.csv')); args=p.parse_args(); rows=[]
    if args.repeats < 1: p.error('--repeats doit être positif')
    for size in (10,20,30):
        for n in (2,5,10,20):
            for density in (0,.15,.30):
                for seed in range(args.repeats):
                    s=scenario(size,n,density,seed)
                    for mode in ('independent','fixed','far','near','multi'):
                        if args.memory: tracemalloc.start()
                        r=solve(s,mode,horizon=4*size,trials=4)
                        peak=tracemalloc.get_traced_memory()[1] if args.memory else None
                        if args.memory: tracemalloc.stop()
                        rows.append(dict(size=size,agents=n,density=density,seed=seed,mode=mode,success=int(r.success),ms=r.ms,expanded=r.expanded,makespan=r.makespan,soc=r.cost,vertex=sum(c[-1]=='sommet' for c in r.collisions) if r.paths else None,edge=sum(c[-1]=='arete' for c in r.collisions) if r.paths else None,attempts=r.attempts,peak_bytes=peak))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
    print(len(rows),'experiences')
if __name__=='__main__': main()
