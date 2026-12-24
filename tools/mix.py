"""Mix voices and music into one old-radio programme: ../programme.mp3 and app/programme.js"""
import numpy as np,soundfile as sf,json,subprocess,os
from stories import *
SR=44100
os.makedirs('tmp',exist_ok=True)
def load(p,flt):
    o='tmp/'+os.path.basename(p); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p,'-af',flt,'-ar',str(SR),'-ac','1',o],check=True)
    return sf.read(o,dtype='float32')[0]
VOICE='highpass=f=230:p=2,lowpass=f=4600:p=2,equalizer=f=1900:t=q:w=1:g=3,acompressor=threshold=0.09:ratio=3.5:attack=8:release=160:makeup=2'
TUNE='highpass=f=110,lowpass=f=6500'
def voice(n):
    a=load(f'wav/{n}.wav',VOICE); a=a/np.sqrt((a[np.abs(a)>.01]**2).mean())*.15
    return np.tanh(a*1.5)/1.5
tune={n:load(f'mus/{n}.wav',TUNE) for n in('corelli6','corelli1','corelli3')}
songs={b[0]:load(f'mus/{b[0]}.wav',TUNE) for b in BREAKS.values()}
def bell():
    t=np.arange(int(SR*1.8))/SR
    return sum(np.where(t>j*.17,np.sin(2*np.pi*f*(t-j*.17))*np.exp(-np.clip(t-j*.17,0,9)*4),0) for j,f in enumerate((784,988,1175)))*.07
# timeline: (start sample, audio), and the spans where the bed plays, with speech spans to duck under
clips=[];speech=[];beds=[];chap=[];t=2.4
def say(a):
    global t
    i=int(t*SR); clips.append((i,a)); speech.append((i,i+len(a))); t+=len(a)/SR
bs=1.2; t+=5.5; say(voice('intro')); t+=3.2
for i,(title,place,src,url,date,text) in enumerate(ST,1):
    chap.append(dict(kind='story',title=title,place=place,source=src,url=url,date=date,at=round(t,2),
        text=text.replace('Mayor of the Nick You','Mayor of the NICU').replace('Georgeann','Georgann').split('\n')))
    clips.append((int(t*SR),bell())); t+=1.1; say(voice(f'story{i:02}'))
    if i in BREAKS:
        n,nm,_=BREAKS[i]; t+=1.6; chap.append(dict(kind='music',title=nm,place='Music for the road',at=round(t,2)))
        say(voice(f'break{i}')); beds.append((bs,t+.4)); t+=.5; s=songs[n]*.95
        clips.append((int(t*SR),s)); t+=len(s)/SR-1.2; bs=t-.4
    t+=3.4
say(voice('outro')); t+=9; beds.append((bs,t)); total=int((t+.8)*SR)
mix=np.zeros(total,np.float32)
duck=np.full(total,.62,np.float32)
for a,b in speech: duck[max(0,a-int(.5*SR)):b+int(.1*SR)]=.105
k=int(.7*SR); c=np.cumsum(np.concatenate([np.full(k,.62),duck])); duck=((c[k:]-c[:-k])/k).astype(np.float32)[:total]
for j,(a,b) in enumerate(beds):
    i,e=int(a*SR),min(int(b*SR),total); src=tune[('corelli6','corelli1','corelli3')[j%3]]
    if len(src)<e-i: src=np.concatenate([src,tune['corelli6']])
    x=np.resize(src,e-i).copy(); f=int(1.5*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f); mix[i:e]+=x*duck[i:e]
for i,a in clips:
    a=a[:total-i]; mix[i:i+len(a)]+=a
# tuning in, then a faint valve-radio crackle all the way through
r=np.random.default_rng(1924); n=int(2.6*SR); u=np.arange(n)/SR
st=np.convolve(r.standard_normal(n),np.ones(9)/9,'same')*.11; sw=np.sin(2*np.pi*np.cumsum(500+1500*np.abs(np.sin(u*2.6)))/SR)*.035
mix[:n]+=(st+sw)*np.minimum(1,u*5)*np.clip((2.6-u)/1.0,0,1)
pop=np.zeros(total,np.float32); q=r.integers(0,total,int(total/SR*7)); pop[q]=r.standard_normal(len(q))*.05
mix+=np.convolve(pop,np.exp(-np.arange(40)/8),'same')[:total]+r.standard_normal(total).astype(np.float32)*.0011
sf.write('tmp/mix.wav',mix/max(1,np.abs(mix).max()),SR)
subprocess.run('ffmpeg -y -loglevel error -i tmp/mix.wav -af loudnorm=I=-15:TP=-1.5:LRA=11 -ar 44100 -ac 1 -b:a 80k -metadata title="Christmas Eve programme" -metadata artist="St. Nick Radio" ../programme.mp3',shell=True,check=True)
open('../programme.js','w').write('// Written by tools/mix.py\nwindow.PROGRAMME = '+json.dumps(dict(edition='2026-12-24',length=round(total/SR,1),bytes=os.path.getsize('../programme.mp3'),items=chap),indent=1,ensure_ascii=False)+';\n')
print(round(total/SR/60,1),'min',os.path.getsize('../programme.mp3')/1e6,'MB')
