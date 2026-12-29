import sys,subprocess,numpy as np
f=sys.argv[1]
raw=subprocess.run(["ffmpeg","-v","error","-i",f,"-af","highpass=f=200,lowpass=f=3500","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
a=np.frombuffer(raw,np.int16).astype(float)
w=4000
r=[np.sqrt((a[i:i+w]**2).mean()) for i in range(0,len(a)-w,w)]
s=''.join('#' if x>650 else '.' for x in r)
print(s)
on=None
for i,c in enumerate(s+'.'):
  if c=='#' and on is None:on=i
  if c=='.' and on is not None: print(f"{on*0.25:.2f}-{i*0.25:.2f}");on=None
