import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import sys; sys.path.insert(0,'/home/claude/ep10')
F="fonts/"
GOLD=(255,196,40); NAVY=(10,22,52)
EPS=[(19,2,2.5,"THE NEW","OWNER")]
from PIL import ImageDraw as D
def logo(size):
    im=Image.open("logo.png").convert("RGBA"); n=im.width; r=int(n*.488)
    m=Image.new("L",(n*4,n*4),0); D.Draw(m).ellipse((2*n-4*r,)*2+(2*n+4*r,)*2,fill=255)
    im.putalpha(m.resize((n,n),Image.LANCZOS)); return im.resize((size,size),Image.LANCZOS)
LG=logo(190)
def fit(txt,font_path,maxw,start):
    s=start
    while True:
        f=ImageFont.truetype(font_path,s)
        if f.getlength(txt)<=maxw: return f
        s-=4
for e,p,t,l1,l2 in EPS:
    subprocess.run(["ffmpeg","-loglevel","error","-y","-ss",str(t),"-i",f"src/part{p}.mp4","-frames:v","1",
      "-vf","scale=1080:1920:flags=lanczos,unsharp=5:5:0.8","f.png"],check=True)
    im=Image.open("f.png").convert("RGB")
    im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.15)).enhance(1.08).convert("RGBA")
    g=Image.new("L",(1,1920))
    for y in range(1920): g.putpixel((0,y),int(235*max(0,(y-1050)/870)**1.1) if y>1050 else 0)
    shade=Image.new("RGBA",(1080,1920),NAVY+(0,)); shade.putalpha(g.resize((1080,1920)))
    im.alpha_composite(shade)
    im.alpha_composite(LG,(40,60))
    d=ImageDraw.Draw(im)
    fe=ImageFont.truetype(F+"Inter-ExtraBold.otf",46); te=f"EPISODE {e:03d}"; w=fe.getlength(te)
    d.rounded_rectangle((1040-w-50,100,1040,180),radius=40,fill=GOLD); d.text((1040-w-25,112),te,font=fe,fill=NAVY)
    f1=fit(l1,F+"InterDisplay-BlackItalic.otf",980,130); f2=fit(l2,F+"InterDisplay-BlackItalic.otf",980,190)
    y=1440
    for txt,f,col in ((l1,f1,(255,255,255)),(l2,f2,GOLD)):
        w=f.getlength(txt); h=f.getbbox(txt)[3]
        sh=Image.new("RGBA",(1080,1920),(0,0,0,0)); ImageDraw.Draw(sh).text(((1080-w)/2+6,y+8),txt,font=f,fill=(0,0,0,200))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
        ImageDraw.Draw(im).text(((1080-w)/2,y),txt,font=f,fill=col,stroke_width=7,stroke_fill=(0,0,0))
        y+=h+10
    fs=ImageFont.truetype(F+"Inter-SemiBold.otf",38); s="AIRPORT ADVENTURES"; ImageDraw.Draw(im).text(((1080-fs.getlength(s))/2,1830),s,font=fs,fill=(230,230,230))
    im.convert("RGB").save(f"Airport_Adventures_Ep{e:03d}_Thumbnail.jpg",quality=92)
