import json,os,sys,urllib.request
E=os.environ["MAKEFUN_ENV_URL"]
F="abcdefgh"
NM=[F[(i%4)*2+(i//4)%2]+str(i//4+1) for i in range(32)]
IX={n:i for i,n in enumerate(NM)}
def sq(f,r):
 return r*4+(f//2) if 0<=f<8 and 0<=r<8 and (f+r)%2==0 else -1
ST=[];JP=[]
for i in range(32):
 f=(i%4)*2+(i//4)%2;r=i//4;s=[];j=[]
 for df,dr in ((-1,1),(1,1),(-1,-1),(1,-1)):
  s.append(sq(f+df,r+dr));j.append(sq(f+2*df,r+2*dr))
 ST.append(s);JP.append(j)
# pieces: 1 black man 2 black king 3 white man 4 white king; side 0 black 1 white
def col(p): return 0 if p<3 else 1
def gen(b,side):
 caps=[];steps=[]
 for i,p in enumerate(b):
  if not p or col(p)!=side: continue
  king=p%2==0
  dirs=range(4) if king else ((0,1) if side==0 else (2,3))
  for d in dirs:
   m=ST[i][d];l=JP[i][d]
   if m>=0 and b[m] and col(b[m])!=side and l>=0 and not b[l]:
    caps.append((i,m,l))
   elif m>=0 and not b[m]: steps.append((i,m))
 if caps:
  out=[]
  def dfs(bd,at,path):
   p=bd[at];king=p%2==0
   dirs=range(4) if king else ((0,1) if side==0 else (2,3))
   anyj=False
   for d in dirs:
    m=ST[at][d];l=JP[at][d]
    if m>=0 and bd[m] and col(bd[m])!=side and l>=0 and not bd[l]:
     anyj=True
     nb=bd[:];nb[at]=0;nb[m]=0
     far=7 if side==0 else 0
     if not king and l//4==far:
      nb[l]=p+1;out.append(tuple(path+[l]))
     else:
      nb[l]=p;dfs(nb,l,path+[l])
   if not anyj and len(path)>1: out.append(tuple(path))
  starts=sorted(set(c[0] for c in caps))
  for s0 in starts: dfs(b,s0,[s0])
  return out
 return [(a,c) for a,c in steps]
def apply(b,mv):
 nb=b[:];p=nb[mv[0]];nb[mv[0]]=0
 for a,c in zip(mv,mv[1:]):
  if abs(c-a)>5 or abs((c//4)-(a//4))==2:
   mid=(a+c)//2
   # midpoint square: average file/rank
   fa=(a%4)*2+(a//4)%2;ra=a//4;fc=(c%4)*2+(c//4)%2;rc=c//4
   nb[sq((fa+fc)//2,(ra+rc)//2)]=0
 far=7 if col(p)==0 else 0
 if p%2==1 and mv[-1]//4==far: p+=1
 nb[mv[-1]]=p
 return nb
VAL=(0,100,300,-100,-300)
def ev(b):
 s=0;n=0
 for i,p in enumerate(b):
  if not p: continue
  n+=1;r=i//4;f=(i%4)*2+r%2
  v=VAL[p]
  if p==1: v+=r*5+(4 if 2<=f<=5 else 0)
  elif p==3: v-=(7-r)*5+(4 if 2<=f<=5 else 0)
  elif p==2: v+=3
  else: v-=3
  s+=v
 return s*(28-n)//20 if n<20 else s
TT={};nodes=0;CAP=14000;AB=False
def search(b,side,depth,al,be):
 global nodes,AB
 nodes+=1
 if nodes>CAP: AB=True;return ev(b) if side==0 else -ev(b)
 key=(bytes(b),side)
 hit=TT.get(key)
 if hit and hit[0]>=depth: return hit[1]
 ms=gen(b,side)
 if not ms: return -100000-depth
 if depth<=0:
  if len(ms[0])<3 and abs((ms[0][1]//4)-(ms[0][0]//4))<2:
   return ev(b) if side==0 else -ev(b)
 if hit and hit[2] in ms: ms.remove(hit[2]);ms.insert(0,hit[2])
 else: ms.sort(key=lambda m:(-len(m),-(m[-1]//4) if side==0 else m[-1]//4))
 best=-10**9;bm=ms[0]
 for mv in ms:
  v=-search(apply(b,mv),1-side,depth-1,-be,-al)
  if AB: return best
  if v>best: best=v;bm=mv
  if v>al: al=v
  if al>=be: break
 TT[key]=(depth,best,bm)
 return best
def choose(pos,legal):
 parts=pos.split();board=[{".":0,"b":1,"B":2,"w":3,"W":4}[c] for c in parts[0]]
 side=0 if parts[1]=="b" else 1
 if len(legal)==1: return legal[0]
 global nodes,CAP,TT,AB
 TT={};nodes=0;CAP=14000;best=legal[0]
 for depth in range(2,15):
  AB=False;cur=None;curv=-10**9;al=-10**9
  for mv in legal:
   path=tuple(IX[mv[i:i+2]] for i in range(0,len(mv),2))
   v=-search(apply(board,path),1-side,depth-1,-10**9,-al)
   if AB: break
   if v>curv: curv=v;cur=mv
   if v>al: al=v
  if AB or cur is None: break
  best=cur
 return best
def post(p,body):
 r=urllib.request.Request(E+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 return json.load(urllib.request.urlopen(r))
while True:
 g=post("/game",{})
 if g["status"]=="done": break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
