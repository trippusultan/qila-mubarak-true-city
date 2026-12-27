# Thin falling water joins the visible lintel to the catch basin.
section('Sawan')
start('Rain pavilion | falling veil')
for i in range(97):
 x=400.73+i*.152
 def edge(k,z):
  u=400.73+k*.152
  return u,292.99+.009*sin(u*13.51+z*3.61)+.017*cos(u*6.938-z*11.24),z
 for j in range(16):
  z=.855+j*.268
  if (13*i+7*j)%41 in (0,1):continue
  face(water,edge(i,z),edge(i+.21+(.145 if i%5==0 else 0),z+.026),edge(i+.21+(.145 if i%5==0 else 0),z+.291),edge(i,z+.274))
put('Rain pavilion | falling veil')
