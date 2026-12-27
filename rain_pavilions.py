# Survey sheets 03(11) and 03(12). Local monsoon pavilions face the garden.
def rain_pavilions():
 for name, north in [('Sawan',True),('Bhadon',False)]:
  sign = 1 if north else -1
  centre = 289 if north else 158
  faces, materials, uvs = units[name]
  # The old shared design used the same surface ribbon on both marble floors.
  keep = [i for i, (poly, material) in enumerate(zip(faces, materials))
          if material != water and not (min(v[2] for v in poly) >= -.101 and max(v[2] for v in poly) <= .771)]
  faces[:], materials[:], uvs[:] = ([arr[i] for i in keep] for arr in (faces, materials, uvs))
  section(name)
  start(name + ' | water chamber and rooftop pavilions')
  # Full plinth with a continuous lining beneath the actual recess.
  well_width = 1.71 if north else 3.38
  well_length = 13.97 if north else 3.38
  box(w,0,0,-.1,18,14,.50)
  for sign_x in (-1,1):
   box(ma,sign_x*(18+well_width)*.25,0,.399,(18-well_width)*.5,14,.371)
   box(w,sign_x*well_width*.49,0,.453,.179,well_length,.351)
   if not north:
    box(ma,0,sign_x*(14+well_length)*.25,.399,well_width,(14-well_length)*.5,.371)
    box(w,0,sign_x*well_length*.49,.453,well_width,.179,.351)
  box(water,0,0,.473,well_width-.17,well_length-.17,.099)
  if north:
   # Pairs of steps flank the running water.
   for x in (-2.93,2.93):stepcourt(x,-7,.77,3.4,5)
   for x in (-.63,.63):box(iv,x,0,.51,.073,13.69,.078)
  else:
   stepcourt(0,-7,.77,7.3,5)
   tileborder(0,0,.809,3.97,3.97)
   for i in range(3):
    y=(i-1)*.73
    cyl(cu,0,y,.56,.114,.148,12)
    for k in range(13):
     def point(t):
      return .63*t,y+.13*cos(i)*t,.71+1.83*t-1.95*t*t
     rod(water,point(k/13),point((k+1)/13),.013,.009,5)
  for s in (-1,1):
   x=5.06*s
   box(w,x,-5.26,6.95,2.99,2.99,.17)
   kiosk(w,x,-5.26,7.11,1.23)
   for i in range(21):
    y=(i-10)*.684
    rod(w,(x*1.14,y,5.79),(x*1.19,y,6.28),.08,.041,6)
  # Local X spans the short original axis. The old plan is rotated by 90 degrees.
  put(name + ' | water chamber and rooftop pavilions',408,centre,0,0 if north else pi)
rain_pavilions()
