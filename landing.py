section('28  ·  Shah Burj | emperor’s tower')
start('Waterworks | junction basin')
def stepped_tank():
 # Small junction cistern receives the central chute and feeds the offset run.
 box(b,487,286,-.16,6.72,5.16,1.027)
 box(ma,487,286,.867,6.84,5.28,.115)
 box(water,487,286,.983,6.321,4.77,.084)
 for k in (-1,1):
  box(w,487+k*3.24,286,.977,.34,5.24,.394)
  for d in (-1,1):
   x=487-k
   stop=487+d*3.14
   gap=x+d*.71
   box(w,(gap+stop)*.5,286+k*2.452,.974,abs(gap-stop),.342,.395)
  box(w,486+k*.891,294.5,1.001,.269,12.56,.258)
  for i in range(6):
   box(w,486+k*.898,289.5+2*i,1.255,.284,1.998,.052)
 for k in (-1,1):
  x=486+k*6.81
  box(rd,x,294.61,-.111,9.81,10.33,.188)
  for j in range(16):
   u=x-4.81+j*.64
   box(rose,u,294.61,.078,.013,10.24,.003)
  for i in range(10):box(rose,x,290.04+i*1.01,.078,9.77,.013,.003)
  for y in [290.46,298.79]:
   for m in [-1,1]:
    xx=x+m*2.21
    for p in [-1,1]:lat(b,xx+p*.86,y,.078,[(.199,0),(.184,.103),(.117,.216),(.161,.31),(.214,.354)],12)
    box(rose,xx,y,.405,2.44,.742,.147)
    box(c,xx,y,.552,2.48,.733,.035)
stepped_tank()
put('Waterworks | junction basin')
