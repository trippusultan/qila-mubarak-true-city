section('11  ·  Moti Masjid')
# Local +Y runs west. The court's central axis is x=0
start('Pearl | inner sanctuary')
box(ma,0,0,0,12.65,20,.84)
box(w,0,5.31,.83,12.29,9.14,1.1)
for sign in [-1,1]:
 box(ja,sign*1.66,-4.61,.841,.04,3.51,.014);box(ja,0,-4.61+sign*1.75,.841,3.36,.04,.014)
 box(w,sign*1.3,-4.61,.84,.16,3.34,.31);box(w,0,-4.61+sign*1.59,.84,2.46,.16,.31)
 box(w,sign*1.29,-4.61,1.14,.22,3.42,.058);box(w,0,-4.61+sign*1.59,1.14,2.51,.24,.058)
box(water,0,-4.61,.851,2.45,3.02,.21)
for x in [-4.04,0,4.04]:
 for i in range(4):
  box(w,x,.63-.31*i,.84,1.62,.326,(4-i)*.22);box(w,x,.61-.31*i,.84+(4-i)*.22,1.71,.44,.041)
 for k in [-1,1]:
  frame(iv,x+k*1.42,.722,.98,1.12,.81,.028)
  for j in range(4):
   t=j*pi/2
   rod(iv,(x+k*1.42+.43*cos(t),.684,1.39+.29*sin(t)),(x+k*1.42-.43*sin(t),.684,1.39+.29*cos(t)),.027)
 for y in [1.11,5.48]:
  mark=len(F)
  carved(w,3.3,.704,2.27,1.951 if x else 2.352,4.86,False,9)
  rot(mark,x,y,0,1.94)
  for s in [-1,1]:
   box(w,x+s*1.65,y,1.94,.116,.83,2.33)
   cyl(w,x+s*1.63,y-.43,1.94,.094,2.29,12)
   for hh in [1.96,2.19,4.05,4.18]:cyl(iv,x+s*1.63,y-.43,hh,.133,.087,12)
 for k in [-1,1]:
  if k>0 and x<4.0:
   for y in [3.29,7.63]:
    mark=len(F);carved(w,3.66,.36,2.28,1.86,4.86,False,9)
    rot(mark,x+2.02,y,D,1.94)
 frame(w,x,9.43,2,3.77,4.56,.14,.21)
 box(w,x,9.42,1.95,2.49,.14,3.91)
 for sign in [-1,1]:
  frame(iv,x+sign*.77,9.328,2.27,.44,1.53,.036,.037)
 frame(iv,x,9.33,2.14,2.24,2.01,.043,.031)
 mark=len(F)
 carved(w,2.45,.428,2.33,1.41,4.37,False,9)
 rot(mark,x,9.15,0,1.94)
 for k in [-1,1]:box(w,x+k*1.44,9.15,1.94,.49,.43,4.33)
 for y in [3,5,7,9]:
  for i in [-1,0,1]:
   j=len(F);frame(dk,i*1.14,0,0,1.04,1.72,.017,.009)
   for h in range(j,len(F)):F[h]=tuple((u+x,y+zz-.93,1.947+v) for u,v,zz in F[h])
 for j in range(7):
  xx=x+(j-3)*.545
  batt(w,xx,1.05,7.13,.54,.55,.21)
 for s in [-1,1]:
  for i in range(5):
   t=i*.27
   rod(iv,(x+s*t,.473,7.13),(x+s*(t+.27),.473,7.13),.038)
for x in [-6.06,-2.02,2.02,6.06]:
 for y in [1.11,5.48]:
  box(w,x,y,1.94,.79,.71,4.86)
  frame(iv,x,y-.37,2.17,.56,1.65,.028)
  for z in (1.94,4.12,4.24):box(w,x,y,z,.87,.96,.104)
# The next course rises into six unblocked vaults.
for kx in [-4.04,0,4.04]:
 for jy in [3.29,7.64]:
  rr=1.985 if kx else 2.125
  if jy<5:
   cellcap(kx,jy,7.14,4.04,4.36,rr,4.13 if kx else 5.14,pearl,cu,False,True)
   ztip=7.14+(4.13 if kx else 5.14)*1.036
   lat(g,kx,jy,ztip,[(.142,0),(.107,.48),(.151,.56),(.086,.66),(.139,.78),(.068,.88),(.118,1.04),(.046,1.15),(.017,1.85)],24)
  else:
   cellcap(kx,jy,7.14,4.04,4.36,1.86,.63,pearl,w,False,False)
   box(w,kx,jy,7.79,4.05,4.38,.13)
  for sign in (-1,1):
   box(w,kx+sign*1.982,jy,6.57,.086,4.36,.797)
 # Main exterior cladding rises above the front of the paired cells.
 for side in [-1,1]:box(w,kx+side*1.99,7.64,7.31,.075,4.38,.54)
 for k in (-1,1):
  for j in range(1):
   u=kx+1.203*k
   mark=len(F);leafstone(u,.672,6.01,k*.28,.21,.061,pearl,.033)
   leafstone(u,.668,6.03,k*.19,-.2,.039,pearl,.023)
 for z,r in [(6.69,.13),(7.13,.097)]:box(w,kx,9.68,z,4.15,.63,.36)
