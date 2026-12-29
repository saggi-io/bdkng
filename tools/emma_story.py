#!/usr/bin/env python3
"""GEMMA EMMA!: macht aus jedem Rennplakat ab 28.12.2026 ein Story-Bild (1080 x 1920) als emma/karten/<id>-story.jpg.
Das Plakat bleibt unverändert und liegt in der Fläche, die Instagram und Facebook nicht mit Knöpfen verdecken."""
import hashlib,json,os,re,subprocess
from emma_karte import mit_bib
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));Z=W+'/emma/karten/'
def story(quelle,ziel):
    subprocess.run(['convert','(',quelle,'-resize','270x480^','-gravity','center','-extent','270x480','-blur','0x14','-resize','1080x1920!','-fill','#0A2560','-colorize','78',')',
        '(',quelle,'-resize','1000x',')','-gravity','north','-geometry','+0+285','-composite','-strip','-quality','90',ziel],check=True)
def liste():
    """Die letzten Rennkarten als emma/karten/liste.json, für das Fotoplakat (emma/plakat.html)."""
    art=lambda k:3 if k['typ']=='ergebnis' and not k.get('zwischen') else 2 if k['typ']=='ergebnis' else 1 if k['typ']!='ankuendigung' else -1 if k.get('vorab') else 0
    l=[dict(mit_bib(json.load(open(W+'/data/emma-karten/'+n))),id=n[:-5]) for n in os.listdir(W+'/data/emma-karten') if re.fullmatch(r'[a-z0-9-]+\.json',n)]
    l=sorted((k for k in l if k.get('rennen') and k.get('datum','')>='2026-12-28'),key=lambda k:(k['datum'],art(k)),reverse=True)[:16]
    t=json.dumps(l,ensure_ascii=False,indent=1);z=Z+'liste.json'
    if not os.path.exists(z) or open(z).read()!=t: open(z,'w').write(t)
if __name__=='__main__':
    liste()
    for n in sorted(os.listdir(W+'/data/emma-karten')):
        if not re.fullmatch(r'[a-z0-9-]+\.json',n): continue
        k=json.load(open(W+'/data/emma-karten/'+n));i=n[:-5]
        if not k.get('rennen') or k.get('datum','')<'2026-12-28' or not os.path.exists(Z+i+'.jpg'): continue
        s=hashlib.sha256(open(Z+i+'.jpg','rb').read()+open(__file__,'rb').read()).hexdigest();m=Z+i+'-story.txt'
        if os.path.exists(Z+i+'-story.jpg') and os.path.exists(m) and open(m).read()==s: continue
        story(Z+i+'.jpg',Z+i+'-story.jpg');open(m,'w').write(s);print(i+'-story')
