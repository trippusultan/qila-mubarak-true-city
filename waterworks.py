# Plan references IGNCA sheets 03(9) and 03(13); lanterns and inlaid paving are interpretations.
section('10  ·  Hammam')
start('Hammam | floral dado')
stonepanel(0,0,0,1.216,1.69,0,True)
start('Hammam | recessed bay')
for k in (-1,1):
 box(w,k*1.76,0,0,.731,.603,4.81)
 box(pearl,k*1.49,-.31,0,.17,.116,2.63)
 for z0 in [.06,2.51]:box(iv,k*1.49,-.315,z0,.295,.215,.131)
arch(w,0,0,0,2.85,2.59,1.58,4.83,.616,9,iv,False,True)
frame(iv,0,-.331,.061,3.978,4.62,.077)
start('Hammam | steam rooms and dressing courts')
def hammam():
 z=1.29
 box(a,452.75,129,-.4,20.76,32,1.51)
 box(ma,452.75,129,1.11,20.7,32,.18)

 for s in (-1,1):
  box(w,452.75,129+s*15.73,z,20.6,.54,5.46)
  box(w,452.75,129+s*15.76,6.73,20.79,.63,.29)
  box(iv,452.75+s*10.21,129,6.73,.26,31.92,.29)
  box(w,445,129+s*2.03,z,4.73,.48,4.97)
  for y in [129+s*6.4,129+s*12.]:
   doorway(w,442.72,y,z,7.05,4.91,1.67,2.09,1.21,.6,D)
   put('Trellis | pierced octagons',442.71,y,z,D,1.11)
   box(w,442.72,y,z+2.68,.59,1.68,1.11)
   doorway(w,445.13,y,z,4.66,4.93,1.53,2.14,1.18,.36)
  for i in range(42):batt(w,452.75+s*10.19,113.54+i*.754,7.02,.735,.57,.27,True)
 doorway(w,442.71,129,z,4.2,5.12,2.94,2.69,1.38,.57,D,True)
 for x,wd in [(445.18,5.32),(460.37,5.5)]:box(iv,x,129,6.11,wd,32,.64)
 for j in range(-1,2):
  y=129+10.75*j
  cellcap(453,y,6.64,10.44,9.54,4.48,2.12,w,w,True,True)
  for x in (448.02,457.98):
   put('Hammam | recessed bay',x,y,z,D if x>453 else -D)
   for s in (-1,1):
    yy=y+s*3.38
    box(w,x,yy,z,.61,2.62,4.94)
    for u in (-1,1):put('Hammam | floral dado',x+(.321 if x<453 else -.321),yy+u*.624,z+.09,D if x<453 else -D)
    box(sc,x+(.309 if x<453 else -.309),yy,z+1.86,.048,2.49,.31,True)
    framei=len(F);frame(iv,0,0,0,2.24,2.21,.053,.086);rot(framei,x+(.311 if x<453 else -.311),yy,D,z+2.33)
  for sign in [-1,1]:
   yy=y+sign*4.49
   if abs(yy-129)<14:
    doorway(w,453,yy,z,10.2,4.92,2.58,2.45,1.44,.5,0,True)
   for xx in (449.94,456.06):
    put('Hammam | floral dado',xx,yy-sign*.279,z+.16,0 if sign>0 else pi)
    put('Pendant | glass and brass',xx,yy-sign*.79,4.54)
   box(w,460.48,y+sign*3.98,z,4.69,.47,4.98)
   yy=y+sign*3.32
   box(w,462.72,yy,z,.51,3.98,4.89)
   put('Trellis | pierced octagons',462.71,y+.75*sign,z+.53,D)
  box(w,462.72,y,z,.54,3.29,.53)
  box(w,462.72,y,z+2.94,.54,3.29,1.94)
  tileborder(453,y,z,8.91,7.88)
  tileborder(460.41,y,z,3.8,6.7)
  for s in (-1,1):
   for u in (-1,1):
    star_tile(453+s*3.22,y+u*2.69,z+.014,.69,ja,ruby if j else la)
  if j==0:
   for side,mt,h0 in [(5.12,iv,.08),(4.91,w,.127),(4.7,ma,.199)]:
    box(mt,453,y,z,side,side,h0)
   tileborder(453,y,z+.201,4.53,4.53)
   fountain(453,y,z+.203,1.79,w,8)
  elif j==1:
   fountain(453,y,z+.01,2.34,ma,24)
  else:
   put('Floor cushions',453,y-2.22,z+.016,pi)
   put('Floor cushions',453,y+2.22,z+.016)
  fountain(460.35,y,z+.01,1.34,iv,8)
 for s in (-1,1):
  box(w,453,129+5.375*s,6.11,10.49,1.31,.72)
  doorway(w,445.19,129+5.375*s,z,5.07,4.91,1.55,2.08,1.01,.32)
  box(w,445.25,129+10.75*s,6.75,5.45,9.84,.1)
  put('Folded brocade',447.46,129+s*10.75,z,D)
 for x in (442.57,462.94):
  box(w,x,129,5.92,.99,32.44,.31)
  box(w,x,129,6.36,1.23,32.51,.19)
