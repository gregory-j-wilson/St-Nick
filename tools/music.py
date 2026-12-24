"""Render the CC0 scores (mid/*.mid) with a General MIDI soundfont. Usage: music.py NAME"""
import sys,types,os,numpy as np,soundfile as sf,mido
sys.modules.setdefault('pyaudio',types.ModuleType('pyaudio'))  # only needed for live playback
import tinysoundfont
SR=44100
STR,CEL,GLO,HARP,OBOE,CELLO,HARPSI,FLUTE,CHOIR=48,8,9,46,68,42,6,73,52
def events(path,rate):
    """(time, track, note, velocity) for every note on and off, in seconds"""
    m=mido.MidiFile(path); ev=[]
    tempos=[(0,500000)]; 
    for t in m.tracks:
        k=0
        for x in t:
            k+=x.time
            if x.type=='set_tempo': tempos.append((k,x.tempo))
    tempos.sort(key=lambda a:a[0])
    def sec(k):
        s=0
        for i,(a,b) in enumerate(tempos):
            e=tempos[i+1][0] if i+1<len(tempos) else k
            if k>a: s+=(min(k,e)-a)*b/1e6/m.ticks_per_beat
        return s/rate
    for n,t in enumerate(m.tracks):
        k=0
        for x in t:
            k+=x.time
            if x.type in('note_on','note_off'): ev.append((sec(k),n,x.note,x.velocity if x.type=='note_on' else 0))
    return sorted(ev,key=lambda e:(e[0],e[3]>0))
def render(ev,layers,tail=3.5):
    """layers: (track, program, transpose, gain, top-line only)"""
    s=tinysoundfont.Synth(samplerate=SR,gain=-6); f=s.sfload(os.environ['SOUNDFONT'])
    for c,l in enumerate(layers): s.program_select(c+(c>8),f,0,l[1])
    tops={}
    for t,n,p,v in ev:
        if v: tops[(n,round(t,3))]=max(p,tops.get((n,round(t,3)),0))
    out=[];now=0;held={}
    def gen(d):
        k=int(d*SR)
        if k>0: out.append(np.frombuffer(bytes(s.generate(k)),np.float32).reshape(-1,2).mean(1).copy())
        return max(k,0)/SR
    for t,n,p,v in ev:
        now+=gen(t-now)
        for c,(tr,pr,tp,g,top) in enumerate(layers):
            ch=c+(c>8)
            if tr!=n: continue
            if v:
                if top and tops[(n,round(t,3))]!=p: continue
                s.noteon(ch,p+tp,int(min(127,78*g))); held[(ch,p)]=held.get((ch,p),0)+1
            elif held.get((ch,p),0)>0:
                held[(ch,p)]-=1
                if not held[(ch,p)]: s.noteoff(ch,p+tp)
    gen(tail); return np.concatenate(out)
def hall(a,wet=.28,secs=2.2):
    n=int(secs*SR); r=np.random.default_rng(24).standard_normal(n)*np.exp(-np.arange(n)/SR*3.2)
    r=np.convolve(r,np.ones(7)/7,'same'); r/=np.sqrt((r**2).sum())
    N=1<<int(np.ceil(np.log2(len(a)+n))); w=np.fft.irfft(np.fft.rfft(a,N)*np.fft.rfft(r,N),N)[:len(a)]
    return a+w*wet
V1=[(1,STR,0,.8,0),(2,STR,0,.8,0),(1,CEL,12,.75,1),(2,HARP,0,.6,0)]
V2=[(1,STR,0,1.05,0),(2,STR,0,1,0),(1,OBOE,0,.8,1),(1,GLO,12,.4,1),(2,CELLO,-12,.5,0),(1,CHOIR,0,.6,0)]
CAROLS=dict(noel=.86,midnight=.72,silent=.9,green=.85,adeste=1.35)
name=sys.argv[1]
if name.startswith('corelli'):
    a=render(events(f'mid/{name}.mid',1.0),[(1,STR,0,.95,0),(2,STR,0,.85,0),(3,STR,0,.75,0),(4,STR,0,.8,0),(4,HARPSI,0,.45,0),(1,FLUTE,0,.45,0)])
else:
    e=events(f'mid/{name}-0.mid',CAROLS[name]); a=render(e,V1,.4)
    if len(a)/SR<62: a=np.concatenate([a,render(e,V2)])
a=hall(a); a/=np.abs(a).max()/.8
os.makedirs('mus',exist_ok=True); sf.write(f'mus/{name}.wav',a,SR); print(name,round(len(a)/SR),'rms',round(float(np.sqrt((a**2).mean())),3))
