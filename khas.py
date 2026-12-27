section('06  ·  Diwan i Khas')
# measured proportions from inventory 03(8). Six axes each way. The middle is clear.
xx=[-9.6,-4.55,-1.86,1.86,4.55,9.6]
yy=[-13.1,-7.86,-2.62,2.62,7.86,13.1]
h=3.47;H=6.51;d=1.21
for v in range(3):detailedPier('Khas • marble '+str(v+1),d,H,h,v)
axes=[]
for i in range(6):
 for j in range(6):
  if i in (2,3) and j in (2,3):continue
  axes.append((i,j))
  put('Khas • marble '+str(1+(i*5+j)%3),453+xx[i],83+yy[j],1.15)
assert len(axes)==32
for i,j in axes:
 for I,J in [(i+1,j),(i,j+1)]:
  if (I,J) not in axes:continue
  if j==J and j in (2,3):continue
  if i==I and i in (2,3):continue
  span=round(xx[I]-xx[i]+yy[J]-yy[j],3)
  name='Khas • vaulted bay '+str(span)
  if name not in units:
   start(name)
   carved(w,span-d,.99,h,2.31 if span>4 else 1.67 if span>3 else 1.37,H,True,9 if span>4 else 7)
  put(name,453+(xx[i]+xx[I])/2,83+(yy[j]+yy[J])/2,1.15,D if i==I else 0)
start('Coffered silver')
box(si,0,0,0,.82,.82,.086)
for i in range(8):
 j=len(F);box(cu,0,.311,-.037,.275,.017,.04);box(w,0,.279,-.015,.245,.024,.024);rot(j,r=i*pi/4)
 for k in [-1,1]:
  a0=i*pi/4
  face(g,(0,0,-.027),(.11*cos(a0+.23*k),.11*sin(a0+.23*k),-.025),(.226*cos(a0),.226*sin(a0),-.021),(.11*cos(a0),.11*sin(a0),-.063))
for i in range(-12,13):
 for j in range(-16,17):put('Coffered silver',453+i*.82,83+j*.82,7.66)
start('Khass | plinth, screens and cornices')
for z,ex,L,m in [(-.1,.29,.18,b),(.08,.24,.13,c),(.21,.12,.12,b),(.33,.02,.51,a),(.84,.09,.088,c),(.928,.19,.095,b),(1.023,.22,.125,w)]:
 box(m,453,83,z,22.76+ex,30+ex,L)
box(ma,453,83,1.148,23.03,30.31,.008)
for i in range(7):
 box(a,441.5-i*.39,83,-.02,.64,7.2-i*.004,1.15*(7-i)/8)
 box(w,441.48-i*.39,83,1.15*(7-i)/8-.02,.69,7.29,.06)
for s in [-1,1]:
 for x in [-1.855,1.855]:
  box(ja,453+x,83+s*10.31,1.159,.029,9.17,.011)
 box(water,453,83+s*10.3,1.161,2.39,9.41,.021)
 box(w,453,83+s*5.52,1.154,3.73,.36,.114)
 box(car,450.16,83+s*5.37,1.163,2.35,4.74,.019)
for z,W,T,L,m in [(7.732,27.68,20.61,.27,w),(8.003,27.98,21.06,.11,iv),(8.113,28.65,21.71,.107,w),(8.22,29.99,23.05,.16,w),(8.38,30.04,23.09,.048,cu),(8.428,27.61,20.53,.26,w)]:
 box(m,453,83,z,T,W,L)
for s in [-1,1]:
 for k in [-1,1]:
  kiosk(w,453+s*8.83,83+k*12.33,8.68,1.49)
 for side in [0,1]:
  j=len(F);L,T=(27.4,10.07) if not side else (20.27,13.55)
  box(w,0,T,8.65,L,.42,.51)
  box(w,0,T,9.15,L,.55,.089)
  for i in range(round(L/.49)):
   u=-L/2+.22+i*.49;batt(w,u,T,9.23,.485,.35,.16)
  for i in range(round(L/.64)):
   u=-L/2+.28+i*.64
   rod(w,(u,T-.16,7.47),(u,T+1.38,8.241),.124,.079,8)
  rot(j,453,83,(D if not side else 0)+(pi if s<0 else 0))
# Recessed rails between stone piers
for j in range(5):
 y=83+(yy[j]+yy[j+1])*.5
 for z in [1.19,1.92]:box(w,462.62,y,z,.24,4.16,.13)
 for k in range(12):
  u=y+(k-5.5)*.33;lat(w,462.62,u,1.31,[(.082,0),(.048,.25),(.081,.42),(.061,.62)],8)
put('Khass | plinth, screens and cornices')
# The marble platform here marks the site of the imperial seat.
start('Seat • marble dais')
for z,r,h0,m in [(1.156,0,.17,w),(1.326,.14,.089,iv),(1.415,.18,.54,w),(1.955,.09,.14,w)]:
 box(m,460.28,83,z,2.43-r,3.52-r,h0)
for k in range(7):box(fl,459.132,83+(k-3)*.44,1.45,.038,.412,.48,True)
put('Seat • marble dais')