hammam()
put('Hammam | steam rooms and dressing courts')
section('25  ·  Shah Burj and waterworks')
start('Shah Burj | channel head')
def headworks():
 box(a,451,306,-.43,24.55,11.42,1.28);box(ma,451,306,.85,24.74,11.6,.151)
 stepcourt(451,300,1,13.9,5)
 for i in range(-2,3):
  x=451+4.64*i
  j=len(F);carved(w,4.07,.54,2.33,3.934 if i==0 else 1.56,7.24 if i==0 else 5.06,False,9)
  if not i:
   for fi in range(j,len(F)):
    F[fi]=tuple((u,v,min(z,5.03+2.33*sqrt(max(0,1-(u/3.15)**2)))) for u,v,z in F[fi])
  rot(j,x,300.59,0,1.)
  if i:
   doorway(w,x,306.87,1,4.66,5.04,1.58,2.33,1.29,.55)
   box(w,x,311.39,1,4.66,.51,5.03)
   put('Floor cushions',x,309.87,1.02)
  tileborder(x,303.82,1.01,4.25,5.15)
 for s in (-1,1):
  box(w,451+11.61*s,306,1,.6,11.26,5.04)
  box(w,451+2.12*s,309.49,1,.38,4.77,5.11)
  for i in range(3):
   x=451+(2.32+4.64*i)*s

   box(w,x,300.59,3.39,.62,.71,4.32 if i==0 else 2.63)
  for i in range(9):put('Hammam | floral dado',451+11.3*s,301.26+1.14*i,1.18,-s*D,.908)
 # A continuous barrel over the central opening. The lower roofs stop on its spring.
 for side in (-1,1):
  box(w,451+side*7.438,305.95,5.998,9.81,11.96,.639)
  box(w,451+side*11.96,306,6.635,.41,11.67,.562)
  for j in range(18):
   y=300.61+j*.629
   rod(iv,(451+side*11.81,y,5.54),(451+side*12.37,y,6.33),.087,.051,6)
  for k in [1,2]:
   for s in [-1,1]:
    put('Trellis | pierced octagons',451+side*4.64*k+s*.95,303.75,1.02,0,1.254)
   box(w,451+side*4.64*k,303.75,4.027,4.64,.25,.113)
   for t in (-1,1):box(w,451+side*4.64*k+t*2.125,303.75,1,.41,.24,5.05)
 doorway(pearl,451,305.66,1,4.71,5.43,2.23,2.28,1.32,.416)
 for s in (-1,1):
  box(wood,451+s*.562,305.61,1.24,1.111,.116,2.09)
  for level in (1.34,2.3):
   frame(b,451+s*.56,305.53,level,.92,.886,.064,.074)
   for t in range(5):oval(cu,451+s*(.183+t*.179),305.48,level+.44,.024,.027,.024,6)
 box(wood,451,305.833,3.302,2.33,.117,1.62)
 clerestory(451,305.653,3.331,2.19,1.405,0,11,wood)
 rosette(451,305.394,6.472,.38,-1)
 for j in range(128):
  x=-12.5+j*25/128;dx=25/128
  def h(X):return 2.329*sqrt(max(0,1-(X/3.15)**2))
  if abs(x+dx*.5)<3.18:
   for Y,mt in [(305.447,pearl),(305.89,w),(311.476,w)]:
    face(mt,(451+x,Y,5.99),(451+x+dx,Y,5.99),(451+x+dx,Y,6.14+h(x+dx)),(451+x,Y,6.14+h(x)))
   if abs(x)<2.72:
    rod(iv,(451+x,305.396,5.663+h(x)),(451+x+dx,305.396,5.663+h(x+dx)),.047,n=6)
  for dz,dp,mt,push in [(0,.113,iv,.13),(.113,.24,w,.19),(.353,.099,iv,.16),(.452,.228,w,.103),(.68,.116,iv,.18),(.796,.38,dk,0),(1.176,.116,dk,.02)]:
   za=5.91+dz+h(x);zb=5.91+dz+h(x+dx)
   y=299.207-push;Y=311.83 if abs(x)<3.17 else 300.76
   face(mt,(451+x,y,za),(451+x+dx,y,zb),(451+x+dx,y,zb+dp),(451+x,y,za+dp))
   for z0 in [0,dp]:face(mt,(451+x,y,za+z0),(451+x+dx,y,zb+z0),(451+x+dx,Y,zb+z0),(451+x,Y,za+z0))
   face(mt,(451+x,Y,za),(451+x+dx,Y,zb),(451+x+dx,Y,zb+dp),(451+x,Y,za+dp))
 box(w,451,311.22,1,4.44,.77,5.02)
 for i in range(22):
  box(w,451,306.03+i*.201,1,3.41,.224,.15+i*.089)
  box(water,451,306+i*.201,1.055+i*.089,3.12,.28,.129)
 for k in range(9):rod(water,(449.68+.33*k,310.55,3.94),(449.68+.33*k,310.19,2.92),.028,n=5)
 box(water,451,303.15,1.011,3.21,5.54,.069)
 box(ma,451,294.42,0,2.15,12.09,.985);box(water,451,294.42,.986,1.46,12.09,.086)
 for sign in [-1,1]:
  yy=223.5+sign*69.49

  if sign>0:box(water,373,yy-sign*.59,.791,14.13,1.79,.111)
  for k in (-1,1):
   for v in range(11):
    x=373+k*1.32; y=223.5+sign*(11+v*4.1)
    cyl(w,x,y,.17,.199,.16,8)
    rod(water,(x,y,.33),(x,y,.829+.086*sin(v)),.029,.009,6)
headworks()
put('Shah Burj | channel head')
