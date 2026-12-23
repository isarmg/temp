"""Pixel ratio sensitivity on flat cube faces; not a survey measurement."""
import random,statistics
# resized from 2500-square original to 1000-square; centre/horizon 500.
# approximate adjacent shared posts (x), lower foot y and upper frame y.
SAMPLES=((300,386,550,433),(704,802,556,435))
rng=random.Random(117); widths=[]; heights=[]
for i in range(4096):
    a,b,ground,top=SAMPLES[i%2]; eye=rng.uniform(1.45,1.70);horizon=500+rng.uniform(-3,3)
    a+=rng.uniform(-2,2);b+=rng.uniform(-2,2);ground+=rng.uniform(-3,3);top+=rng.uniform(-3,3)
    widths.append(eye*abs(b-a)/(ground-horizon));heights.append(eye*(ground-top)/(ground-horizon))
def report(name,a):
    q=statistics.quantiles(a,n=100);print(name,'5/50/95 percentile',*(round(x,3) for x in (q[4],statistics.median(a),q[94])))
report('nominal bay width m',widths);report('approximate high frame height m',heights)
