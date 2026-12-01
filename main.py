import json,os,sys,urllib.request
E=os.environ["MAKEFUN_ENV_URL"];F="abcdefgh"
def P(p,b):
 r=urllib.request.Request(E+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 return json.load(urllib.request.urlopen(r))
def bd(s):
 b={}
 f=s.split()[0]
 for i,c in enumerate(f):
  rk=i//4;fl=(i%4)*2+rk%2;b[F[fl]+str(rk+1)]=c
 return b
def sq(m):return[m[i:i+2]for i in range(0,len(m),2)]
def gen(b,s):
 # s: side to move 'b'/'w'; b: dict sq->piece
  other='w' if s=='b' else 'b'
  dirs={'b':[(1,1),(-1,1)],'w':[(1,-1),(-1,-1)]}
  kd=[(1,1),(-1,1),(1,-1),(-1,-1)]
  caps=[]
  def caps_from(sq0,p,b):
   out=[]
   if p.isupper():
    D=kd
   else:
    D=dirs[p]
   for df,dr in D:
    f=F.index(sq0[0])+df;r=int(sq0[1])+dr
    if 0<=f<8 and 1<=r<9:
     t=F[f]+str(r)
     q=b.get(t)
     if q and q.lower()==other:
      f2=f+df;r2=r+dr
      if 0<=f2<8 and 1<=r2<9 and b.get(F[f2]+str(r2))=='.':
       out.append((sq0,t,F[f2]+str(r2)))
   return out
  def rec(path,b):
   cur=caps_from(path[-1],b[path[-1]],b)
   ext=False
   out=[]
   for frm,over,to in cur:
    p=b[frm];nb=dict(b);del nb[frm];nb[over]='.';nb[to]=p
    # crowning ends move
    crown = p=='b' and to[1]=='8' or p=='w' and to[1]=='1'
    np = p.upper() if crown else p
    nb[to]=np
    if crown:
     out.append(path+[to])
    else:
     r2=rec(path+[to],nb)
     if r2: out.extend(r2)
     else: out.append(path+[to])
    ext=True
   return out if ext else []
  for s0,p in b.items():
   if p=='.' or p.lower()!=s:continue
   for path in rec([s0],b):
    caps.append(''.join(path))
  if caps:return caps
  mv=[]
  for s0,p in b.items():
   if p=='.' or p.lower()!=s:continue
   D=kd if p.isupper() else dirs[p]
   for df,dr in D:
    f=F.index(s0[0])+df;r=int(s0[1])+dr
    if 0<=f<8 and 1<=r<9:
     t=F[f]+str(r)
     if b.get(t)=='.':mv.append(s0+t)
  return mv
def app(b,m):
 path=sq(m);b=dict(b);p=b[path[0]];b[path[0]]='.'
 i=0
 while i<len(path)-1:
  frm=path[i];to=path[i+1]
  if abs(int(to[1])-int(frm[1]))==2 and abs(F.index(to[0])-F.index(frm[0]))==2:
   mf=(F.index(frm[0])+F.index(to[0]))//2;mr=(int(frm[1])+int(to[1]))//2
   b[F[mf]+str(mr)]='.'
  i+=1
 b[path[-1]]=p
 if p=='b' and path[-1][1]=='8':b[path[-1]]='B'
 if p=='w' and path[-1][1]=='1':b[path[-1]]='W'
 return b

def ev(b,me):
 s=0
 for q,p in b.items():
  if p=='.':continue
  v=100
  if p.isupper():v=160
  elif p=='b':v+=int(q[1])
  elif p=='w':v+=9-int(q[1])
  if p=='b':v+=(int(q[1])-5)*2
  if p=='w':v+=(5-int(q[1]))*2
  r=F.index(q[0]);v+=(min(r,7-r)-min(int(q[1])-1,8-int(q[1])))
  s+= v if p.lower()==me else -v
 return s

def search(b,s,me,depth):
 a=-1e9;bm=None
 for m in gen(b,s):
  v=-neg(app(b,m),'w' if s=='b' else 'b',me,depth-1,-1e9,-a)
  if v>a:a=v;bm=m
 return bm
def neg(b,s,me,d,a,bta):
 ms=gen(b,s)
 if not ms:return -1e6 if s==me else 1e6
 if d<=0:return ev(b,me)
 for m in ms:
  v=-neg(app(b,m),'w' if s=='b' else 'b',me,d-1,-bta,-a)
  if v>a:a=v
  if a>=bta:break
 return a

me=None
g=P("/game",{})
while g.get("status")!="done":
 if g["status"]=="your_move":
  pos=g["position"];b=bd(pos);s=pos.split()[1]
  me=s
  d=6
  m=search(b,s,me,d)
  g=P("/move",{"game":g["game"],"move":m or g["legal_moves"][0]})
 else:
  print(g["outcome"],file=sys.stderr)
  g=P("/game",{})
print("done",g.get("wins"),g.get("draws"),g.get("losses"),file=sys.stderr)
