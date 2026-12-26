"""GEMMA-EMMA-Musi: selbst komponiert, keine fremden Rechte. Startpiepsen (5 s), dann Après-Ski-Polka mit Beat.
Aufruf: python3 tools/emma_musi.py <ausgabe.wav>"""
import sys, subprocess, os, tempfile, wave
import numpy as np
from midiutil import MIDIFile
SR=44100;BPM=140;VOR=5.0
F,B,C=[53,57,60],[53,58,62],[52,55,60];BASS={'F':(41,36),'B':(46,41),'C':(36,43)};AK={'F':F,'B':B,'C':C}
FOLGE='FFBCFBCF'
MEL=[[(0,72,.5),(.5,77,.5),(1,81,1),(2,79,.5),(2.5,77,.5),(3,81,1)],[(0,84,1),(1,81,.5),(1.5,84,.5),(2,81,1),(3,77,1)],
[(0,82,1),(1,79,.5),(1.5,82,.5),(2,86,1),(3,82,1)],[(0,84,.5),(.5,82,.5),(1,79,1),(2,76,.5),(2.5,79,.5),(3,72,1)],
[(0,72,.5),(.5,77,.5),(1,81,1),(2,79,.5),(2.5,77,.5),(3,81,1)],[(0,86,1),(1,82,.5),(1.5,86,.5),(2,82,1),(3,79,1)],
[(0,84,.5),(.5,84,.5),(1,82,.5),(1.5,79,.5),(2,76,1),(3,79,1)],[(0,81,.5),(.5,79,.5),(1,77,2.6)]]
LEITER=[0,2,4,5,7,9,10]
def terz(n): # Terz tiefer in F-Dur
    s=[x for x in range(40,100) if (x-5)%12 in (0,2,4,5,7,9,11)];return s[s.index(n)-2]
def midi(p):
    m=MIDIFile(10,deinterleave=False)
    for t in range(10): m.addTempo(t,0,BPM)
    # Ziehharmonika, Trompete, 2. Trompete, Tuba, Begleit-Ziehharmonika, Synth, Posaune
    for ch,(pr,vol,pan) in {0:(21,112,54),1:(56,104,74),2:(56,84,50),3:(58,122,64),4:(21,78,86),5:(81,66,64),6:(57,86,36),7:(38,92,64)}.items():
        m.addProgramChange(ch,ch,0,pr);m.addControllerEvent(ch,ch,0,7,vol);m.addControllerEvent(ch,ch,0,10,pan);m.addControllerEvent(ch,ch,0,91,38)
    for k,a in enumerate(FOLGE):
        b=k*4;ende=k==7
        for q,n,l in MEL[k]:
            m.addNote(0,0,n,b+q,l*.92,112);m.addNote(0,0,terz(n),b+q,l*.92,92);m.addNote(1,1,n,b+q,l*.82,104);m.addNote(2,2,terz(n),b+q,l*.82,92);m.addNote(5,5,n,b+q,l*.7,88)
            if k>=4: m.addNote(6,6,n-12,b+q,l*.8,90)
        g=BASS[a]
        for s in range(4):
            if ende and s>1: break
            m.addNote(3,3,g[(s//2)%2] if s%2==0 else g[(s//2)%2]+12,b+s,.55 if s%2==0 else .3,118 if s%2==0 else 70)
            for h in (0,.5): m.addNote(7,7,g[0],b+s+h,.4,84)
            for n in AK[a]: m.addNote(4,4,n+12,b+s+.5,.32,96)
            for n,v,o in ((36,122,0),(42,74,.25),(46,86,.5),(42,70,.75)): m.addNote(9,9,n,b+s+o,.2,v)
            if s%2: m.addNote(9,9,39,b+s,.2,112);m.addNote(9,9,38,b+s,.2,96)
            m.addNote(9,9,54,b+s+.5,.2,70)
        if k in(0,4) or ende: m.addNote(9,9,49,b+(1 if ende else 0),2,112)
        if ende:
            m.addNote(9,9,36,b+1,.4,124)
            for n in F+[65]: m.addNote(4,4,n+12,b+1,2.5,92)
        if k==3 or k==6:
            for i in range(4): m.addNote(9,9,[50,48,47,45][i],b+3+i*.25,.2,104)
    with open(p,'wb') as f:m.writeFile(f)
def lies(p):
    w=wave.open(p);a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768;return a.reshape(-1,2)
def baue(out):
    t=tempfile.mkdtemp();mi,wv=t+'/m.mid',t+'/m.wav';midi(mi)
    sf=next(x for x in('/usr/share/sounds/sf2/FluidR3_GM.sf2','/usr/share/sounds/sf2/TimGM6mb.sf2') if os.path.exists(x))
    subprocess.run(['fluidsynth','-ni','-g','0.7','-r',str(SR),'-F',wv,sf,mi],check=True,capture_output=True)
    mus=lies(wv);n=int((VOR+15.2)*SR);x=np.zeros((n,2),np.float32);s0=int(VOR*SR)
    mus=mus/np.abs(mus).max()*.95;l=min(len(mus),n-s0);x[s0:s0+l]=mus[:l]
    def ton(start,f,d,v):
        z=np.arange(int(d*SR))/SR;h=np.minimum(1,np.minimum(z/.004,(d-z)/.02));y=(np.sin(2*np.pi*f*z)+.25*np.sin(4*np.pi*f*z))*h*v
        i=int(start*SR);x[i:i+len(y)]+=y[:,None]
    def bums(start,v):
        z=np.arange(int(.32*SR))/SR;y=np.sin(2*np.pi*(48*z+9*(1-np.exp(-z*28))))*np.exp(-z*11)*v;i=int(start*SR);x[i:i+len(y)]+=y[:,None]
    r=np.random.default_rng(5)
    for i in range(5):ton(i,880,.14,.34);bums(i,.8);bums(i+.5,.45)
    ton(5,1760,.5,.3)
    # Anschwellendes Rauschen vor dem Start
    z=np.arange(int(2.5*SR))/SR;y=np.diff(r.normal(0,1,len(z)+1))*(z/2.5)**2.2*.13;i=int(2.5*SR);x[i:i+len(z)]+=y[:,None]
    for i in range(16):
        s=4+i/16;q=np.arange(int(.05*SR))/SR;y=r.normal(0,1,len(q))*np.exp(-q*70)*(.1+.016*i);a=int(s*SR);x[a:a+len(y)]+=y[:,None]
    x=np.tanh(x*1.25)
    w=wave.open(t+'/x.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-1,1)*32000).astype('<i2').tobytes());w.close()
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',t+'/x.wav','-af','loudnorm=I=-14:TP=-1.2:LRA=11,afade=t=out:st=18.9:d=0.6','-t','19.5','-ar','44100',out],check=True)
if __name__=='__main__':baue(sys.argv[1])