for k in (-1,1):box(w,k*6.21,5.3,6.6,.398,9.45,.76)
for i in range(128):
 u=i*.0975-6.24;v=u+.0975
 def bend(t):return .81*max(0,cos(t*.79)) if abs(t)<2 else 0
 for z,mt,h in [(6.61,iv,.088),(6.7,w,.23),(7.1,w,.15),(7.55,iv,.07)]:
  p=z+bend(u);q=z+bend(v)
  face(mt,(u,.19,p),(v,.19,q),(v,.19,q+h),(u,.19,p+h))
  face(mt,(u,.19,p),(v,.19,q),(v,1.2,q),(u,1.2,p))
 face(w,(u,.499,6.69),(v,.499,6.69),(v,.499,7.57+bend(v)),(u,.499,7.57+bend(u)))
 face(w,(u,.499,7.57+bend(u)),(v,.499,7.57+bend(v)),(v,1.09,7.57+bend(v)),(u,1.09,7.57+bend(u)))
for k in [-1,1]:
 for i in range(3):
  j=len(F)
  box(w,0,0,0,3.58,.33,5.45)
  frame(iv,0,-.19,.2,3.39,4.57,.063,.069)
  mark=len(F);carved(w,2.84,.236,2.56,1.58,4.68,False,9);rot(mark,0,-.29)
  for v in [-1,1]:
   box(w,1.59*v,-.29,0,.28,.263,4.74)
   box(w,1.49*v,-.29,0,.23,.23,2.61)
   for z in [.13,2.48,4.64]:box(w,1.58*v,-.323,z,.36,.337,.11)
  frame(iv,0,-.21,.51,2.31,1.61,.035)
  rot(j,k*6.26,-8.12+i*3.55,-k*D,.84)
 box(w,k*6.27,5.22,1.38,.42,9.3,5.49)
 box(w,k*6.05,5.22,4.2,.17,9.25,2.56)
 for yy in [1.11,5.48,9.32]:box(w,k*6.002,yy,1.94,.47,.69,4.88)
 box(w,k*6.11,-4.63,5.61,.75,10.64,.17)
 box(w,k*6.11,-4.63,5.87,.61,10.64,.31)
 for i in range(27):batt(w,6.18*k,-9.7+i*.391,6.18,.39,.44,.21,True)
 box(w,k*3.69,-9.77,.84,5.21,.38,5.33)
arch(w,0,-9.79,.84,2.24,2.19,1.31,5.32,.39,9,iv)
box(w,0,9.77,1.13,12.45,.43,5.66)
for x,y in [(k*6.12,i) for k in [-1,1] for i in [-9.84,-6.24,-2.67,1,5.38,9.66]]+[(x,y) for x in [-2.02,2.02] for y in [-9.84,1,9.66]]:
 z=6.07 if y<0 else 7.01
 lat(w,x,y,z,[(.22,0),(.21,.41),(.139,.48),(.124,1.38),(.21,1.5),(.155,1.62),(.09,1.77)],12);fin(x,y,z+1.74,.46)
put('Pearl | inner sanctuary',412,129,0,D+.033)
start('Pearl | outer enclosure')
for k in [-1,1]:
 box(a,7.03*k,0,0,.93,22,6.11)
 box(a,3.96*k-.44,-10.54,0,6.41 if k==1 else 5.55,.91,6.11)
 for i in range(7):
  j=len(F);frame(b,0,0,.48,2.72,4.87,.12,.2);rot(j,k*7.51,-9.37+i*3.11,k*D)
 box(b,k*7.06,0,5.84,1.09,22.12,.29)
box(a,0,10.55,0,15,.92,6.11)
arch(w,-.73,-10.56,.84,2.21,2.45,1.19,5.28,1,0,iv)
for j in range(5):box(rd,-.73,-11.23-j*.34,0,3.8,.44,.84-j*.16)
for k in [-1,1]:
 box(wood,-.73+1.17*k,-10.32,.84,.111,1.18,3.08)
 for j in range(10):
  for t in range(4):oval(g,-.73+1.11*k,-9.96-t*.25,1+j*.29,.041,.06,.06,6)
put('Pearl | outer enclosure',412,129,0,D)
