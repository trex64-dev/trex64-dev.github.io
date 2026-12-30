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
