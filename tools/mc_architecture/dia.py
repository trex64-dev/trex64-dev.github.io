"""Small SVG helper: every coordinate is given by hand, the helper only writes the marks."""
from html import escape as e
DEFS='<defs><marker id="{i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" class="ar"/></marker></defs>'
class D:
    def __init__(s,name,w,h,label):
        s.name,s.w,s.h,s.label=name,w,h,label; s.back=[]; s.o=[]; s.top=[]
    def group(s,x,y,w,h,title,cls='gp'):
        s.back.append(f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/>')
        s.top.append(f'<text class="gt" x="{x+12}" y="{y+19}">{e(title)}</text>')
    def box(s,x,y,w,h,title,lines=(),cls='bn',mono=()):
        s.o.append(f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="6"/>')
        yy=y+18
        if title:
            s.o.append(f'<text class="ti" x="{x+10}" y="{yy}">{e(title)}</text>'); yy+=16
        for i,l in enumerate(lines):
            c='mo' if l.startswith('`') else 't2'
            s.o.append(f'<text class="{c}" x="{x+10}" y="{yy}">{e(l.lstrip("`"))}</text>'); yy+=14.5
        assert yy-14.5<=y+h-5 or not lines, (s.name,title,'text runs out of the box',yy-14.5,y+h)
    def arrow(s,*pts,label=None,at=None,anchor='middle',cls='ln',both=False,head=True):
        d='M'+'L'.join(f'{x} {y}' for x,y in pts)
        m=f' marker-end="url(#a-{s.name})"' if head else ''
        if both: m+=f' marker-start="url(#a-{s.name})"'
        s.o.append(f'<path class="{cls}" d="{d}"{m}/>')
        if label:
            if at is None:
                (x1,y1),(x2,y2)=pts[0],pts[-1]; at=((x1+x2)/2,(y1+y2)/2-6)
            for i,l in enumerate(label.split('\n')):
                s.top.append(f'<text class="la" text-anchor="{anchor}" x="{at[0]}" y="{at[1]+i*13}">{e(l)}</text>')
    def text(s,x,y,t,cls='t2',anchor='start'):
        s.top.append(f'<text class="{cls}" text-anchor="{anchor}" x="{x}" y="{y}">{e(t)}</text>')
    def line(s,x1,y1,x2,y2,cls='lf'):
        s.back.append(f'<path class="{cls}" d="M{x1} {y1}L{x2} {y2}"/>')
    def rect(s,x,y,w,h,cls,rx=0):
        s.o.append(f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/>')
    def inner(s): return DEFS.format(i='a-'+s.name)+''.join(s.back+s.o+s.top)
    def html(s):
        return f'<svg class="dia" id="d-{s.name}" viewBox="0 0 {s.w} {s.h}" style="min-width:{round(s.w*.93)}px" role="img" aria-label="{e(s.label)}">{s.inner()}</svg>'
    def standalone(s,css):
        return f'<svg xmlns="http://www.w3.org/2000/svg" class="dia" viewBox="0 0 {s.w} {s.h}" width="{s.w}" height="{s.h}" role="img" aria-label="{e(s.label)}"><style>{css}</style><rect width="{s.w}" height="{s.h}" fill="#ffffff"/>{s.inner()}</svg>'
class Q(D):
    """A sequence diagram: lifelines from left to right, time runs down. The height comes from the messages."""
    def __init__(s,name,w,label,cols,over=()):
        super().__init__(name,w,0,label); s.x={}; t=30 if over else 0; s.y=78+t; s.t=t
        for x1,x2,title in over: s.group(x1,4,x2-x1,s.t+58,title)
        for key,x,title,sub,cls,bw in cols:
            s.x[key]=x; s.box(x-bw/2,10+t,bw,44,title,[sub],cls)
    def msg(s,a,b,text,back=False):
        """An arrow from a to b with its text above it; back: an answer (dashed). a == b: work inside one lifeline, the text beside it."""
        lines=text.split('\n'); xa,xb=s.x[a],s.x[b]; cls='ld' if back else 'ln'
        if a==b:
            for i,l in enumerate(lines): s.text(xa+32,s.y+4+i*13,l,'sl')
            h=max(16,13*len(lines)-3)
            s.arrow((xa,s.y-4),(xa+24,s.y-4),(xa+24,s.y-4+h),(xa+3,s.y-4+h),cls=cls); s.y+=h+20
        else:
            for i,l in enumerate(lines): s.text((xa+xb)/2,s.y+i*13,l,'sl','middle')
            s.y+=13*len(lines)-6; s.arrow((xa,s.y),(xb-(3 if xb>xa else -3),s.y),cls=cls); s.y+=24
    def frame(s,title,x1,x2):
        s._f=(title,x1,x2,s.y-6); s.y+=30
    def end(s):
        t,x1,x2,y=s._f; s.back.append(f'<rect class="gp" x="{x1}" y="{y}" width="{x2-x1}" height="{s.y-y-4}" rx="8"/>'); s.text(x1+12,y+19,t,'sl gt'); s.y+=20
    def done(s):
        for x in s.x.values(): s.line(x,54+s.t,x,s.y,'lf')
        s.h=round(s.y+10); return s
