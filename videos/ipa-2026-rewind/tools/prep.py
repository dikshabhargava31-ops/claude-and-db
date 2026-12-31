"""Packs the picked one-second moments for index.html.
usage: prep.py <scratch>   (cut/ = 1.2 s 1080x1920 clips, pick/ = photos, lib/ + scan/ = library)"""
import sys,os,glob,json,random,subprocess,datetime
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageOps
import pillow_heif;pillow_heif.register_heif_opener()
S=sys.argv[1];A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets');C=A+'/clips'
SHOTS='9694_0.4 8428_2 9553_28 8393_6.2 9386_3 9062_0.7 9337_0.2 9035_0.5 8421_8.8 9098_6 9546_18 9551_1.2 9656_6.6 8446_2.6 9090_2.5 9645_9.6 9538_7 9146_7 8423_4.5 9008_8.6 9485_2.4 9339_0.6 9042_1.7 9089_9.6 8391_6 9106_0.3 7525_1 7528_0.5 7521_4 7746_1.5 7717_0.8 9537_4.8 9153_3.4 8427_4.9 9104_0.3 9345_1.6 9207_3.8 9205_4.5 9338_0.6 9625_0.3 9627_0.6 9626_0.2 9714_0.1 9058_11.5'.split()
LIFT={'8189_4':'eq=gamma=1.35:contrast=1.08','9627_0.6':'eq=gamma=1.3','9626_0.2':'eq=gamma=1.35','9625_0.3':'eq=gamma=1.15','9714_0.1':'eq=gamma=1.15','DA84_0.7':'eq=saturation=0.9','9551_0.2':'eq=gamma=1.05'}
scan={r['n'][4:8]:r for r in json.load(open(S+'/work/scan.json'))}
TONE='zscale=pin=bt2020:tin=bt709:min=bt2020nc:rin=tv:p=bt709:t=bt709:m=bt709:r=tv,format=yuv420p,eq=contrast=1.12:saturation=1.05:gamma=0.95,'
IDS=json.load(open(S+'/work/ids.json')) # clip number -> file
def ff(*a): subprocess.run(['ffmpeg','-v','error','-y',*a],check=True)
enc=['-an','-r','30','-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p','-g','15','-threads','2']
def photo(k):
    im=ImageOps.exif_transpose(Image.open(f'{S}/pick/IMG_{k}.HEIC'));return im.convert('RGB'),im.getexif().get_ifd(0x8769).get(0x9003) or im.getexif().get(306)
def shot(a):
    i,k=a;o=f'{C}/{i:02d}.mp4'
    if os.path.exists(o): return # delete a clip to rebuild it
    if k[0]=='P':
        im,_=photo(k[1:]);ImageOps.fit(im,(1620,2880),centering=(.5,.75)).save(f'{S}/work/ph.jpg',quality=95)
        ff('-loop','1','-i',f'{S}/work/ph.jpg','-t','1.1','-vf',"zoompan=z='1+0.0016*on':x='iw/2-iw/zoom/2':y='ih*0.6-ih*0.6/zoom':d=40:s=1080x1920:fps=30",*enc,o)
    elif not os.path.exists(f'{S}/cut/{k}.mp4'): # classroom b-roll, straight from the library
        n,t=k.split('_');f=f'{S}/lib/{IDS[n]}.mov'
        hdr='arib' in subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=color_transfer','-of','csv=p=0',f],capture_output=True,text=True).stdout
        ff('-ss',t,'-i',f,'-t','1.1','-vf',(TONE if hdr else '')+'fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1',*enc,o)
    elif k=='9590_0.1': ff('-i',f'{S}/cut/{k}.mp4','-t','1.1','-vf','setpts=1.35*PTS,fps=30',*enc,o)
    else: ff('-i',f'{S}/cut/{k}.mp4','-t','1.1','-vf',LIFT.get(k,'null'),*enc,o)
with ThreadPoolExecutor(3) as ex: list(ex.map(shot,enumerate(SHOTS)))
# finale: the whole class holding up the books
r=scan['9107'];ff('-ss','2.65','-i',f"{S}/lib/{r['i']}.mov",'-t','2.1','-vf',(TONE if r['hdr'] else '')+'fps=30,scale=1080:1920,setsar=1',*enc,f'{C}/finale.mp4')
ff('-i',f'{C}/00.mp4','-frames:v','1','-q:v','2',A+'/first.jpg')
ff('-i',f'{C}/finale.mp4','-vf','select=eq(n\\,59)','-frames:v','1','-q:v','2',A+'/last.jpg')
# 81 tiles for the wall, newest first, each with its real shooting date
T=[];OUT='9018 9581 9585 9588 9590 9605 9575 9107 9713'.split() # left off an institute page
D=json.load(open(S+'/work/dates.json'))
for f in sorted(glob.glob(S+'/cut/*.mp4')):
    b=os.path.basename(f)[:-4];k=b.split('_')[0]
    if not '8900'<k<'9999' or k in OUT or k=='9694' or b=='9627_3.4': continue # the wall is institute footage only
    T.append((D[k],f))
extra='8971 9007 9059 9152 9526 9533 9571 9682 9700 9360 8963 8960 8365 8422 8364 8391 8428 8424 8426 8389 8415 8418 8430 9045 9044 9060 9104 9103 9095 9164 9181 9358 9387 9485 9531 9557 9572 9673 9689 9679 8446 9698'.split()
def cd(k): return subprocess.run(['ffprobe','-v','error','-show_entries','format_tags=com.apple.quicktime.creationdate','-of','csv=p=0',f"{S}/lib/{scan[k]['i']}.mov"],capture_output=True,text=True).stdout[:16]
for k in extra:
    if len(T)<80: T.append((cd(k),'S'+k))
T=sorted(T,key=lambda x:x[0],reverse=True)[:80];T0=T[-1][0];T=T+[(T0,A+'/first.jpg')]
assert len(T)==81
def tile(a):
    i,(d,f)=a
    if f[0]=='P': im=photo(f[1:])[0]
    elif f[0]=='S': im=Image.open(f"{S}/scan/{scan[f[1:]]['i']}.jpg").convert('RGB')
    elif f.endswith('.jpg'): im=Image.open(f)
    else:
        o=f'{S}/work/t{i}.jpg';ff('-ss','0.35','-i',f,'-frames:v','1','-q:v','2',o);im=Image.open(o)
    return ImageOps.fit(im,(360,640),Image.LANCZOS,centering=(.5,.6))
W=Image.new('RGB',(3240,5760))
with ThreadPoolExecutor(3) as ex:
    for i,im in enumerate(ex.map(tile,enumerate(T))): W.paste(im,(i%9*360,i//9*640))
W.save(A+'/wall.jpg',quality=90)
lab=[datetime.datetime.fromisoformat(d).strftime('%d %b').upper() for d,_ in T]
open(A+'/tiles.js','w').write('window.DATES='+json.dumps(lab)+';\n');print(len(SHOTS),lab[0],lab[-1])
