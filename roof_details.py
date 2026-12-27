section('03  ·  Chhatta Chowk')
start('Covered market | roof drainage and lightwell')
def market_roof():
 for s in (-1,1):
  for x,span in [(26.3125,35),(70.3125,35)]:
   box(b,x,7.99*s,12.584,span,.351,.522)
   box(c,x,7.99*s,13.106,span+.075,.465,.09)
   for k in range(16):
    y=s*7.82
    u=x+(k-7.5)*2.173
    box(rose,u,y,12.587,.113,.196,.441)
    box(c,u,y,12.988,.22,.287,.144)
    if k%4==1:
     box(rose,u,y+s*.36,12.563,.443,.843,.172)
     box(b,u-.168,y+s*.36,12.703,.108,.847,.099)
     box(b,u+.168,y+s*.36,12.703,.108,.847,.099)
  for i in (-1,1):
   j=len(F)
   box(b,0,0,8.48,3.91,.52,.97)
   box(c,0,0,9.45,3.98,.62,.15)
   for k in range(6):
    batt(b,(k-2.5)*.642,0,9.60,.627,.57,.299)
   rot(j,48.3125+i*3.088,s*5.51,-i*s*pi/4)
  box(b,48.3125,s*6.91,8.21,3.57,.64,1.239)
  box(c,48.3125,s*6.91,9.449,3.66,.76,.151)
  for x in (43.93,52.72):
   box(a,x,s*6.2,8.51,.463,3.74,4.08)
   frame(c,x,s*8.09,9.14,.363,2.93,.039,.12)
market_roof()
put('Covered market | roof drainage and lightwell')
