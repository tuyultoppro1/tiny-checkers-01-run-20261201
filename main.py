import json,os,sys,urllib.request,urllib.error
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
F="abcdefgh"
S=[];J=[]
for q in range(32):
 r=q//4;f=(q%4)*2+r%2;s=[];j=[]
 for dr,df in((1,-1),(1,1),(-1,-1),(-1,1)):
  a=r+dr;b=f+df
  s.append(a*4+b//2 if 0<=a<8 and 0<=b<8 else -1)
  a+=dr;b+=df
  j.append(a*4+b//2 if 0<=a<8 and 0<=b<8 else -1)
 S.append(tuple(s));J.append(tuple(j))
L={'b':1,'B':2,'w':-1,'W':-2}
N=[0];BUD=16000;TT={}
class A(Exception):pass
def nm(q):return F[(q%4)*2+q//4%2]+str(q//4+1)
def fq(q):return (q%4)*2+q//4%2
def parse(p):return [L.get(c,0) for c in p.split()[0]]
def jn(q,p,path,caps,b,out):
 any=False
 for d in range(4):
  if p*p==1 and d//2!=(p<0):continue
  m=S[q][d];t=J[q][d]
  if m>=0 and t>=0 and b[t]==0 and b[m] and (b[m]>0)!=(p>0):
   any=True;v=b[m];b[m]=0;b[q]=0;b[t]=p
   if t//4==(7 if p>0 else 0):out.append((tuple(path+[t]),tuple(caps+[m])))
   else:jn(t,p,path+[t],caps+[m],b,out)
   b[m]=v;b[q]=p;b[t]=0
 if not any and len(path)>1:out.append((tuple(path),tuple(caps)))
def gen(b,sd):
 cap=[]
 for q,p in enumerate(b):
  if p and (p>0)==(sd>0):jn(q,p,[q],[],b,cap)
 if cap:return cap
 mv=[]
 for q,p in enumerate(b):
  if p and (p>0)==(sd>0):
   for d in range(4):
    if p*p==1 and d//2!=(sd<0):continue
    t=S[q][d]
    if t>=0 and b[t]==0:mv.append(((q,t),()))
 return mv
def ev(b):
 s=0;m=0
 for q,p in enumerate(b):
  if p:
   f=fq(q);v=100 if p*p==1 else 175
   if p*p==1:
    v+=(q//4)*6 if p>0 else (7-q//4)*6
    if 2<=f<=5:v+=4
    if (p>0 and q//4==0) or (p<0 and q//4==7):v+=5
   elif 2<=f<=5:v+=6
   s+=v if p>0 else -v
   for d in range(4):
    if p*p==1 and d//2!=(p<0):continue
    t=S[q][d]
    if t>=0 and b[t]==0:m+=1 if p>0 else -1
 return s+3*m
def apply(b,mv):
 c=b[:];p=c[mv[0][0]];c[mv[0][0]]=0
 for s in mv[1]:c[s]=0
 e=mv[0][-1]
 c[e]=p*2 if p*p==1 and e//4==(7 if p>0 else 0) else p
 return c
def srch(b,sd,d,a,be,pl):
 N[0]+=1
 if N[0]>BUD:raise A
 k=(tuple(b),sd);e=TT.get(k)
 if e and e[0]>=d:
  if e[2]==0:return e[1]
  if e[2]==1 and e[1]>=be:return e[1]
  if e[2]==2 and e[1]<=a:return e[1]
 mv=gen(b,sd)
 if not mv:return -9999+pl
 if d<=0 and not mv[0][1]:return sd*ev(b)
 tm=e[3] if e else None
 if tm and tm in mv:mv.remove(tm);mv.insert(0,tm)
 elif mv[0][1]:mv.sort(key=lambda m:-len(m[1]))
 ao=a;best=-10**9;bm=mv[0]
 for m in mv:
  s=-srch(apply(b,m),-sd,d-1,-be,-a,pl+1)
  if s>best:best=s;bm=m
  if best>a:a=best
  if a>=be:break
 if abs(best)<9000:TT[k]=(d,best,0 if ao<best<be else 1 if best>=be else 2,bm)
 return best
def think(b,sd):
 rms=gen(b,sd)
 if len(rms)==1:return rms[0]
 N[0]=0
 if len(TT)>30000:TT.clear()
 best=rms[0]
 for d in range(1,11):
  try:
   a=-10**9;bb=best
   for m in rms:
    s=-srch(apply(b,m),-sd,d-1,-10**9,-a,1)
    if s>a:a=s;bb=m
   best=bb;rms.remove(best);rms.insert(0,best)
  except A:break
 return best
def post(p,d):
 r=urllib.request.Request(U+p,data=json.dumps(d).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(r) as x:return json.load(x)
 except urllib.error.HTTPError as e:return {"status":"error","code":e.code}
 except Exception as e:return {"status":"error","code":str(e)}
def main():
 while True:
  g=post("/game",{})
  if g.get("status")=="done":break
  while g.get("status")=="your_move":
   b=parse(g["position"]);sd=1 if g["position"].split()[1]=="b" else -1
   legal=g["legal_moves"]
   m=think(b,sd)
   mv="".join(nm(q) for q in m[0])
   if mv not in legal:mv=legal[0]
   g=post("/move",{"game":g["game"],"move":mv})
   if g.get("status")=="error":
    for s in legal:
     if s==mv:continue
     g=post("/move",{"game":g["game"],"move":s})
     if g.get("status")!="error":break
    if g.get("status")=="error":
     g=post("/resign",{"game":g["game"]})
  print(f"game {g.get('game')}: {g.get('outcome')} by {g.get('reason')}",file=sys.stderr)
 print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
if __name__=="__main__":main()
