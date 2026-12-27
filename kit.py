from math import *
import random, numpy as np
random.seed(1670)
R=random.uniform; pick=random.choice; D=pi/2
mats={}; units={}; smooth={}; places=[]; group='01  ·  City walls'
def mat(k,h,tex=-1,s=1,rough=.66,metal=0):
 mats[k]=(tuple(i/255 for i in bytes.fromhex(h)),tex,s,rough,metal);return k
maps='red_sandstone_wall red_sandstone_pavement marble_01 marble_rock_01 sparse_grass park_dirt old_sandstone_02 flora tile carpet scroll'.split()
a=mat('Dholpur','ad5840',0,3.1);b=mat('Agra','a84f37',6,1.37);c=mat('Ochre','d48455',6,1.75)
w=mat('Makrana','ede9df',2,2.6,.23);iv=mat('Lime','e5c79c',6,3);dk=mat('Slate','342629',6,1.5)
g=mat('Gilding','ffb747',-1,1,.27,.79);cu=mat('Gilt copper','e99745',-1,1,.34,.71);si=mat('Chased silver','dbd4c2',-1,1,.34,.58)
rd=mat('Flagstone','b86f51',1,3.8);ma=mat('Paving','ded8cd',2,2,.25)
dirt=mat('Loam','b99161',5,6);grass=mat('Meadow','7d8c40',4,4.5);water=mat('Canal','367d79',-1,1,.13)
ja=mat('Jade','21645b');la=mat('Lapis','20334e');ruby=mat('Carnelian','981f16');wood=mat('Teak','643924',6,.7)
fl=mat('Parchin kari','ffffff',7,1,.33);tile=mat('Lacunar','ffffff',8,.64,.38,.28);car=mat('Lahore pile','ffffff',9,2.4);sc=mat('Vines','ffffff',10,.85,.4,.2)
leaf=[mat('Foliage'+str(i),t) for i,t in enumerate(['465924','586826','778530','34491d','8f9b38','213e21'])]
silk=[mat('Jama'+str(i),t) for i,t in enumerate(['ba4423','da9127','24625c','662336','dac09a','1c4257','eee5d4','638797','8f5327','983d26'])]
skin=mat('Skin','9c5c39');black=mat('Hair','211819')
def start(n):
 global F,A,UVs
 F=[];A=[];UVs=[];smooth[id(F)]=[];units[n]=(F,A,UVs)
def put(n,x=0,y=0,z=0,r=0,s=1,motion=0):
 places.append((group,n,x,y,z,r,s,motion))
def face(m,*pts,uv=False):
 A.append(m);F.append(pts if len(pts)==4 else (*pts,pts[-1]));UVs.append(uv)
def box(m,x,y,z,hx,hy,h,art=False):
 # full width, full depth, base elevation
 X=x+hx/2;Y=y+hy/2;x-=hx/2;y-=hy/2;Z=z+h
 p=[(x,y,z),(X,y,z),(X,Y,z),(x,Y,z)];q=[(u,v,Z) for u,v,_ in p]
 face(m,*q);face(m,*p[::-1])
 for i in range(4):j=(i+1)%4;face(m,p[i],p[j],q[j],q[i],uv=art)
def lat(m,x,y,z,prof,n=16,rib=0,ry=1):
 prev=None
 cs=[(cos((i+.5)*tau/n),sin((i+.5)*tau/n),1+rib*cos(i*pi)) for i in range(n)]
 for rad,dz in prof:
  ring=[(x+rad*u*k,y+rad*v*k*ry,z+dz) for u,v,k in cs]
  if prev:
   for i in range(n):face(m,prev[i-1],prev[i],ring[i],ring[i-1])
  prev=ring
def cyl(m,x,y,z,r,h,n=12,t=None):
 t=r if t is None else t;lat(m,x,y,z,[(0,0),(r,0),(t,h),(0,h)],n)
def oval(m,x,y,z,rx,ry,rz,n=10):
 lat(m,x,y,z,[(rx*cos(i*pi/8),rz*sin(i*pi/8)) for i in range(-4,5)],n,0,ry/rx)
def rod(m,p,q,r,t=None,n=6):
 t=r if t is None else t
 x,y,z=p;l,h,k=[a-bb for a,bb in zip(q,p)];d=hypot(l,h,k)+1e-10;L=hypot(l,h)
 if L<1e-7:l=.000001;L=l
 u=(h/L,-l/L,0);v=(l*k/L/d,h*k/L/d,-L/d);prev=None
 for i in range(n+1):
  vec=[cos(i*tau/n)*aa+sin(i*tau/n)*bb for aa,bb in zip(u,v)]
  f=tuple(a+r*b for a,b in zip(p,vec));e=tuple(a+t*b for a,b in zip(q,vec))
  if prev:face(m,prev[0],f,e,prev[1])
  prev=f,e
def path(width,rise,lobes=0,res=4):
 # pointed four-centre silhouette, cusps normal to curve
 pts=[];n=lobes*res if lobes else 20
 for i in range(n+1):
  t=i/n;v=pi*t;h=(sin(pi*(i%res)/res)**.74)*.071*width if lobes else 0
  pts.append((-(width*.5+h)*cos(v),(rise*(1-.22*abs(cos(v)))+h)*sin(v)))
 return pts
