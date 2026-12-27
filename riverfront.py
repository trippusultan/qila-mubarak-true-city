section('18  ·  Riverfront apartments')
start('Musamman Burj | river balcony')
lat(a,466,43,0,[(9,-13),(7.46,-1.3),(7.7,-1.1),(7.7,-.81),(7.51,-.79),(7.93,-.35),(7.93,.74),(8.16,.78),(8.16,1.16),(0,1.16)],8)
for i in range(4):
 j=len(F)
 for k in [-1,1]:
  box(w,k*2.59,0,1.16,.58,.84,5.12)
  box(w,k*2.59,0,1.16,.77,1,.25)
  box(w,k*2.59,0,4.41,.81,1,.27)
 arch(w,0,0,1.16,4.69,3.26,1.61,5.38,.69,9,iv)
 box(w,0,0,1.18,5.21,.52,.62)
 box(w,0,0,2.84,5.21,.42,.14)
 for l in range(16):
  u=l*.29-2.316
  for z in [1.81,2.08,2.35,2.62]:
   for k in [-1,1]:rod(w,(u,0,z+.13+k*.13),(u+.29,0,z+.13-k*.13),.021,n=5)
 r=(i+.5)*pi/4;rot(j,466+6.29*sin(r),43-6.29*cos(r),r)
for z,r,dep in [(6.47,7.51,.25),(6.72,8.08,.23),(6.95,8.16,.18),(7.13,7.04,.528)]:
 lat(w,466,43,z,[(4.4,0),(r,0),(r,dep),(4.4,dep)],8)
lat(pearl,466,43,6.47,[(4.51,0),(4.19,.31),(4.18,.73),(4.52,1.17)],64)
lat(g,466,43,6.47,[(4.31,.17),(4.13,.31),(4.13,.43)],64)
kupola(cu,466,43,7.63,5.94,5.84,32,True,2)
put('Musamman Burj | river balcony')
start('Rang | mirror apartments')
for k in [-1,1]:
 y=k*19.27
 for xx in [444.07,461.93]:
  for side in [-1,1]:
   box(w,xx,y+side*1.97,1.15,.82,2.68,5.93)
  box(w,xx,y,1.15,.81,1.47,1.03)
  arch(w,xx,y,1.15,1.52,2.89,1.12,5.93,.82,7,iv,True)
  for z in [2.15,3.53,3.99]:box(w,xx,y,z,.83,1.54,.19)
 for X in [447.53,458.47]:
  box(w,X,y+k*3.26,1.15,8.61,.57,5.93)
  box(w,X,y-k*3.2,1.15,8.52,.53,5.93)
  for v in [-1,1]:
   for r in range(10):
    for j in range(5):
     x=X+(r-4.5)*.59;h=2.52+j*.71;Y=y+v*2.88
     face(si if (r+j)%3 else g,(x-.264,Y,h),(x,Y,h+.307),(x+.264,Y,h),(x,Y,h-.307))
 box(w,453,y+k*3.26,1.15,2.45,.67,5.93)
for j in range(0):
 t=j*tau/24;u=cos(t);v=sin(t);X=453+2.88*u;Y=2.88*v
 for k in [-1,1]:
  face(w,(X+u*.97,Y+v*.97,1.4),(X+u*.21-v*k*.366,Y+v*.21+u*k*.366,1.43),(X-u*.61,Y-v*.61,1.37),(X,Y,1.53))
cyl(w,453,0,1.31,.28,.91);cyl(cu,453,0,2.21,.67,.12,24,.79)
put('Rang | mirror apartments')
# low pale parapets, coursing on the river side
start('River | blind panel')
frame(b,0,0,-10,4.77,8.52,.15,.21)
frame(c,0,-.083,-9.82,4.39,8.16,.051,.089)
box(b,0,-.01,-1,5.48,.44,.21)
box(rd,0,3.27,1.12,5.47,.78,.18)
for k in range(10):batt(b,(k-4.5)*.54,3.27,1.3,.53,.64,.25)
line('River | blind panel',(469.79,-274),(469.79,279),5.45)
start('Sawan | niches')
for z in [1.07,1.92,2.77]:
 for i in range(22):
  x=(i-10.5)*.79
  box(iv,x,0,z,.72,.15,.78);box(w,x,0,z,.84,.13,.88)
  arch(w,x,-.111,z,.59,.38,.3,.83,.14,0)
  box(w,x,-.148,z,.8,.17,.08)
  oval(cu,x,-.19,z+.13,.096,.09,.05,6)
box(w,0,.24,.68,14.92,.41,6.17)
put('Sawan | niches',373,294.99,0,0,.919)
start('Bhadon | blind recesses')
for x in (-4.45,0,4.45):
 j=len(F);carved(w,3.28,.358,2.74,1.45,4.89,False,9);rot(j,x,-.198)
 for s in (-1,1):
  box(w,x+s*1.98,-.17,0,.67,.39,4.91)
  box(pearl,x+s*1.69,-.432,0,.134,.217,2.84)
  stonepanel(x+s*.79,-.511,.32,1.21,1.49,0,True)
 box(w,x,.49,0,4.57,.51,4.91)
put('Bhadon | blind recesses',373,152.11,.77,pi)
# east wall to the gardens
section('19  ·  Assembly hall')
start('Folded silk valance')
# velvet drapes gathered at two sides. Fabric pleats deepen near the tie.
for k in [-1,1]:
 for j in range(34):
  for i in range(15):
   def fabric(u,v):
    width=.51+.39*(1-v)**2+1.48*v**4
    return (k*(2.56-u*width),.087*sin(u*8*pi+v*.52)+.07*cos(v*9)+.023*sin(v*12+u),v*(6.88-.27*u)+.22*(1-v)*cos(u*4*pi))
   face(g if j in [0,32] or i==1 else silk[3],fabric(j/34,i/15),fabric((j+1)/34,i/15),fabric((j+1)/34,(i+1)/15),fabric(j/34,(i+1)/15))
for k in [-1,1]:
 for p in [1,2,3,4]:
  put('Folded silk valance',352.51,k*p*6.211,1.31,D)
start('Throne | raised marble')
for xx in [346.87,350,353.1]:
 for k in [-1,1]:
  y=k*3.61
  lat(w,xx,y,3.64,[(.378,0),(.378,.19),(.273,.23),(.258,.39),(.214,.51),(.206,3.11),(.31,3.16),(.38,3.44),(.409,3.56)],16)
for y in [-3,-1.5,0,1.5,3]:
 j=len(F);frame(iv,0,0,1.36,1.4,1.96,.097,.16)
 frame(w,0,-.116,1.476,1.11,1.7,.056,.11)
 bouquet(0,-.178,1.78,1.14,int(abs(y))%3)
 rot(j,347.28,y,-D)
for k in [-1,1]:
 for y in [k*3.66]:
  box(w,350.94,y,1.43,6.92,.94,1.93)
  for u in range(5):
   j=len(F);frame(iv,0,0,1.56,1.12,1.66,.041,.11)
   bouquet(0,-.091,1.87,1,u%3)
   rot(j,348.4+u*1.24,k*4.151,pi if k>0 else 0)
for i in range(17):
 y=(i-8)*.515
 z=7.18+1.08*cos(y*pi/9)
 rod(w,(346.28,y,z),(346.28,y,z-.274),.103,.031,10);oval(g,346.28,y,z-.291,.064,.064,.064,8)
box(w,350.23,0,3.235,8.18,8.36,.13);box(cu,350.23,0,3.36,8.26,8.43,.061)
put('Throne | raised marble')
