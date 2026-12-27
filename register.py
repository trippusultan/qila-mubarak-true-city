# East/west extension in the approach and intervening forecourt only. No change to architectural bay widths.
def modify(n,fn):
 faces=units[n][0]
 for j,quad in enumerate(faces):faces[j]=tuple(fn(*v) for v in quad)
def pathgrade(x,y,z):
 return x,y,z+grade(x,y)
modify('Outer approach',pathgrade)
modify('Town on the far bank',lambda x,y,z:(x,y,z-5.07))
# Correct first approach street, the bridge runs from left toward the gate.
def gportal(x,y,z):
 if x< -29.99 and -36<y< -16 and z<1.2:
  z+=GRADE*step01((-y-27)/47)
 return x,y,z
modify('Portal',gportal)
for n in ('Circuit','Floodplain','Sloped plain','Axial road'):
 modify(n,lambda x,y,z:(station(x),y,z))
for n in ('Baths and retreats','Khwabgah partitions','Musamman Burj | river balcony'):
 if n in units:modify(n,lambda x,y,z:(x,y,z-5.14 if z<-10 else z))
# Restore ground elevations of instances. Keep east side in metric modules.
def within(x,y):
 return -361<y<497 and section_at(y)[0]<x<section_at(y)[1]
outloc=[]
for gr,n,x,y,z,r,s,t in places:
 if n=='Garden embankment':continue
 if n.startswith('River | blind panel') and abs(y-43)<8.71:continue
 if n.startswith('Haveli') or n=='Canopies':z+=terrain(x,y)-.029
 if n.startswith('Crown'):
  if -86<x<-47 and 48<y<89 or 434<x<466 and (108<y<148 or 296<y<316):continue
  if x>850:
   z=z-5.07 if z<0 else -5.88
  elif x<0 or y< -372:z+=terrain(x,y)-.08
  elif not within(x,y):continue
 if n.startswith('Attendant'):
  if x<-28:z+=grade(x,y)
 if n.startswith('Domestic court') and y>300:
  if y>446 or not within(x+20,y+19) or not within(x-20,y+19):continue
 if n in ('Circuit','Floodplain','Sloped plain','Axial road'):pass
 elif n=='Merlon' and z==RUN and y<-352 and 56<x<143:continue
 elif n=='Merlon' and z==RUN and y>351 and 40<x<150:continue
 elif x!=0:x=station(x)
 elif y==0 and n not in ['Portal','Retaining apron','Gate turrets | cornice and panels','Outer approach','Canal kerbs','Town on the far bank','Baoli | well and connecting arch']:
  # Instances with geometry already in site coordinates, including the gardens.
  pts=units[n][0]
  if pts and max(p[0] for f in pts for p in f)>96:modify(n,lambda xx,yy,zz:(station(xx),yy,zz))
 outloc.append((gr,n,x,y,z,r,s,t))
places[:]=outloc
section('01  ·  City walls')
line('Merlon',(57,-362),(station(144),-362),1.91,RUN,-THICK/2+.38)
line('Merlon',(station(120),497),(40,359),1.91,RUN,-THICK/2+.38)
line('Merlon',(station(149),497-(149-120)*174/346),(station(120),497),1.91,RUN,-THICK/2+.38)
