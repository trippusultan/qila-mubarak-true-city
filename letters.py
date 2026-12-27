# ASI Memoirs 47, no. V. Frieze detail based on the photograph at
# https://i0.wp.com/farm3.staticflickr.com/2231/2137885251_002f3db9d2_b.jpg
# A modern reconstruction of the ornament. Text and shaped contours from epigraphy.py.
def chased_inscriptions():
 section('06  ·  Diwan i Khas')
 # Seat tablets directly into the spandrel at its measured local depth .495.
 # The former .752 stand-off left open air behind the stone.
 for i,(grp,name,x,y,z,r,s,motion) in enumerate(places):
  if name.startswith('Nastaliq |'):
   side=1 if y>83 else -1
   places[i]=(grp,name,x,83+side*(7.86-.548),z,r,s,motion)
 for name in ('Nastaliq | First hemistich','Nastaliq | Second hemistich'):
  faces,materials,tex=units[name]
  for j,f0 in enumerate(faces):
   if materials[j] not in (g,silvergold) or j<54:continue
   faces[j]=tuple((u*.585,v*1.28,h*.558) for u,v,h in f0)
 start('Chased tendrils | Paradise frieze')
 def curl(path,half=.011,mt=g,y=-.008):
  # Joined cubic scrolls, tapering to incised curls.
  old=None
  for j in range(0,len(path)-1,3):
   P0,P1,P2,P3=path[j:j+4]
   for k in range(19):
    t=k/18;u=1-t
    def value(i):return u**3*P0[i]+3*t*u*u*P1[i]+3*t*t*u*P2[i]+t**3*P3[i]
    def tangent(i):return u*u*(P1[i]-P0[i])+2*u*t*(P2[i]-P1[i])+t*t*(P3[i]-P2[i])
    dx,dz=tangent(0),tangent(1);rad=half*(.15+.85*sin(pi*(j+3*t)/(len(path)-1))**.55)/max(.000001,hypot(dx,dz))
    def point(q):return value(0)-q*rad*dz,y+.005*abs(q),value(1)+q*rad*dx
    row=(point(-1),point(0),point(1))
    if old and k:
     for n in range(2):face(mt if n else silvergold,old[n],row[n],row[n+1],old[n+1])
    old=row
 def floret(X,Z,R):
  for j in range(8):
   def pt(rad,angle,y):return (X+R*rad*cos(j*pi/4+angle),y,Z+R*rad*sin(j*pi/4+angle))
   for side in (-1,1):
    face(g if side==1 else cu,pt(.11,0,-.008),pt(.53,.322*side,-.006),pt(1.,0,-.003),pt(.6,0,-.013))
  for j in range(8):
   def point(t):return X+R*.17*cos(t*pi/4),-.013,Z+R*.17*sin(t*pi/4)
   face(silvergold,point(j),point(j+1),(X,-.018,Z))
 for u in (-1,1):
  for v in (-1,1):
   def branch(pts,sz=.016):curl([(u*x,v*z) for x,z in pts],sz)
   branch([(0,.157),(.055,.244),(.156,.264),(.183,.204),(.206,.145),(.378,.139),(.388,.201),(.408,.278),(.281,.26),(.323,.213)])
   branch([(.359,.162),(.519,.104),(.63,.257),(.744,.236),(.85,.219),(.908,.108),(.83,.076),(.76,.049),(.761,.156),(.813,.111)],.021)
   branch([(.685,.236),(.837,.316),(.95,.107),(.898,0)],.015)
   branch([(.903,.017),(.948,.088),(1.034,.159),(1.087,.167)],.008)
   branch([(.067,.227),(.112,.189),(.055,.152),(.014,.163)],.007)
   floret(u*1.009,v*.189,.055)
   floret(u*.709,v*.091,.036)
  floret(u*.908,0,.065)
  for k in range(12):
   for v in (-1,1):floret(u*(k+.5)*.097,v*.394,.036)
 for v in [-1,1]:
  floret(0,v*.191,.051)
  box(iv,0,.055,v*.394-.052,2.424,.13,.104)
  for z0 in [.35,.439]:box(silvergold,0,-.012,v*z0-.004,2.408,.012,.009)
 # Keep the border flowers proud of the cornice. Solid backing joins the arch.
 for i,f0 in enumerate(F):
  if min(abs(p[2]) for p in f0)>.35 and max(p[1] for p in f0)<0:
   F[i]=tuple((x,y-.011,z) for x,y,z in f0)
 for _,name,x,y,z,r,s,_ in list(places):
  if name.startswith('Nastaliq |'):put('Chased tendrils | Paradise frieze',x,y,z,r,s)
chased_inscriptions()
