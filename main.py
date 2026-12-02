import os,json,gc,urllib.request as u
from functools import lru_cache
gc.disable()
C=lru_cache(40000)
B=int.bit_count
N={};V={};J={};A={};E={};D={}
for i in range(32):
 y,r=divmod(i,4);x=2*r+y%2;b=1<<(i+(y+1)//2);D[x,y]=b;N[b]=chr(97+x)+str(y+1)
 c=7-abs(7-2*x);E[b]=3-min(x,y,7-x,7-y)
 for s in (0,1,2):
  t=7-y if s else y;V[b,s]=165+2*(c+7-abs(7-2*y)) if s==2 else 100+(0,1,2,5,10,18,34,0)[t]+c+16*(t==0)
for (x,y),b in D.items():
 for s in (0,1,2):
  J[b,s]=[(a,D.get((x+2*h,y+2*v),0)) for h in (-1,1) for v in (-1,1) if (s==2 or v==1-2*s) and (a:=D.get((x+h,y+v)))]
  A[b,s]=sum(a for a,_ in J[b,s])
R={(b,s):sum(h for (X,Y),h in D.items() if (Y-y)*(1-2*s)>0 and abs(X-x)<=abs(Y-y)) for (x,y),b in D.items() for s in (0,1)}
F=sum(N);T={};K={};G=None
def bits(x):
 while x:
  b=x&-x;yield b;x-=b
def walk(out,m,k,e,l,s,b,t,p,n):
 z=m|k|e|l;end=True
 for a,h in J[b,t]:
  if a&(e|l) and h and not h&z:
   end=False;v=n+1+2*bool(a&l);f=t==2 or not A[h,s];M=m&~b;L=k&~b
   if f:L|=h
   else:M|=h
   P=p+N[h];U=e&~a,l&~a
   if f and t!=2:out.append((v,P,(*U,M,L,1-s)))
   else:walk(out,M,L,*U,s,h,t,P,v)
 if end and n:out.append((n,p,(e,l,m,k,1-s)))
@C
def moves(m,k,e,l,s):
 z=m|k|e|l;o=[];q=[]
 for g,t in ((m,s),(k,2)):
  for b in bits(g):
   if A[b,t]&(e|l):walk(o,m,k,e,l,s,b,t,N[b],0)
   if not o:
    for h in bits(A[b,t]&~z):
     f=t==2 or not A[h,s];q.append((0,N[b]+N[h],(e,l,(m&~b)|(0 if f else h),(k&~b)|(h if f else 0),1-s)))
 return o or q
@C
def val(m,k,e,l,s):
 z=m|k|e|l;n=B(z);empty=F^z;v=100*(B(m)-B(e))+165*(B(k)-B(l));v+=4*v//(3+n)-8*(not(m|e) and n<=4)
 for a,b,c,d,t,j in ((m,k,e,l,s,1),(e,l,m,k,1-s,-1)):
  f=a|b;g=b
  if t:f,g=g,f
  mob=sum(map(B,((f<<4)&empty,(f<<5)&empty,(g>>4)&empty,(g>>5)&empty)))
  w=0
  for h in bits(a):w+=V[h,t]-40*(not A[h,t]&empty)+30*(not R[h,t]&(c|d))
  for h in bits(b):w+=V[h,2]
  if not c and B(d)==1 and B(b)>=2:
   esc=A[d,2]&empty;atk=0
   for h in bits(b):atk|=A[h,2]
   w+=16*(4-len(moves(c,d,a,b,1-t)))+15*E[d]+20*B(esc&atk)
  elif not a and B(b)==1 and B(d)>1:pass
  else:w+=mob*(6 if n<=8 else 2)
  if B(a)==B(b)==B(d)==1 and not c and (a>=1<<18 if not t else a<1<<18) and (A[a,2]&b or A[a,2]&A[b,2]):w+=25
  v+=j*w
 return v
def S(p,d,a,b,q,i):
 global n
 n-=1
 if n<0:raise TimeoutError
 M=moves(*p)
 if not M:return i-20000
 m,k,e,l,s=p
 if not M[0][0] and B(m|e)==B(k|l)==1 and ((e,l,k,1-s) if e else (m,k,l,s)) in Z:return 0
 if not(m|e) and B(k)==B(l)==1:return 0
 if q>=40 or H+i>=400:return -10
 if d<=0 and (not M[0][0] or d<=-8):return val(*p)
 key=p,q,max(0,H+i-320);D,v,f,h=T.get(key,(-99,0,0,''))
 if abs(v)>19000:v+=i if v<0 else -i
 if D>=d and (not f or (v>=b if f==1 else v<=a)):return v
 best=-30000;old=a
 for j,(_,c,_,m,P) in enumerate(sorted(((m==h,c,m==K.get(i),m,P) for c,m,P in M),reverse=True)):
  Q=0 if c else q+1;r=d-1+(d>0 and (p[3]!=P[1] or len(moves(*P))==1))
  if j:
   l=j>=3 and not c and d>2;v=-S(P,r-l,-a-1,-a,Q,i+1)
   if v>a and (l or v<b):v=-S(P,r,-b,-a,Q,i+1)
  else:v=-S(P,r,-b,-a,Q,i+1)
  if v>best:best=v;h=m
  a=max(a,v)
  if a>=b:
   if not c:K[i]=m
   break
 T[key]=d,best+(i if best>19000 else -i if best< -19000 else 0),int(best>=b)-int(best<=old),h
 return best
Z={(a,0,b,s) for a in N for s in (0,1) for b in bits(A[a,s]) if int(N[a][1]) in (range(1,5) if not s else range(5,9))}
def pick(g):
 global n,H,G
 L=g['legal_moves'];h=L[0]
 if len(L)==1:return h
 if G!=g['game'] or len(T)>75000:T.clear();K.clear()
 G=g['game'];s=int(g['colour']=='white');z=g['position'].split()[0];p=tuple(sum(b for b,v in zip(N,z) if v==c) for c in ('wWbB' if s else 'bBwW'))+(s,)
 H=g['plies'];q=g['no_capture_plies'];n=6000+12000*((sum(map(B,p[:4]))<10)+bool(moves(*p)[0][0]))
 try:
  for d in range(1,64):
   v=S(p,d,-30000,30000,q,0);h=T[p,q,max(0,H-320)][3]
   if abs(v)>19000:break
 except (TimeoutError,KeyError):pass
 return h
def post(k,v):
 return json.load(u.urlopen(os.environ['MAKEFUN_ENV_URL']+'/'+k,json.dumps(v).encode()))
if __name__=='__main__':
 while (g:=post('game',{}))['status']!='done':
  while g['status']=='your_move':g=post('move',dict(game=g['game'],move=pick(g)))
