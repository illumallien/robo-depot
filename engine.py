from dataclasses import dataclass
from heapq import heappush, heappop
from itertools import combinations
from random import Random
from time import perf_counter

MOVES=((1,0),(-1,0),(0,1),(0,-1))
def distance(a,b): return abs(a[0]-b[0])+abs(a[1]-b[1])
@dataclass(frozen=True)
class Scenario:
    width:int
    height:int
    walls:frozenset
    starts:tuple
    goals:tuple
    def free(self,p): return 0<=p[0]<self.width and 0<=p[1]<self.height and p not in self.walls
    def check(self):
        if not self.starts or len(self.starts)!=len(self.goals) or len(set(self.starts))!=len(self.starts) or len(set(self.goals))!=len(self.goals) or not all(map(self.free,self.starts+self.goals)): raise ValueError('Scenario invalide')

def position(path,t): return path[min(t,len(path)-1)]
def conflicts(paths):
    out=[]
    if not paths or not all(paths): return out
    for t in range(max(map(len,paths))):
        for i,j in combinations(range(len(paths)),2):
            a,b=position(paths[i],t),position(paths[j],t)
            if a==b: out.append((t,i,j,'sommet'))
            elif t and a==position(paths[j],t-1) and b==position(paths[i],t-1): out.append((t,i,j,'arete'))
    return out

def valid(s,paths):
    return len(paths)==len(s.starts) and all(p and p[0]==a and p[-1]==b and all(map(s.free,p)) and all(distance(x,y)<=1 for x,y in zip(p,p[1:])) for p,a,b in zip(paths,s.starts,s.goals)) and not conflicts(paths)

class Reservations:
    def __init__(self): self.vertices=set(); self.edges=set(); self.holds={}; self.latest={}
    def add(self,path):
        for t,p in enumerate(path): self.vertices.add((p,t)); self.latest[p]=max(t,self.latest.get(p,-1))
        self.edges.update((a,b,t) for t,(a,b) in enumerate(zip(path,path[1:])))
        self.holds[path[-1]]=len(path)-1
    def blocked(self,a,b,t): return (b,t+1) in self.vertices or (b,a,t) in self.edges or self.holds.get(b,float('inf'))<=t+1
    def safe_goal(self,p,t): return p not in self.holds and self.latest.get(p,-1)<=t

def astar(s,start,goal,res=None,horizon=160):
    timed=res is not None; root=(start,0) if timed else start
    queue=[(distance(start,goal),0,root)]; costs={root:0}; parents={root:None}; expanded=0
    while queue:
        _,g,key=heappop(queue)
        if costs[key]!=g: continue
        p=key[0] if timed else key; expanded+=1
        if p==goal and (not timed or res.safe_goal(p,g)):
            path=[]
            while key is not None: path.append(key[0] if timed else key); key=parents[key]
            return path[::-1],expanded
        if timed and g>=horizon: continue
        for dx,dy in MOVES+(((0,0),) if timed else ()):
            n=(p[0]+dx,p[1]+dy)
            if not s.free(n) or (timed and res.blocked(p,n,g)): continue
            nk=(n,g+1) if timed else n
            if g+1>=costs.get(nk,float('inf')): continue
            costs[nk]=g+1; parents[nk]=key; heappush(queue,(g+1+distance(n,goal),g+1,nk))
    return [],expanded

@dataclass
class Result:
    paths:list
    expanded:int
    ms:float
    success:bool
    collisions:list
    attempts:int
    @property
    def makespan(self): return max(map(len,self.paths),default=1)-1 if self.success else None
    @property
    def cost(self): return sum(len(p)-1 for p in self.paths) if self.success else None

def solve(s,mode='multi',horizon=160,seed=42,trials=8):
    s.check(); begin=perf_counter(); n=len(s.starts); ids=list(range(n)); expanded=0; attempts=0; best=None
    orders=[ids]
    if mode=='far': orders=[sorted(ids,key=lambda i:-distance(s.starts[i],s.goals[i]))]
    elif mode=='near': orders=[sorted(ids,key=lambda i:distance(s.starts[i],s.goals[i]))]
    elif mode=='multi':
        orders += [ids[::-1],sorted(ids,key=lambda i:-distance(s.starts[i],s.goals[i])),sorted(ids,key=lambda i:distance(s.starts[i],s.goals[i]))]; rng=Random(seed)
        for _ in range(trials): orders.append(rng.sample(ids,n))
    elif mode not in ('fixed','independent'): raise ValueError(mode)
    seen=set(); last=[]
    for order in orders:
        if tuple(order) in seen: continue
        seen.add(tuple(order)); attempts+=1; res=Reservations(); paths=[[] for _ in ids]
        for i in order:
            p,e=astar(s,s.starts[i],s.goals[i],None if mode=='independent' else res,horizon); expanded+=e; paths[i]=p
            if not p: break
            res.add(p)
        last=paths
        if valid(s,paths):
            score=(max(map(len,paths)),sum(map(len,paths)))
            if best is None or score<best[0]: best=(score,paths)
    paths=best[1] if best else last if mode=='independent' and all(last) else []
    return Result(paths,expanded,(perf_counter()-begin)*1000,best is not None,conflicts(paths),attempts)

def preset(kind=0):
    w,h=15,11; walls={(x,y) for x in range(w) for y in range(h) if x in (0,w-1) or y in (0,h-1) or (kind!=1 and x%2==0 and y%2==0)}
    if kind==2: walls.update((7,y) for y in range(1,10) if y!=5)
    return Scenario(w,h,frozenset(walls),((1,1),(13,1),(1,9),(13,9)),((13,9),(1,9),(13,1),(1,1)))
