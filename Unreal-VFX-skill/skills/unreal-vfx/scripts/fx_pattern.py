"""Generate original, aligned Niagara mask fields. No asset inputs or UE dependencies.

python -B fx_pattern.py ink ./new-output --width 1024 --seed 17
Positive X follows the strip. One design unit spans one quarter of the width.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
from random import Random
import struct
import zlib

pi, sin, cos = math.pi, math.sin, math.cos


def clip(x):
    return min(1., max(0., x))


def unit(x):
    return int(255 * clip(x) + .5)


def save_mask(path, w, h, data):
    """A single 8-bit linear gray sample, no alpha or gamma chunk."""
    def chunk(name, payload):
        return (struct.pack(">I", len(payload)) + name + payload +
                struct.pack(">I", zlib.crc32(name + payload) & 0xffffffff))
    raw = b"".join(b"\0" + data[i:i+w] for i in range(0, w*h, w))
    stream = (b"\x89PNG\r\n\x1a\n" +
              chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0)) +
              chunk(b"IDAT", zlib.compress(raw, 8)) + chunk(b"IEND", b""))
    with path.open("xb") as handle:
        handle.write(stream)
    return hashlib.sha256(stream).hexdigest()


class Strips:
    """Scan-convert pressure-sensitive paths in a 4 x 1 domain at 2x resolution."""
    def __init__(self, width):
        self.w, self.h = 2*width, width//2
        self.sil = bytearray(self.w*self.h)
        self.tip = bytearray(self.w*self.h)

    def polygon(self, points, density, accent):
        w, h = self.w, self.h
        spans = {}
        x0, y0 = (v*h-.5 for v in points[-1])
        for x, y in points:
            x1, y1 = x*h-.5, y*h-.5
            if y1 != y0:
                step = (x1-x0)/(y1-y0)
                for j in range(max(0, math.ceil(min(y0,y1))), min(h, math.ceil(max(y0,y1)))):
                    spans.setdefault(j, []).append(x0 + (j-y0)*step)
            x0, y0 = x1, y1
        a, b = unit(density), unit(accent)
        for j, hits in spans.items():
            hits.sort()
            for left, right in zip(hits[::2], hits[1::2]):
                lo = j*w + max(0, math.ceil(left))
                hi = j*w + min(w, math.ceil(right))
                if lo >= hi:
                    continue
                if a == 0:  # intentional cut, including in any crossing detail
                    self.sil[lo:hi] = self.tip[lo:hi] = bytes(hi-lo)
                else:
                    for i in range(lo,hi):
                        if self.sil[i] < a:
                            self.sil[i] = a
                        if self.tip[i] < b:
                            self.tip[i] = b

    def stroke(self, path, radius, density=1, accent=0, steps=90):
        samples = [path(i/steps) for i in range(steps+1)]
        left, right = [], []
        for i, (x,y) in enumerate(samples):
            u,v = samples[max(0,i-1)]
            r,s = samples[min(steps,i+1)]
            dx,dy = r-u,s-v
            f = radius(i/steps) / max(1e-8, math.hypot(dx,dy))
            left.append((x-f*dy,y+f*dx))
            right.append((x+f*dy,y-f*dx))
        self.polygon(left + right[::-1],density,accent)

    def dot(self,x,y,r,density,accent,aspect=1.):
        self.polygon([(x+aspect*r*cos(i*pi/10),y+r*sin(i*pi/10)) for i in range(20)],
                     density,accent)


def ink(c, rng):
    """Tapered wet belly, separated bristle bundles and directional dry gaps."""
    pick = rng.uniform
    phase = pick(-.8,.8)
    def spine(t):
        return .52-.075*sin(4.7*t+phase) + .023*sin(13*t+phase) - .13*t**4

    def mark(start, end, offset, drag, thick, density, detail, bend=0):
        p, q = pick(-pi,pi), pick(-pi,pi)
        def xy(t):
            u = start+(end-start)*t
            y = (spine(u) + offset*(.45+.72*sin(pi*u)) + drag*(t**2) +
                 bend*sin(t*pi) + .004*sin(19*t+p) + .0017*sin(47*t+q))
            return .20+3.55*u,y
        def pressure(t):
            return max(0.,thick*(sin(pi*t)**.58)*(1.38-.83*t)*
                       (1+.16*sin(14*t+p)+.09*sin(41*t+q)+.075*sin(93*t+p)))
        c.stroke(xy,pressure,density,detail,165)

    mark(.018,.985,-.012,-.012,.119,.83,.12)
    for _ in range(46):
        o = pick(-.144,.133)
        start = pick(-.012,.14) + max(0.,o)*.62
        end = min(1., pick(.64,1.02)-abs(o)*.64)
        mark(start,end,o,pick(-.08,.07),pick(.007,.041),pick(.31,1),pick(.08,.55),pick(-.055,.055))
    for start, end, off, drag in [(0,.65,-.17,.02),(.18,.91,.15,-.08),(.42,1.,-.09,.05),
                                   (.06,.54,.22,-.04),(.35,.81,-.22,.05)]:
        for _ in range(7):
            mark(start+pick(0,.11), end-pick(0,.09), off+pick(-.021,.02),
                 drag+pick(-.035,.035),pick(.0013,.009),pick(.34,1),pick(.44,1))
    # Carve long negative shapes before laying down the final few stray hairs.
    mark(.27,.72,-.025,-.059,.017,0,0,.039)
    mark(.51,.90,.104,-.022,.022,0,0,-.036)
    for i in range(32):
        a=pick(.09,.76)
        mark(a,min(1.,a+pick(.06,.44)),pick(-.18,.19),pick(-.10,.09),
             pick(.010,.025) if i<5 else pick(.001,.006),0,0,pick(-.02,.02))
    for _ in range(44):
        a=pick(.065,.67)
        mark(a,min(1.,a+pick(.1,.44)),pick(-.18,.19),pick(-.047,.033),
             pick(.0007,.0048),pick(.37,1),pick(.52,1))
    for _ in range(100):
        u=pick(.05,.87)
        y=spine(u)+rng.choice((-1,1))*pick(.15,.34)
        c.dot(.20+3.55*u,y,.001+.012*rng.random()**2,pick(.35,.9),pick(.32,1),pick(1,3))


def feather(c,rng):
    """Asymmetric curved rachis, grouped vanes with gaps of different depth."""
    pick=rng.uniform
    bend=pick(.073,.119)
    def xy(u):
        return .155+3.66*u,.68-bend*sin(3.85*u)-.33*u+.028*sin(8*u)

    for side in (-1,1):
        groups=[]
        for _ in range(7 if side==1 else 5):
            groups.append((pick(.17,.84),pick(.004,.026),pick(.16,.66)))
        count=rng.randint(74,99)
        for i in range(count):
            u=.08+.894*(i+pick(-.14,.14))/count
            w=clip((u-.08)/.89)
            scale=sin(pi*w**.79)**.84
            split=sum(depth*math.exp(-((u-center)/width)**2) for center,width,depth in groups)
            height=(.237 if side<0 else .338)*scale*(1-min(.88,split))
            height*=pick(.91,1.035)*(1+.06*sin(31*u))
            reach=(.108+.050*sin(pi*w))*(1-.63*split)*pick(.91,1.06)
            reach*=min(1.,(.999-u)*3.1)
            fray=(.008*sin(73*u)+pick(-.01,.01))*scale
            def barb(t):
                x,y=xy(u+reach*t**1.25)
                return x,y+side*(height*(1.52*t-.52*t*t)+fray*t*t)
            thick=pick(.009,.019)*(1-.36*w)
            c.stroke(barb,lambda t: thick*(1-t**2.4)**.8,pick(.62,1),pick(.04,.49),30)
            if rng.random()<.72:
                c.stroke(barb,lambda t: .0028*sin(pi*t)**.76,pick(.78,1),pick(.68,1),30)
    c.stroke(xy,lambda t: .015*(1-t)**.64,1,.85)
    c.stroke(lambda t:(xy(t)[0],xy(t)[1]-.004*(1-t)),lambda t:.004*(1-t)**.68,1,1)
    for _ in range(18):
        u=pick(.054,.16)
        side=rng.choice((-1,1))
        ht=pick(.02,.102)
        c.stroke(lambda t:(xy(u+.078*t)[0],xy(u+.078*t)[1]+side*ht*sin(t*1.98)),
                 lambda t:.0029*sin(pi*t)**.65,.75,.62,28)


def cloud(c,rng):
    """Calligraphic scrolls and their echo lines; no repeating tile seam."""
    pick=rng.uniform
    phase=pick(0,pi)
    def base(x):
        return .51+.041*sin(3*x+phase)-.047*sin(1.5*x)
    for j in range(5):
        offset=[0,.039,-.041,.068,-.067][j]
        def ribbon(t):
            x=.14+t*3.71
            return x,base(x)+offset*sin(pi*t)**.7
        c.stroke(ribbon,lambda t: (.026 if j==0 else .004)*sin(pi*t)**.76,1,.76 if j==0 else .34)
    def coil(cx,side,rad,length):
        cy=base(cx)+side*rad
        turns=pick(1.08,1.34)
        def curl(t):
            if t<.45:
                k=t/.45
                x=cx-length*(1-k)
                return x,base(x)+side*(rad*.27*sin(pi*k)**2)
            k=(t-.45)/.55
            a=turns*2*pi*k
            r=rad*(1-.91*k)**1.14
            return cx+1.18*r*sin(a),cy-side*r*cos(a)
        c.stroke(curl,lambda t:rad*(.073+.09*sin(pi*t))*sin(pi*t)**.42,.93,.18,215)
        c.stroke(curl,lambda t:rad*.032*sin(pi*t)**.43,1,1,215)
        x,y=curl(1)
        c.dot(x,y,.069*rad,1,.84)
        for j in range(2):
            def echo(t):
                a=pi*(.2+1.22*t)
                r=(1.05+.18*j-.53*t)*rad
                return cx+1.26*r*sin(a),cy-side*r*cos(a)
            c.stroke(echo,lambda t:.027*rad*sin(pi*t)**.63,.86,.71)
        a=pick(.87,1.5)*pi
        for j in range(3):
            a+=.16
            c.dot(cx+1.26*rad*sin(a),cy-side*.99*rad*cos(a),rad*(.056-.012*j),1,.97)
    for x,s,r,l in [(.83,-1,.13,.63),(1.37,1,.16,.95),(2.00,-1,.202,1.23),
                    (2.60,1,.147,.87),(3.06,-1,.112,.65),(3.52,1,.078,.41)]:
        coil(x+pick(-.035,.035),s,r*pick(.86,1.04),l)


def fields(c,seed):
    w,h=c.w//2,c.h//2
    channels={k:bytearray(w*h) for k in ("Shape","Detail","Erode","Travel")}
    rng=Random(seed+97)
    phase=rng.uniform(-pi,pi)
    border=max(2,h//32)
    for j in range(border,h-border):
        v=(j+.5)/h
        for i in range(border,w-border):
            u=(i+.5)/w
            k=j*w+i
            x=2*(j*c.w+i)
            def area(buf):
                return (buf[x]+buf[x+1]+buf[x+c.w]+buf[x+c.w+1])/1020.
            a,b=area(c.sil),area(c.tip)
            # Values outside the silhouette are inert when gated by Shape.
            if not a:
                continue
            channels["Shape"][k]=unit(a)
            channels["Detail"][k]=unit(min(a,b))
            wave=sin(13*u+7*v+phase)+.5*sin(47*u-21*v)
            grain=sin(79*v+9*sin(10*u+phase)+6*u)
            order=.37*a+.24*b+.25*u+.10*wave+.065*grain+.045*rng.random()
            channels["Erode"][k]=unit(max(.02,order))
            channels["Travel"][k]=unit(u)
    return channels


def generate(style, seed, width, folder):
    folder=Path(folder).expanduser().resolve()
    skill_dir=Path(__file__).resolve().parents[1]
    if folder==skill_dir or skill_dir in folder.parents or any(p.lower()=="content" for p in folder.parts):
        raise ValueError("Use a new output directory outside the skill and Content.")
    if width not in (256,512,1024,2048,4096):
        raise ValueError("Width must be one of 256, 512, 1024, 2048 or 4096.")
    folder.mkdir(parents=True,exist_ok=False)
    src=Strips(width)
    {"ink":ink,"feather":feather,"cloud":cloud}[style](src,Random(seed))
    out={"version":1,"pattern":style,"seed":seed,"width":width,"height":width//4,
         "signal":"linear grayscale R, no alpha, non-tiling, +U left to right",
         "usage":{"Shape":"coverage","Detail":"ornament within coverage",
                  "Travel":"low reveals first, gate with Shape",
                  "Erode":"low erodes first, gate with Shape"},
         "sha256":{}}
    for role,data in fields(src,seed).items():
        filename="T_%s_%s.png"%(style.title(),role)
        out["sha256"][filename]=save_mask(folder/filename,width,width//4,data)
    with (folder/"manifest.json").open("x",encoding="utf8") as handle:
        json.dump(out,handle,indent=2)
    return out


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("style",choices=("ink","feather","cloud"))
    cli.add_argument("output",type=Path)
    cli.add_argument("--seed",type=int,default=17)
    cli.add_argument("--width",type=int,default=1024)
    args=cli.parse_args()
    try:
        result=generate(args.style,args.seed,args.width,args.output)
        print(json.dumps(result))
    except (OSError,ValueError) as error:
        cli.error(str(error))
