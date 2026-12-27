# Keep canopy within the central bay of the inner arcade.
for name in ['Bengal throne balcony','Throne | raised marble']:
 ff=units[name][0]
 for i,quad in enumerate(ff):
  if min(x for x,y,z in quad)<344:continue
  ff[i]=tuple((354.22+(x-354.22)*.755,y*.534,1.24+(z-1.24)*.873) for x,y,z in quad)
section('20  ·  Public durbar')
start('Darbar rail')
for k in [-1,1]:
 y=k*5.49
 for h in [.31,.86]:box(b,0,y,h,59.4,.13,.15)
 for i in range(37):
  x=-29+i*1.611
  lat(b,x,y,0,[(.102,0),(.126,.16),(.089,.27),(.063,.73),(.122,.97),(.086,1.05)],8)
  oval(cu,x,y,1.068,.076,.076,.106,8)
put('Darbar rail',301,0,.012)
for k in [-1,1]:
 for i in range(28):
  x=R(312,328);y=k*R(7.06,22.5)
  put('Attendant'+str(i%10),x,y,.012,D-k*R(.17,.81),R(.92,1.064),1)
 for j in range(7):
  put('Attendant'+str((j+2)%10),338.16+k*.51,k*(4.4+j*.82),1.248,D-k*R(.19,.72),R(.93,1.06),1)
# Bracket detail and carved roundels at the front
start('Damascene sunburst')
rosette(0,0,0,.21,-1)
for k in [-1,1]:
 for n in range(7):
  t=n*.12;leafstone(k*(.22+t),0,-t*t*.74,k*.13,-.18,.028,cu,.017)
for i in range(9):
 for k in [-1,1]:
  y=(i-4)*6.211+k*1.78;put('Damascene sunburst',333.609,y,8.097,-D)
start('Majlis cushions')
for k in [-1,1]:
 box(car,350.39,0,3.38,2.13,3.1,.052)
 oval(silk[3],351.04,k*.62,3.58,.33,.58,.153)
 rod(g,(350.9,k*.11,3.72),(350.9,k*1.16,3.72),.032,n=8)
for k in [-1,1]:
 for z in (1.63,1.87,2.84,2.93):
  box(w,350.11,k*2.13,z,3.34,.112,.054)
put('Majlis cushions')
# Along the western watercourse
start('Garden embankment')
for x in [-50,-54]:
 box(b,x,10,-.079,.32,46,.18)
for k in range(20):
 box(rd,-52,-12.66+k*2.25,-.073,3.79,2.22,.089)
put('Garden embankment')
