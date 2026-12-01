import json,os,sys,urllib.request as u
E=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
def P(p,b):
 r=u.Request(E+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 try:
  with u.urlopen(r) as x:return json.load(x)
 except Exception as e:sys.exit(p+str(e))
D=(9,7,-7,-9)
PM=[0]*64;PK=[0]*64
for i in range(64):
 r,f=i>>3,i&7
 if (r+f)%2==0:
  PM[i]=8*r+(3 if 1<f<6 else 0)+(5 if r==0 else 0)+(12 if r>4 else 0)
  PK[i]=(3 if 1<f<6 else 0)+(3 if 1<r<6 else 0)
def ok(i,d):return 0<=i+d<64 and((i&7)<7 if d in(9,-7)else(i&7)>0)
def ds(p,s):return D if abs(p)==2 else(D[:2]if s>0 else D[2:])
def jumps(B,i,s,h):
 o=[];p=B[i]
 for d in ds(p,s):
  m=i+d
  if not ok(i,d)or B[m]*s>=0:continue
  l=m+d
  if not ok(m,d)or B[l]:continue
  q=B[m];B[m]=0;B[i]=0;B[l]=p
  if abs(p)==1 and((s>0 and l>55)or(s<0 and l<8)):o.append(h+[l])
  else:
   z=jumps(B,l,s,h+[l]);o+=z if z else[h+[l]]
  B[i]=p;B[m]=q;B[l]=0
 return o
def moves(B,s):
 c=[]
 for i,p in enumerate(B):
  if p*s>0:c+=jumps(B,i,s,[i])
 if c:return c
 o=[]
 for i,p in enumerate(B):
  if p*s>0:
   for d in ds(p,s):
    j=i+d
    if ok(i,d)and not B[j]:o.append([i,j])
 return o
def apply(B,m,s):
 B=B[:];i=m[0];p=B[i];B[i]=0
 for a,b in zip(m,m[1:]):
  if abs(b-a)>9:B[(a+b)//2]=0
 j=m[-1]
 if abs(p)==1 and((s>0 and j>55)or(s<0 and j<8)):p*=2
 B[j]=p;return B
def score(B):
 t=0;n=0
 for i,p in enumerate(B):
  if p:
   n+=1;v=100 if abs(p)==1 else 160
   t+=(v+(PM[i] if abs(p)==1 else PK[i]))if p>0 else-(v+(PM[63-i] if abs(p)==1 else PK[63-i]))
 if t>0:t+=(24-n)*3
 elif t<0:t-=(24-n)*3
 return t
N=0;L=16000;T={};K={}
def key(B,m,s):
 v=0
 for a,b in zip(m,m[1:]):
  if abs(b-a)>9:
   q=B[(a+b)//2];v+=100 if abs(q)==1 else 160
 p=B[m[0]];W=PM if abs(p)==1 else PK
 j=m[-1];i=m[0]
 g=(W[j]-W[i])if s>0 else(W[63-j]-W[63-i])
 return(-v,-g)
M=100000
class A(Exception):pass
def qsearch(B,s,a,b,q,y):
 global N;N+=1
 if N>L:raise A
 ms=moves(B,s)
 if not ms:return-(M-y)
 x=s*score(B)
 if x>=b:return b
 if x>a:a=x
 if q<=0:return a
 for m in ms:
  if abs(m[1]-m[0])<10:continue
  x=-qsearch(apply(B,m,s),-s,-b,-a,q-1,y+1)
  if x>=b:return b
  if x>a:a=x
 return a
def search(B,s,d,a,b,y):
 global N;N+=1
 if N>L:raise A
 if d<=0:return qsearch(B,s,a,b,10,y)
 k=(tuple(B),s,d);e=T.get(k)
 if e:
  sc,fl,mv=e
  if fl==0:return sc
  if fl==1 and sc>=b:return sc
  if fl==2 and sc<=a:return sc
 else:mv=None
 ms=moves(B,s)
 if not ms:return-(M-y)
 if mv and mv in ms:ms.remove(mv);ms.insert(0,mv)
 else:ms.sort(key=lambda m:key(B,m,s))
 j=1
 for q in K.get(y,()):
  if q in ms:ms.remove(q);ms.insert(j,q);j+=1
 ao=a;bs=-M-1;bm=ms[0]
 for m in ms:
  x=-search(apply(B,m,s),-s,d-1,-b,-a,y+1)
  if x>bs:bs=x;bm=m
  if x>a:a=x
  if a>=b:
   if abs(m[1]-m[0])<10:K[y]=[m]+K.get(y,[])[:1]
   break
 T[k]=(bs,2 if bs<=ao else(1 if bs>=b else 0),bm)
 if len(T)>300000:T.clear()
 return bs
def choose(B,s):
 ms=moves(B,s)
 if len(ms)==1:return ms[0]
 global N;N=0
 bm=ms[0]
 try:
  for d in range(1,14):
   a=-M;b=M;bs=-M-1;best=bm
   if bm in ms:ms.remove(bm);ms.insert(0,bm)
   for m in ms:
    x=-search(apply(B,m,s),-s,d-1,-b,-a,1)
    if x>bs:bs=x;best=m
    if x>a:a=x
   bm=best
 except A:pass
 return bm
def parse(pos):
 f=pos.split();B=[0]*64
 for i,c in enumerate(f[0]):
  r=i>>2;B[r*8+(i&3)*2+(r&1)]=(0,1,2,-1,-2)[".bBwW".index(c)]
 return B,1 if f[1]=="b" else-1
def nm(m):return"".join("abcdefgh"[x&7]+str((x>>3)+1)for x in m)
def main():
 while 1:
  g=P("/game",{})
  if g["status"]=="done":break
  while g["status"]=="your_move":
   B,s=parse(g["position"])
   g=P("/move",{"game":g["game"],"move":nm(choose(B,s))})
  print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
 print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
if __name__=="__main__":main()
