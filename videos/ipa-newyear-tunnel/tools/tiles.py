import json,os,sys
from PIL import Image,ImageStat
from concurrent.futures import ProcessPoolExecutor as X
OUT=sys.argv[1];J=json.load(open('work/jobs.json'))
bad='8453 8454 8455 8495 8496 8502 9660 9665 9659 8324 8307 8317 8331 8335 8313 8315 9250 9539 9786 9826 9664 8499 8500 9260 9408 9516 9507 8403 8404 8405 9284 9145'.split()
seen=set();L=[];cnt={}
for p,i,n in J:
    if n in seen or any(b in n for b in bad) or not os.path.exists(f'frames2/{i}/08.jpg'): continue
    cap=2 if any(q in p for q in ('Currency','Nagaur','Volcano','video activity','Mahendra','Portal')) else 6 if 'Empty' in p else 4 if 'PTM' in p or 'Portal' in p else 99
    cnt[p]=cnt.get(p,0)+1
    if cnt[p]>cap: continue
    seen.add(n);L.append((p,i,n))
# interleave folders so neighbours differ, cap at 250 (2048 texture layers / 8)
by={}
for x in L: by.setdefault(x[0],[]).append(x)
R=[]
while any(by.values()):
    for k in by:
        if by[k]: R.append(by[k].pop(0))
def mk(a):
    k,(p,i,n)=a;S=Image.new('RGB',(2560,320))
    for f in range(8):
        im=Image.open(f'frames2/{i}/{f+1:02d}.jpg').convert('RGB');w,h=im.size;s=min(w,h)
        y=int((h-s)*.36);x=(w-s)//2
        S.paste(im.crop((x,y,x+s,y+s)).resize((320,320),Image.LANCZOS),(f*320,0))
    m=ImageStat.Stat(S.convert('L')).mean[0]
    if m<45: return None
    return k,S,n,p
if __name__=='__main__':
    for f in os.listdir(OUT): os.remove(OUT+'/'+f)
    c=0
    with X(4) as ex:
        for r in ex.map(mk,enumerate(R)):
            if r and c<int(sys.argv[2]): r[1].save(f'{OUT}/{c:03d}.jpg',quality=88);c+=1
    open(OUT+'/clips.js','w').write(f'window.CLIPS = {c};\n');print(len(R),c)