def arch(m,x,y,z,width,spring,rise,top,depth,lobes=0,trim=None,side=False,rich=False):
 def P(u,v,d):return (x+d,y+u,z+v) if side else (x+u,y+d,z+v)
 pts=path(width,rise,lobes,6 if rich else 3)
 for (u,v),(U,V) in zip(pts,pts[1:]):
  v+=spring;V+=spring
  for d in [-depth/2,depth/2]:
   L=[P(u,v,d),P(U,V,d),P(U,top,d),P(u,top,d)]
   face(m,*L if d<0 else L[::-1])
  face(m,P(u,v,-depth/2),P(u,v,depth/2),P(U,V,depth/2),P(U,V,-depth/2))
  if trim:
   for sign in [-1,1]:
    for off,r,mt in ([(0,.012,trim),(.024,.009,m),(.05,.005,trim)] if rich else [(0,.012,trim)]):
     d=sign*(depth/2+.004);rod(mt,P(u*(1+off),v+off*rise,d),P(U*(1+off),V+off*rise,d),width*r,n=6 if rich else 4)
def fin(x,y,z,s):
 lat(g,x,y,z,[(r*s,h*s) for r,h in [(.18,0),(.19,.06),(.075,.12),(.14,.2),(.1,.32),(.05,.34),(.092,.41),(.05,.5),(.023,.58),(0,.96)]],12)
def dome(m,x,y,z,r,h,rib=False):
 begin=len(F)
 lat(m,x,y,z,[(r*i,h*j) for i,j in [(0,0),(.83,0),(.83,.1),(.95,.12),(.92,.16),(.84,.18),(.88,.24),(.97,.34),(1,.44),(.985,.53),(.94,.61),(.86,.68),(.72,.75),(.52,.81),(.25,.89),(.06,1),(0,1)]],128 if rib else 48,.013 if rib else 0)
 smooth[id(F)].append((begin+(128 if rib else 48)*5,len(F)))
 lat(g,x,y,z+h*.85,[(0,0),(r*.42,0),(r*.33,h*.045),(r*.13,h*.12),(r*.07,h*.16)],24,.12)
 fin(x,y,z+h,r*.63)
def kiosk(m,x,y,z,r):
 cyl(m,x,y,z,r,.16*r,8)
 for j in range(8):
  u=x+r*.81*cos(j*pi/4);v=y+r*.81*sin(j*pi/4)
  lat(m,u,v,z,[(r*t,h*r) for t,h in [(.115,.12),(.115,.28),(.078,.33),(.065,1.14),(.13,1.24),(.145,1.32)]],8)
 if r>1.3:
  for i in range(8):
   j=len(F)
   arch(m,0,-.749*r,0,r*.482,r*.86,r*.32,r*1.34,r*.12,7)
   rot(j,x,y,(i+.5)*pi/4,z)
 lat(m,x,y,z,[(r*t,h*r) for t,h in [(0,1.29),(1,1.29),(1.26,1.36),(1.26,1.42),(.9,1.45),(.87,1.54)]],8)
 kupola(m,x,y,z+r*1.54,r*.892,r*.88,0,False)
def batt(m,x,y,z,wid,h,dep,side=False):
 def P(u,v,d):return (x+d,y+u*wid,z+v*h) if side else (x+u*wid,y+d,z+v*h)
 pts=[(-.43,0),(-.43,.58),(-.39,.73),(-.28,.81),(-.2,.93),(0,1),(.2,.93),(.28,.81),(.39,.73),(.43,.58),(.43,0)]
 for d in [-dep/2,dep/2]:
  for i in range(1,len(pts)-1):face(m,P(*pts[0],d),P(*pts[i],d),P(*pts[i+1],d))
 for p,q in zip(pts,pts[1:]):face(m,P(*p,-dep/2),P(*q,-dep/2),P(*q,dep/2),P(*p,dep/2))
def frame(m,x,y,z,L,H,t,depth=.04):
 for k in [-1,1]:
  box(m,x+k*(L-t)/2,y,z,t,depth,H)
  box(m,x,y,z+(k+1)/2*(H-t),L-t,depth,t)
def rot(i,x=0,y=0,r=0,z=0):
 for j in range(i,len(F)):F[j]=tuple((x+u*cos(r)-v*sin(r),y+v*cos(r)+u*sin(r),z+h) for u,v,h in F[j])
def line(n,p,q,spacing,z=0,offset=0,s=1):
 x,y=p;u,v=q;r=atan2(v-y,u-x);N=max(1,round(hypot(v-y,u-x)/spacing))
 for i in range(N):
  t=(i+.5)/N;put(n,x+(u-x)*t-offset*sin(r),y+(v-y)*t+offset*cos(r),z,r,s)
def section(name):
 global group
 group=name
def arrays(name):
 faces,ms,uv=units[name];p=np.array(faces,'f');ids=np.array([list(mats).index(i) for i in ms],np.int32)
 n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])+np.cross(p[:,2]-p[:,0],p[:,3]-p[:,0]);n/=np.maximum(1e-9,np.linalg.norm(n,axis=1,keepdims=True))
 dom=abs(n).argmax(1)
 t=np.stack([np.where((dom==0)[:,None],p[:,:,1],p[:,:,0]),np.where((dom==2)[:,None],p[:,:,1],p[:,:,2])],axis=-1)
 t/=np.array([mats[i][2] for i in ms],'f')[:,None,None]
 t[np.array(uv)]=[[0,0],[1,0],[1,1],[0,1]]
 return p,n,t,ids
def curvedNormals(name,p,n):
 result=np.repeat(n[:,None,:],4,1)
 for start,end in smooth[id(units[name][0])]:
  pts=p[start:end].reshape(-1,3)
  vert,idx=np.unique(pts.round(5),axis=0,return_inverse=True)
  avg=np.zeros_like(vert)
  np.add.at(avg,idx,result[start:end].reshape(-1,3))
  avg/=np.maximum(1e-9,np.linalg.norm(avg,axis=1,keepdims=True))
  result[start:end]=avg[idx].reshape(-1,4,3)
 return result
