from pathlib import Path
import random, math
random.seed(31)
P=Path(__file__).parent/'site/assets'
ink='#123d35'; cream='#f9edd2'; red='#933529'
a=[]
def add(s): a.append(s)
def path(d,fill='none',stroke='none',w=1): add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>')
def line(x,y,X,Y,c=ink,w=1):path(f'M{x} {y}L{X} {Y}','none',c,w)
def rect(x,y,w,h,c,edge='none'):add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" stroke="{edge}"/>')
def dot(x,y,r,c):add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')
add('''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 590">
<defs>
<radialGradient id="leather" cx="28%" cy="22%" r="79%"><stop stop-color="#da7251"/><stop offset=".44" stop-color="#b53927"/><stop offset=".8" stop-color="#8a241d"/><stop offset="1" stop-color="#511c18"/></radialGradient>
<clipPath id="ball"><circle r="141"/></clipPath>
<pattern id="engrave" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(34)"><path d="M0 0V5" stroke="#421515" stroke-width="1.4"/></pattern>
<pattern id="people" width="38" height="13" patternUnits="userSpaceOnUse"><path d="M0 11l4-3 3 3 5-7 4 5 6-6 3 6 6-4 5 6M1 2h3m23 0h3" fill="none" stroke="#f7e5c5" stroke-width="2.4"/></pattern>
<filter id="paper"><feTurbulence type="fractalNoise" baseFrequency=".48" numOctaves="3" stitchTiles="stitch"/></filter>
</defs>''')
rect(0,0,840,590,'#eeddb6')
dot(419,291,255,'#f9edcf')
for i in range(140):
 ang=i*math.pi/70; r=random.randint(168,194)
 line(round(419+r*math.cos(ang)),round(270+r*math.sin(ang)),round(419+620*math.cos(ang)),round(270+620*math.sin(ang)),'#bd9959',1 if i%4 else 2)
for x,y in [(75,122),(692,187),(139,249),(802,65)]:
 for n in range(14):
  d=random.randint(15,115); line(x-d,y+n*3,x+d,y+n*3,cream,3)
for x,y in [(202,129),(226,114),(186,99),(614,211),(633,200)]:path(f'M{x-10} {y}q8 -1 10 5q4 -8 12 -8q-9 4 -11 12z',ink)
# The ground, and two banks of lights
for flip in ['', 'translate(840 0) scale(-1 1)']:
 add(f'<g transform="{flip}">')
 for x,y,scale in [(79,198,1),(239,296,.56)]:
  add(f'<g transform="translate({x} {y}) scale({scale})">')
  for k in range(10):
   w=9+k; h=k*23;line(-w,h,w+1,h+23,ink,2);line(w,h,-w-1,h+23,ink,2)
  path('M-20 247L-8 0H8L20 247','none',ink,5)
  add('<g transform="rotate(12)">');rect(-60,-40,120,62,ink)
  for j in range(4):
   for i in range(9):dot(i*13-52,j*14-30,5,cream)
  add('</g></g>')
 path('M0 284 Q135 369 434 387V510H0Z',ink)
 for y in (285,309,346,371):path(f'M0 {y}Q135 {y+78} 434 {390+(y-285)*.55:.1f}','none',cream,4)
 for x in range(0,390,17):
  h=round(288+102*(1-(1-x/430)**2));line(x,h,x,h+19,cream,2)
 path('M0 317Q135 396 430 407L430 423Q143 413 0 343Z','url(#people)')
 path('M0 378Q135 437 430 446L430 475Q143 454 0 410Z','url(#people)')
 for x,y in [(25,294),(132,337),(195,358),(291,374)]:
  line(x,y,x,y-46,ink,2);path(f'M{x} {y-45}q14 -8 33 4l-32 8Z',red)
 add('</g>')
# Pavilion
for x,w,y in [(320,200,406),(361,118,383),(391,58,358)]:
 rect(x,y,w,65,cream,ink)
 for dx in range(6,w-10,14): rect(x+dx,y+6,8,17,ink)
 path(f'M{x-9} {y}l18 -13h{w-18}l18 13Z',ink)
path('M380 347L420 319L460 347Z',ink);dot(420,342,11,cream);line(420,342,420,334);line(420,342,426,344)
# Field
path('M0 403Q410 485 840 403V600H0Z','#487362',cream,6)
for n in range(-12,13):path(f'M{420+n*56} 443l{n*51} 155h53L{450+n*56} 443Z','#315f4f')
path('M0 412Q410 507 840 412','none',cream,3)
path('M393 459H447L528 590H312Z','#deb77d'); path('M344 556H496M387 469H453','none',cream,4)
for x in [411,420,429]:line(x,459,x,436,ink,4)
for i in range(500):
 x=random.randrange(840);y=random.randrange(470,590);line(x,y,x+random.randrange(1,9),y,'#d6c294' if i%3==2 else ink,.8)
# A hand-stitched ball, with circular etching
add('<g transform="translate(420 185) rotate(-32)">')
dot(0,0,144,'#522419');dot(0,0,141,'url(#leather)');add('<g clip-path="url(#ball)">')
for i in range(1,67):
 add(f'<ellipse cx="-34" cy="-45" rx="{i*3}" ry="{i*3}" fill="none" stroke="#4f1714" stroke-width="{i*.022:.2f}" opacity=".7"/>')
path('M-159 -10Q24 155 134 -108L154 170H-153Z','url(#engrave)')
for x in [-20,-15,-10,-5,0,5,10,15,20]:
 d=f'M{x} -145C{x-63} -76 {x-63} 76 {x} 145'; path(d,'none','#521913',5)
 if x!=0:add(f'<path d="{d}" fill="none" stroke="#f8d3a2" stroke-width="2.7" stroke-dasharray="7 3"/>')
path('M-132 -23Q-124 -91 -44 -128Q-111 -97 -132 -23','#f8d3a2')
add('</g></g>')
add('<rect width="840" height="590" filter="url(#paper)" opacity=".26" style="mix-blend-mode:multiply"/></svg>')
(P/'oval.svg').write_text('\n'.join(a))
