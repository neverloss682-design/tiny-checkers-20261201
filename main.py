import json,os,http.client as H
U=os.environ["MAKEFUN_ENV_URL"]
N=20000
F="abcdefgh"
RK=[i//4 for i in range(32)]
FL=[(i%4)*2+(i//4)%2 for i in range(32)]
RB=[0,1,2,3,3,2,1,0]
def S(r,f):
 return r*4+f//2 if 0<=r<8 and 0<=f<8 and (r+f)%2==0 else -1
NB=[];JB=[]
for s in range(32):
 r,f=RK[s],FL[s];a=[];b=[]
 for dr,df in((1,-1),(1,1),(-1,-1),(-1,1)):
  d=S(r+dr,f+df);l=S(r+2*dr,f+2*df)
  if d>=0:a.append((d,dr))
  if d>=0 and l>=0:b.append((d,l,dr))
 NB.append(tuple(a));JB.append(tuple(b))
TT={}
class A(Exception):pass
nn=0
def ev(b):
 s=0
 for i,p in enumerate(b):
  if p==1:s+=100+6*RK[i]+2*RB[FL[i]]+(5 if i<4 else 0)
  elif p==2:s+=175+2*RB[FL[i]]+RB[RK[i]]
  elif p==3:s-=100+6*(7-RK[i])+2*RB[FL[i]]+(5 if i>=28 else 0)
  elif p==4:s-=175+2*RB[FL[i]]+RB[RK[i]]
 return s
def jp(b,s,p,sd,path,caps,out):
 for m,l,dr in JB[s]:
  q=b[m]
  if q and (q<3)!=(p<3) and b[l]==0 and (p%2==0 or (dr>0)==(sd==0)):
   b[s]=0;b[m]=0;b[l]=p
   np=path+(l,);nc=caps+((m,q),)
   if p%2==1 and ((p<3 and l>=28) or (p>2 and l<4)):out.append((np,nc))
   else:
    n0=len(out);jp(b,l,p,sd,np,nc,out)
    if len(out)==n0:out.append((np,nc))
   b[m]=q;b[l]=0;b[s]=p
def gen(b,sd):
 lo=1+2*sd;cp=[];mv=[]
 for s in range(32):
  p=b[s]
  if lo<=p<=lo+1:
   jp(b,s,p,sd,(s,),(),cp)
   for d,dr in NB[s]:
    if b[d]==0 and (p%2==0 or (dr>0)==(sd==0)):mv.append(((s,d),()))
 return cp if cp else mv
def ap(b,m):
 pth,cp=m;p=b[pth[0]];b[pth[0]]=0
 for c,_ in cp:b[c]=0
 b[pth[-1]]=p+1 if p%2==1 and ((p<3 and pth[-1]>=28) or (p>2 and pth[-1]<4)) else p
 return p
def un(b,m,p):
 pth,cp=m;b[pth[-1]]=0;b[pth[0]]=p
 for c,q in cp:b[c]=q
def sr(b,sd,d,al,be,nc):
 global nn
 if nc>=40:return 0
 nn+=1
 if nn>N:raise A
 mv=gen(b,sd)
 if not mv:return -9999
 if d<=0 and not mv[0][1]:return ev(b) if sd==0 else -ev(b)
 k=(bytes(b),sd,nc);e=TT.get(k);oa=al
 if e and e[0]>=d:
  if e[2]==0:return e[1]
  if e[2]==1:al=max(al,e[1])
  else:be=min(be,e[1])
  if al>=be:return e[1]
 if e and e[3] in mv:mv=[e[3]]+[m for m in mv if m!=e[3]]
 bs=-10**9;bm=None;fl=2
 for m in mv:
  p=ap(b,m)
  try:v=-sr(b,1-sd,d-1,-be,-al,0 if m[1] else nc+1)
  finally:un(b,m,p)
  if v>bs:bs=v;bm=m
  if bs>al:al=bs
  if al>=be:fl=1;break
 else:fl=0
 if bs<=oa:fl=2
 if len(TT)>300000:TT.clear()
 TT[k]=(d,bs,fl,bm)
 return bs
def best(b,sd,nc):
 global nn
 mv=gen(b,sd)
 if len(mv)==1:return mv[0]
 nn=0;bm=mv[0]
 for d in range(1,10):
  try:
   al=-10**9;nb=bm
   for m in mv:
    p=ap(b,m)
    try:v=-sr(b,1-sd,d-1,-10**9,-al,0 if m[1] else nc+1)
    finally:un(b,m,p)
    if v>al:al=v;nb=m
   bm=nb
  except A:break
 return bm
def ms(m):
 return "".join(F[FL[s]]+str(RK[s]+1) for s in m[0])
def bd(pos):
 f=pos.split();return [".bBwW".find(c) for c in f[0]],0 if f[1]=='b' else 1,int(f[2])
def greedy(legal):
 return min(legal,key=lambda v:-sum(1 for i in range(2,len(v),2) if abs(int(v[i+1])-int(v[i-1]))==2))
def main():
 ho,po=U[7:].rsplit(":",1)
 c=[H.HTTPConnection(ho,int(po))]
 def post(path,body):
  for _ in range(2):
   try:
    c[0].request("POST",path,json.dumps(body),{"content-type":"application/json"})
    r=c[0].getresponse();d=json.load(r);return r.status,d
   except Exception:
    c[0]=H.HTTPConnection(ho,int(po))
  raise RuntimeError("env unreachable")
 while True:
  _,g=post("/game",{})
  if g.get("status")=="done":break
  while g.get("status")=="your_move":
   try:
    b,sd,nc=bd(g["position"]);mv=ms(best(b,sd,nc))
   except Exception:
    mv=greedy(g["legal_moves"])
   st,g=post("/move",{"game":g["game"],"move":mv})
   if st==400:
    st,g=post("/move",{"game":g["game"],"move":g["legal_moves"][0]})
   if st>=400:raise RuntimeError(f"move refused {st} {g}")
  print(f"game {g['game']}: {g.get('outcome')} by {g.get('reason')}",flush=True)
 print("done",flush=True)
if __name__=="__main__":main()
