"""Builds the film. `python3 build.py long .` writes index.html and assets/film.js here;
`python3 build.py short <dir>` writes the WhatsApp cut to <dir>. Timing follows the voice files."""
import json,os,shutil,subprocess,sys
ver,out=sys.argv[1],sys.argv[2];here=os.path.dirname(os.path.abspath(__file__))
if os.path.abspath(out)!=here: shutil.copytree(here+'/assets',out+'/assets',dirs_exist_ok=True)
S=ver=='short';dur=lambda f:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
vd=lambda k:dur(f'{here}/assets/voice/{k}.mp3')
ROOM=['Fees','Enquiries and admissions','Students','Teachers','Printing','Copies and results','Your cabin']
PROB=[('How much fee is due today?','Three records. Three answers.'),('Who will call these enquiries back?','Slips get lost. So do admissions.'),('One is absent. One is failing.','You find out after the result.'),('Your teacher is busy with paperwork.','Less time left for teaching.'),('Which paper is final?','The mistake is found after printing.'),('Where did 26 marks go?','Nobody can tell the parent.'),('You hear about it last.','After the student has left.')]
FEAT={'0a':('Fee reminders go out on time.','Before the due date, on the day and after it.'),'0b':('Parents pay by UPI.','Your office confirms, and the receipt goes on WhatsApp.'),
'1a':('One WhatsApp inbox for your team.','You see who is still waiting for a reply.'),'1b':('Every enquiry gets a next call.','A name, a date and a person to call.'),'1c':('Admission in one form.','Roll number, batch and fee plan, with no typing twice.'),
'2a':('Absent? Parents know the same day.','The teacher marks it, and WhatsApp tells them.'),'2b':('Students at risk show up early.','Absence, very low marks or late fees.'),'2c':('Tests and results on the phone.','Running at IPA, our own institute. Opens to others next.'),
'3a':('The teacher’s whole day on one phone.','Classes, attendance, marks, syllabus and leave.'),'3b':('Was the chapter really finished?','Parthu asks a few students from that batch.'),'3c':('AI checks the paper your teacher made.','Any question outside the test syllabus is flagged.'),
'4a':('Check the paper before you print.','AI flags a wrong answer key. Your teacher decides.'),
'5a':('Every lost mark has a reason.','Checked on your own marking scheme. English copies for now.'),'5b':('Your teacher has the last word.','Then the copy goes home on WhatsApp.'),'5c':('Parents pick their own PTM time.','One link, and the slot is booked.'),
'6a':('One report, every night at 9 PM.','Fees, enquiries and absences on your WhatsApp.')}
if S:
  PROB[0]=('Three fee records. Three answers.','How much is due today?');PROB[1]=('The enquiry slip got lost.','So did the admission.');PROB[2]=('A student was absent.','Nobody told the family.')
  PROB[3]=('The paper went outside the syllabus.','Nobody checked it.');PROB[5]=('Marks were cut.','Nobody knows why.')
V=[0,1,2,3,5,6] if S else list(range(7))
KEYS={0:['0a'],1:['1b'],2:['2a'],3:['3c'],5:['5a'],6:['6a']} if S else {i:[k for k in FEAT if k[0]==str(i)] for i in V}
pre='s' if S else '';GAP=.35 if S else .55
T=' data-track-index="1" data-track-kind="graphics"';html=[];voice=[];sfx=[];AT=[9e3]*7;FT=[9e3]*7;NX=[9e3]*7;C=[]
def cap(i,a,b,cls,body,st=''): html.append(f'<div class="cap {cls} clip" id="{i}" data-start="{a:.2f}" data-duration="{b-a:.2f}"{T}{st}><div class="in">{body}</div></div>')
voice.append(('open',.35));t=max(5.0,.35+vd('open')+.35)
cap('cap-open',0,t-.45,'side','<div class="qq" style="font-size:104px">Your institute looks full.</div><div class="ln">Now look inside.</div>')
sfx.append((3.0,'whoosh-cinematic',.22))
for n,f in enumerate(V):
  AT[f]=t;sfx.append((t-.05,'whoosh' if n%2 else 'whoosh-short',.25));k=f'{pre}{f}p';voice.append((k,t+.45));e=t+.45+vd(k)+GAP;FT[f]=e
  cap(f'prob{f}',t+.25,e-.05,'',f'<div class="tag">{ROOM[f]}</div><div class="qq">{PROB[f][0]}</div><div class="ln"><span class="red">{PROB[f][1]}</span></div>')
  if f in(0,6): sfx+=[(t+.6+i*.45,'pop',.2) for i in range(5)]
  if f==4: sfx+=[(t+1+i*.45,'click',.35) for i in range(4)]
  if f==2: sfx.append((t+1.6,'impact-bass-1',.25))
  t=e
  for key in KEYS[f]:
    vk=pre+key;voice.append((vk,t+.3));e=t+max(.3+vd(vk)+GAP,3.0 if S else 4.4);C.append(dict(f=f,k=key,s=round(t+.1,3),e=round(e,3)));sfx.append((t+.05,'ping',.2));sfx+=[(t+.45+i*.3,'click-soft',.3) for i in range(4)]
    cap('fix'+key,t+.05,e-.03,'fx',f'<div class="tag">{ROOM[f]}, with Parthu</div><div class="qq">{FEAT[key][0]}</div><div class="ln">{FEAT[key][1]}</div>');t=e
  NX[f]=t
