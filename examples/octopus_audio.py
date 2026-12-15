import numpy as np, soundfile as sf
SR=24000; DUR=25.6; n=int(SR*DUR); t=np.arange(n)/SR
OB=[0,4,10,16,24,28.7,34.0]; NB=[0,2.8,6.0,9.6,14.6,19.0,25.6]
def unwarp(ot):
    for i in range(6):
        if ot < OB[i+1] or i==5: return NB[i]+(ot-OB[i])*(NB[i+1]-NB[i])/(OB[i+1]-OB[i])
mus=np.zeros(n)
chords=[[220,277.18,329.63],[196,246.94,293.66],[174.61,220,261.63],[196,246.94,329.63]]
for i in range(int(DUR/3.2)+1):
    a=i*3.2; seg=(t>=a)&(t<a+3.8); env=np.clip((t-a)/0.9,0,1)*np.clip((a+3.8-t)/0.9,0,1)
    for f in chords[i%4]:
        for det in (0.997,1.003): mus+=seg*env*0.03*np.sin(2*np.pi*f*det*t)
# soft pluck rhythm
for k in range(int(DUR/0.4)):
    i0=int(k*0.4*SR); L=int(0.25*SR)
    if i0+L>n: break
    tt=np.arange(L)/SR; f=[440,523.25,659.25,523.25][k%4]
    mus[i0:i0+L]+=0.02*np.sin(2*np.pi*f*tt)*np.exp(-tt*14)
fx=np.zeros(n)
def thump(t0,amp):
    i0=int(t0*SR); L=int(0.18*SR)
    if i0<0 or i0+L>n: return
    tt=np.arange(L)/SR; fx[i0:i0+L]+=amp*np.sin(2*np.pi*(55+40*np.exp(-tt*30))*tt)*np.exp(-tt*22)
stop0,stop1=unwarp(19.6),unwarp(23.6)
k=0
while True:
    b=k/1.1
    if b>unwarp(28.6): break
    if b>=0.7:
        amp=0.30 if not (stop0<=b<stop1) else 0.15
        thump(b,amp); thump(b+0.2/1.1,amp*0.6)
    k+=1
seg=(t>=stop0)&(t<stop0+1.4); env=np.clip((stop0+1.4-t)/0.4,0,1)
fx+=seg*env*0.05*np.sin(2*np.pi*880*t)
vo=np.zeros(n)
for key,at in [("l1",0.3),("l2",3.0),("l3",6.2),("l4a",9.8),("l4b",11.85),("l5",14.8),("l6",19.2),("l7",23.0)]:
    a,sr=sf.read(f"vo/{key}.wav"); assert sr==SR
    i0=int(at*SR); vo[i0:i0+len(a)]+=a[:n-i0]
# duck music under voice
env=np.convolve(np.abs(vo),np.ones(int(0.3*SR))/(0.3*SR),mode='same')
duck=1-0.55*np.clip(env/0.03,0,1)
mix=vo*1.0+mus*duck*1.2+fx*0.8
mix*=np.clip((DUR-t)/0.8,0,1)
mix=mix/np.max(np.abs(mix))*0.9
sf.write("audio2.wav",mix,SR)
print("voice end", (np.nonzero(vo)[0][-1])/SR)