PULL=t;FIX=t+1.3;voice.append(('wide',t+.9));END=max(FIX+3.6,t+.9+vd('wide')+.5);sfx+=[(t-.05,'whoosh-cinematic',.22)]+[(FIX+i*.3,'click-soft',.4) for i in range(7)]
cap('cap-wide',t+1.1,END+.3,'side fx','<div class="qq" style="font-size:96px;margin:0">Parthu connects every floor to you.</div>')
L=['Fee reminders on time','Every enquiry called','Absent and weak students seen','Chapters and papers checked','Right paper printed','Marks with a reason','You see all of it'];ppm=1080/(2*50*.3153)
for i,x in enumerate(L):
  a=FIX+(6-i)*.3;html.append(f'<div class="clip" id="lab{i}" data-start="{a:.2f}" data-duration="{END+.3-a:.2f}" data-track-index="{3+i}" data-track-kind="graphics"><div class="lb" style="top:{540-((i*3.6+1.7)-13.1)*ppm-31:.0f}px">{x}</div></div>')
voice.append(('end',END+.6));TOT=round(END+(4.2 if S else 5.2),2);sfx.append((END-.05,'whoosh',.25))
html.append(f'''<div id="endc" class="clip" data-start="{END:.2f}" data-duration="{TOT-END:.2f}" data-track-index="2" data-track-kind="graphics" style="position:absolute;inset:0;z-index:9"><div id="end"><img src="assets/mark.png" alt="" style="left:140px;top:190px;width:130px"><div style="left:140px;width:860px;top:400px;font-size:190px;font-weight:800;line-height:.95;letter-spacing:-.02em">Start with one batch.</div><div style="left:1110px;width:700px;top:412px;font-size:46px;font-weight:600">WhatsApp</div><div style="left:1110px;width:700px;top:466px;font-size:88px;font-weight:800;white-space:nowrap">+91 92166 52471</div><div style="left:1110px;width:700px;top:584px;font-size:56px;font-weight:600">www.parthuai.com</div><div style="left:1110px;width:700px;top:682px;font-size:38px;font-weight:600;color:#c9d6fb">CRM and ERP free for 14 days.<br>2 written copies checked free, in English.</div><div style="left:1110px;width:700px;top:830px;font-size:28px;font-weight:600;color:#9fb2ea">Sample names and numbers shown.</div></div></div>''')
lib=here+'/../../.claude/skills/media-use/audio/assets/sfx/'
for n,(k,a) in enumerate(voice): html.append(f'<audio id="v{n}" src="assets/voice/{k}.mp3" data-start="{a:.2f}" data-duration="{vd(k):.2f}" data-track-index="20" data-volume="1"></audio>')
for n,(a,f,v) in enumerate(sorted(sfx)):
  shutil.copy(lib+f+'.mp3',out+'/assets/sfx/');html.append(f'<audio id="s{n}" src="assets/sfx/{f}.mp3" data-start="{a:.2f}" data-duration="{min(dur(lib+f+".mp3"),TOT-a):.2f}" data-track-index="{21+n%8}" data-volume="{v}"></audio>')
head=open(here+'/template.html').read().replace('@TOT@',f'{TOT}').replace('@SET@',f'{END+.5:.2f}').replace('@BODY@','\n'.join(html))
open(out+'/index.html','w').write(head)
r=lambda x:[round(q,3) for q in x]
open(out+'/assets/film.js','w').write('window.FILM='+json.dumps(dict(AT=r(AT),FT=r(FT),NX=r(NX),V=V,PULL=round(PULL,3),FIX=round(FIX,3),END=round(END,3),C=C))+';')
print(ver,'total',TOT,'AT',r(AT),'FT',r(FT),'PULL',round(PULL,1),'END',round(END,1))
