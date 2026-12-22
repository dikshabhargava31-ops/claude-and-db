import {T,clamp,ss,lerp,hash,key,mat,add,ball,box,cyl,makeChar,canvasTex} from './rig.js';
const W=1080,HH=1920,cv=document.getElementById('gl');
const R=new T.WebGLRenderer({canvas:cv,antialias:true,preserveDrawingBuffer:true});R.setPixelRatio(1);R.setSize(W,HH,false);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.15;R.autoClear=false;
const wood=canvasTex(1024,512,(c,w,h)=>{c.fillStyle='#8a5530';c.fillRect(0,0,w,h);for(let i=0;i<260;i++){c.fillStyle=`rgba(${hash(i)>.5?'50,25,10':'190,130,80'},${.05+hash(i+5)*.1})`;c.fillRect(0,hash(i+2)*h,w,1+hash(i+7)*5)}});
const paper=(ink,seed=0)=>canvasTex(512,680,(c,w,h)=>{c.fillStyle='#fdfcf6';c.fillRect(0,0,w,h);c.strokeStyle='#e58b8b';c.lineWidth=3;c.beginPath();c.moveTo(70,0);c.lineTo(70,h);c.stroke();for(let y=70;y<h-20;y+=34){c.strokeStyle='#c9d8ea';c.lineWidth=1.5;c.beginPath();c.moveTo(0,y);c.lineTo(w,y);c.stroke();c.strokeStyle=ink;c.lineWidth=4;c.beginPath();let x=88;const e=w-40-hash(y+seed)*170;c.moveTo(x,y-6);while(x<e){x+=7;c.lineTo(x,y-6-hash(x*y+seed)*13)}c.stroke()}});
const shadow=(l,r)=>{l.castShadow=true;l.shadow.mapSize.set(1024,1024);l.shadow.bias=-.0012;l.shadow.normalBias=.03;l.shadow.radius=6;Object.assign(l.shadow.camera,r);return l};
function room(kind){
 const te=kind==='teacher',s=new T.Scene(),n=new T.Group(),nightG=new T.Group();s.add(n,nightG);
 const wall=mat(te?'#8d7566':'#6d7d92',.95).clone();add(s,new T.PlaneGeometry(20,12),wall,[0,2,-3]).castShadow=false;
 const desk=add(s,new T.BoxGeometry(9,.22,3.1),new T.MeshStandardMaterial({map:wood,roughness:.55}),[0,-.11,.95]);box(s,mat('#4b2b18',.7),[0,-1.6,2.2],[9,2.8,.1]);
 // window
 const win=canvasTex(256,320,(c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,'#0a1433');g.addColorStop(1,'#23386f');c.fillStyle=g;c.fillRect(0,0,w,h);for(let i=0;i<40;i++){c.fillStyle='rgba(255,255,255,.8)';c.fillRect(hash(i)*w,hash(i+50)*h*.8,2,2)}c.fillStyle='#f5efcf';c.beginPath();c.arc(185,80,26,0,7);c.fill()});
 const day=canvasTex(256,320,(c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,'#79c4ff');g.addColorStop(1,'#fff3cf');c.fillStyle=g;c.fillRect(0,0,w,h)});
 const wm=new T.MeshBasicMaterial({map:win});const wx=te?-1.75:1.75;const pane=add(s,new T.PlaneGeometry(1.35,1.6),wm,[wx,te?1.1:2.05,-2.95]);pane.castShadow=false;
 for(const[a,b,c,d]of[[0,.84,1.55,.12],[0,-.84,1.55,.12],[-.72,0,.12,1.7],[.72,0,.12,1.7],[0,0,.06,1.6]])box(s,mat('#e8dcc8',.7),[wx+a,(te?1.1:2.05)+b,-2.9],[c,d,.12]);
 // clock
 const ck=new T.Group();ck.position.set(te?1.75:-1.75,2.35,-2.85);if(!te)ck.position.set(-1.8,1.0,-2.85);s.add(ck);cyl(ck,mat('#2b2b30',.4),[0,0,0],.5,.5,.12,[1.57,0,0]);cyl(ck,mat('#fffdf5',.6),[0,0,.03],.43,.43,.12,[1.57,0,0]);for(let i=0;i<12;i++)box(ck,mat('#2b2b30'),[Math.sin(i*Math.PI/6)*.36,Math.cos(i*Math.PI/6)*.36,.1],[.03,.07,.01],[0,0,-i*Math.PI/6]);
 const hh=new T.Group(),mh=new T.Group();ck.add(hh,mh);box(hh,mat('#111'),[0,.1,.11],[.045,.24,.012]);box(mh,mat('#c8202b'),[0,.15,.125],[.028,.34,.012]);
 // lamp
 cyl(nightG,mat('#1f3a4a',.35),[-2.05,.05,-.1],.3,.33,.09);cyl(nightG,mat('#1f3a4a',.35),[-2.05,.75,-.1],.04,.04,1.4);const shade=add(nightG,new T.CylinderGeometry(.17,.42,.45,32,1,true),new T.MeshStandardMaterial({color:'#2a5a70',emissive:'#ffb055',emissiveIntensity:.35,roughness:.4,side:T.DoubleSide}),[-1.95,1.5,-.05],1,[0,0,.25]);ball(nightG,new T.MeshBasicMaterial({color:'#fff0c8'}),[-1.92,1.36,-.05],.12);
 // stack
 const st=new T.Group();s.add(st);const cols=['#c8323c','#2f6fc4','#e3a11c','#3a8f5c','#7a4cb0','#d96a2b','#2a9d9d'];
 let y=0;for(let i=0;i<(te?34:9);i++){const h=te?.068:.2+hash(i)*.09,j=(hash(i+3)-.5);if(te)box(st,mat(i%5==2?'#e9e2c9':'#f7f4ea',.9),[1.72+j*.07,y+h/2,.1+j*.05],[1.0,h*.82,1.25],[0,j*.12,0]);else{box(st,mat(cols[i%7],.6),[1.72+j*.13,y+h/2,.1],[1.08,h,1.2],[0,j*.22,0]);box(st,mat('#f4efdf',.9),[1.72+j*.13,y+h/2,.13],[1.0,h*.72,1.2],[0,j*.22,0])}y+=h}
 // desk book/copy
 const pg=new T.Group();s.add(pg);for(const q of[-1,1])add(pg,new T.BoxGeometry(.78,.05,1.05),[mat('#eee9da'),mat('#eee9da'),new T.MeshStandardMaterial({map:paper(te?'#2a3f8f':'#444',q),roughness:.9}),mat('#eee'),mat('#eee'),mat('#eee')],[q*.4-.05,.03,1.05],1,[0,0,q*.02]);
 // cup
 const cup=new T.Group();s.add(cup);const cm=new T.MeshStandardMaterial({color:te?'#f2f2ee':'#d8483c',roughness:.35,side:T.DoubleSide});add(cup,new T.CylinderGeometry(.19,.14,.34,32,1,true),cm,[0,.17,0]);cyl(cup,cm,[0,.02,0],.14,.14,.03);cyl(cup,mat('#6b3a1c',.5),[0,.07,0],.15,.15,.01);add(cup,new T.TorusGeometry(.1,.027,10,24),cm,[.2,.18,0]);
 const drop=ball(s,mat('#7a4320',.2),[0,0,0],.045),splat=cyl(s,mat('#7a4320',.2),[0,0,0],.1,.1,.008);
 // phone
 const ph=new T.Group();s.add(ph);box(ph,mat('#15161b',.3),[0,0,0],[.44,.05,.84]);const scr=new T.MeshBasicMaterial({color:'#0a0c12'});const sp=add(ph,new T.PlaneGeometry(.39,.78),scr,[0,.027,0],1,[-1.57,0,0]);sp.castShadow=false;ball(ph,mat('#444a58',.2),[-.12,-.026,-.3],[.05,.015,.05]);
 // foot gag
 let foot=null;if(!te){foot=new T.Group();s.add(foot);const sk=mat('#c28050',.55);ball(foot,sk,[0,.25,0],[.2,.42,.13]);for(let i=0;i<5;i++)ball(foot,sk,[-.16+i*.082,.66-i*i*.012,.02],[i?.045:.065,i?.07:.09,.05]);cyl(foot,mat('#8b8f98',.9),[0,-.35,0],.17,.2,.7)}
 // timetable on student's wall
 if(!te){const tt=canvasTex(300,220,(c,w,h)=>{c.fillStyle='#fff';c.fillRect(0,0,w,h);for(let i=0;i<5;i++)for(let k=0;k<4;k++){c.fillStyle=['#ffb3b3','#b3e0ff','#ffe59a','#c6f0c2','#e0c8ff'][(i*3+k*2)%5];c.fillRect(8+i*58,8+k*52,52,46)}});add(s,new T.PlaneGeometry(1.15,.85),new T.MeshStandardMaterial({map:tt}),[-1.75,2.45,-2.96],1,[0,0,.04]).castShadow=false}
 const ch=makeChar(kind);ch.position.set(0,0,-.75);s.add(ch);
 const hemi=new T.HemisphereLight('#9db4ff','#5a3018',.55),keyL=shadow(new T.SpotLight('#ffb469',95,0,.95,.8,1.8),{near:1,far:14}),fill=new T.DirectionalLight('#ffd9b0',.75),rim=new T.DirectionalLight('#5a86ff',1.5);keyL.position.set(-2.9,4.1,3.2);keyL.target.position.set(.2,.9,-.5);fill.position.set(2,2,6);rim.position.set(3,4,-2.5);s.add(hemi,keyL,keyL.target,fill,rim);
 const cam=new T.PerspectiveCamera(34.7,1,.1,60);cam.position.set(0,2.35,7.2);cam.lookAt(0,1.0,-.75);
 return{s,cam,ch,te,cup,drop,splat,ph,scr,sp,st,pg,foot,nightG,wall,wm,win,day,hh,mh,hemi,keyL,fill,rim}}
const rooms=[room('teacher'),room('student')];
const FL=1.5708,rest=s=>({p:[s*.62,.13,1.28],r:[FL,0,s*.25],curl:.12}),cheek=s=>({p:[s*.74,1.43,.42],r:[-.15,s*-1.25,s*-.12],curl:.1,pole:[s*.7,-1,.7]});
const mix=(a,b,k)=>({p:a.p.map((v,i)=>lerp(v,b.p[i],k)),r:a.r.map((v,i)=>lerp(v,b.r[i],k)),curl:[0,1,2,3,4].map(i=>lerp(Array.isArray(a.curl)?a.curl[i]:a.curl||0,Array.isArray(b.curl)?b.curl[i]:b.curl||0,k)),pole:(a.pole||[Math.sign(a.p[0])*.8,-1,.2]).map((v,i)=>lerp(v,(b.pole||[Math.sign(b.p[0])*.8,-1,.2])[i],k))});
const seqHand=(ks,t)=>{let i=0;while(i<ks.length-1&&t>=ks[i+1][0])i++;if(i===0)return ks[0][2];const[a,b,p]=ks[i];return mix(ks[i-1][2],p,ss(t,a,b))}; // [start,end,pose]
const blink=(t,o)=>{let v=0;for(const b of[1.9,5.0,7.55,9.9,11.6,13.6,15.4,20.6,22.1,24.0])v=Math.max(v,1-clamp(Math.abs(t-b-o)/.09));return v};
function drawRoom(r,T0){
 const o=r.te?0:.07,t=T0-o,te=r.te,day=T0>=19;
 r.nightG.visible=!day;r.st.visible=!day;r.pg.visible=!day;r.wm.map=day?r.day:r.win;
 r.wall.color.set(day?(te?'#f3e3c8':'#dcebfa'):(te?'#8d7566':'#6d7d92'));r.hemi.intensity=day?1.6:.55;r.hemi.color.set(day?'#ffffff':'#9db4ff');r.hemi.groundColor.set(day?'#d8b48c':'#5a3018');r.keyL.color.set(day?'#fff1d6':'#ffb469');r.keyL.intensity=day?70:95;r.rim.intensity=day?.7:1.5;r.fill.intensity=day?.9:.75;
 const hr=day?9:T0<4?23:T0<8?0:T0<12?1:T0<16?2:3;const hv=hr+(T0%4)*.02;r.hh.rotation.z=-hv*Math.PI/6;r.mh.rotation.z=-(T0%4)*.12;
 const br=Math.sin(t*2.1+(te?0:.9)),P={br,tired:!day};
 // cup path
 const cr=[-.98,0,1.35],cp=key([[4.35,cr],[5.0,[-.12,te?1.42:1.36,1.0]],[6.0,[-.12,te?1.47:1.41,1.0]],[6.45,[-.5,1.15,1.35]],[7.6,[-.5,1.12,1.35]],[8.05,cr]],t),ct=key([[4.6,0],[5.05,-.6],[5.7,-1.35],[6.0,-1.2],[6.4,0],[6.62,0],[6.9,2.85],[7.55,2.85],[8.0,0]],t);
 r.cup.position.set(...cp);r.cup.rotation.x=ct+(t>6.95&&t<7.5?Math.sin(t*34)*.06:0);r.cup.position.z-=.75*0;
 const cw=[cp[0]-.21,cp[1]+.02,cp[2]+.75-.0];const grip={p:[cp[0]-.22,cp[1]+.17*Math.cos(ct)-.17,cp[2]+.17*Math.sin(ct)+.75],r:[0,1.45,-.15],curl:[.45,.45,.45,.45,.2],pole:[-.8,-1,.1]};
 const dt=t-7.05;r.drop.visible=dt>0&&dt<.42;r.drop.position.set(-.5,1.1-6.2*dt*dt,1.45);r.splat.visible=t>7.46&&t<16.2&&dt>0;r.splat.position.set(-.5,.062,1.45);
 // counting
 const n=t<8.7?0:Math.min(10,Math.pow((t-8.7)/1.75,1.35)*10),cur=h=>[0,1,2,3,4].map(i=>{const k=h*5+[1,2,3,4,0][[0,1,2,3,4].indexOf(i)]*1;const ord=h*5+(i===4?0:i+1);return 1-clamp((n-ord)*1.6)});
 const cnt=s=>({p:[s*.6,.98+(t>10.5?.07*Math.sin(t*22)*(1-ss(t,10.5,11.3)):0),1.05],r:[-.12,0,s*-.1],curl:cur(s<0?0:1),pole:[s*1,-1,-.2]});
 // phone
 const flip=ss(t,14.25,14.6),push=ss(t,14.95,15.4),buzz=(t>12.4&&t<12.85)||(t>13.0&&t<13.4);
 const px=.62+push*.35+(buzz?Math.sin(t*150)*.012:0),pz=1.42-push*.1;
 r.ph.position.set(px,.09+Math.sin(flip*Math.PI)*.42,pz);r.ph.rotation.set(0,-.12+(buzz?Math.sin(t*130)*.03:0),flip*Math.PI);r.scr.color.set(t>12.4&&t<14.4?'#9fd0ff':'#0a0c12');r.ph.visible=true;
 const tap={p:[.66,.32,2.02],r:[FL,0,.1],curl:.25},lift={p:[.62,.62,1.95],r:[FL*1.1,0,.6],curl:.45},shove={p:[.62,.2,2.05],r:[FL,0,-.35],curl:[0,1,1,1,.8]},shove2={...shove,p:[.95,.2,1.95]};
 const sl=s=>({p:[s*.78,.13,1.5],r:[FL,0,s*-.55],curl:.3,pole:[s*1,.1,.2]});
 let hL,hR; // hR index0 is screen-left
 hR=seqHand([[0,0,cheek(-1)],[3.75,4.3,{...grip}],[8.05,8.5,cnt(-1)],[11.75,12.2,rest(-1)],[16.7,17.5,sl(-1)]],t);
 hL=seqHand([[0,0,cheek(1)],[3.75,4.3,rest(1)],[8.05,8.5,cnt(1)],[11.75,12.2,rest(1)],[13.75,14.2,tap],[14.25,14.45,lift],[14.5,14.8,shove],[14.95,15.4,shove2],[15.6,16.1,rest(1)],[16.7,17.5,sl(1)]],t);
 if(t>4.3&&t<8.05)hR=grip;
 const sig=ss(t,.7,1.3)-ss(t,1.35,2.1);
 const slp=ss(t,17.0,17.45),nod=(ss(t,16.0,16.45)-ss(t,16.5,16.62))*1,z=t>17.5?Math.sin((t-17.5)*3.9):0;
 const ny=te?1.08:1.12;
 P.lean=key([[0,.12],[4,.05],[8,0],[12,.02],[13.6,.1],[16,.06],[17,.15],[17.45,.75]],t)-sig*.05;P.by=sig*.05;
 P.neck=[0,ny,0].map((v,i)=>lerp(v+[0,sig*.07-nod*.1,.1+nod*.1][i],[.42,te?.66:.6,1.32][i],slp));P.neck[1]+=slp*z*.02;
 P.head=key([[0,[.05,0,0]],[2.1,[.05,0,0]],[2.45,[.05,.55,0]],[3.0,[.05,.55,0]],[3.4,[.03,0,te?.03:-.03]],[4.3,[.12,-.3,0]],[5.0,[-.05,0,0]],[5.7,[-.42,0,0]],[6.0,[-.4,0,0]],[6.45,[.22,-.3,0]],[7.35,[.3,-.3,.05]],[7.7,[.0,0,.08]],[8.2,[.1,0,0]],[8.6,[.22,-.28,0]],[9.7,[.22,.3,0]],[10.5,[.2,0,0]],[10.9,[-.03,0,0]],[11.8,[0,0,0]],[12.45,[0,0,0]],[12.75,[.28,.3,0]],[14.0,[.28,.3,0]],[14.6,[.1,.1,0]],[15.0,[.08,.25,0]],[15.5,[0,0,.04]],[16.4,[.1,0,0]]],t);
 P.head[0]+=nod*.45;P.head=P.head.map((v,i)=>lerp(v,[.12,te?.1:.1,1.3][i],slp));
 P.gaze=key([[0,[0,0]],[2.1,[0,0]],[2.3,[.5,.05]],[3.0,[.5,.05]],[3.2,[0,0]],[4.1,[-.35,-.45]],[4.9,[0,-.3]],[6.3,[-.3,-.2]],[7.4,[-.25,-.35]],[7.65,[0,0]],[8.4,[-.4,-.25]],[9.6,[.4,-.25]],[10.5,[0,-.35]],[10.8,te?[0,0]:[.45,-.3]],[11.5,[0,0]],[12.5,[.35,-.5]],[14.4,[.35,-.5]],[15.4,[0,0]]],t);
 P.lid=Math.max(blink(t,te?0:.11),key([[0,.22],[4,.25],[7.6,.42],[8.2,.2],[10.6,.05],[11.6,.15],[13,.25],[15.4,.45],[16,.6],[16.45,1],[16.6,.3],[17,1]],t));
 P.brow=key([[0,.3],[3.3,.3],[5,.6],[6.5,.2],[7,.9],[7.7,-.1],[9,.2],[10.7,1.3],[11.7,.8],[12.6,.9],[14,.1],[15.5,-.1],[17,.2]],t);P.worry=key([[0,1],[7,.9],[7.7,.35],[10,.7],[12,1],[14.6,.2],[16,.3]],t);
 P.open=key([[0,0],[.7,0],[1.3,.45],[2.1,.0],[4.7,0],[5.0,.3],[5.9,.3],[6.1,0],[10.5,0],[10.75,.6],[11.6,.25],[11.9,0],[12.6,.3],[13.4,0],[17.3,0],[17.7,.35]],t)+(t>17.7?z*.12:0);P.smile=key([[0,-.8],[4.5,.1],[6,-.2],[7.6,-1],[10,-.4],[14.6,-.8],[17.4,0]],t);
 P.hands=[hR,hL];
 if(r.foot){const f=ss(t,10.6,10.85)-ss(t,11.7,11.95);r.foot.visible=f>.01;r.foot.position.set(1.15,-1.15+f*1.5,1.25);r.foot.rotation.set(-.15,-.2,Math.sin(t*9)*.08*f-.1)}
 r.ch.position.x=0;
 if(day){const u=T0-19,k=ss(u,.0,.45);P.lean=0;P.tired=false;P.neck=[0,ny+Math.sin(clamp(u/.6)*Math.PI)*.1,.05];const nd=[3.3,3.65].reduce((a,b)=>a+(u>b&&u<b+.32?Math.sin((u-b)/.32*Math.PI):0),0),look=ss(u,.55,.95);
  P.head=[.05+look*.1+nd*.16,look*.42,-.04];P.gaze=[look*.32,-look*.3];P.lid=blink(T0,te?0:.13);P.brow=key([[0,1.2],[.6,1],[1.2,.5],[3,.9],[4,.5]],u);P.worry=lerp(.5,0,k);P.smile=key([[0,.1],[.9,.8],[3,1]],u);P.open=key([[0,.4],[.5,.2],[.9,0],[3.0,0],[3.35,.5],[5,.45]],u);
  r.ch.position.x=lerp(0,te?-1.28:-1.12,ss(u,.6,1.1));const cy=key([[0,0],[4.2,0],[4.7,.95],[6,.95]],u);const cx=r.ch.position.x;
  r.cup.position.set(cx-.5,cy*1.0+.0,1.05);r.cup.rotation.x=0;const g2={p:[-.5-.22,cy+.0,1.8],r:[0,1.45,-.15],curl:[.45,.45,.45,.45,.2]};
  const pu=ss(u,.15,.6),pp=[.62,lerp(.1,.42,pu),1.8];r.ph.position.set(cx+pp[0],pp[1]+.16,pp[2]-.75-.05);r.ph.rotation.set(-1.15*pu,0,0);r.ph.rotation.set(lerp(0,-1.95,pu),lerp(0,0,pu),0);r.scr.color.set('#cfe4ff');
  P.hands=[g2,{p:[pp[0]+.03,pp[1]-.12,pp[2]-.02],r:[-.1,2.9,.05],curl:[.35,.35,.35,.35,.4],pole:[.9,-1,.1]}];r.drop.visible=r.splat.visible=false;if(r.foot)r.foot.visible=false}
 r.ch.update(P)}
// ---- tea stall
const st=(()=>{const s=new T.Scene();s.background=new T.Color('#bfe3ff');
 const sky=canvasTex(8,512,(c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,'#6fbdf5');g.addColorStop(.6,'#ffe2b0');g.addColorStop(1,'#ffc98a');c.fillStyle=g;c.fillRect(0,0,w,h)});const sk=add(s,new T.PlaneGeometry(40,26),new T.MeshBasicMaterial({map:sky}),[0,4,-14]);sk.castShadow=sk.receiveShadow=false;
 for(let i=0;i<9;i++)box(s,mat(['#e9b98d','#d99a78','#f0cfa0','#c98f7c'][i%4],.95),[-8+i*2,1+hash(i)*1.6,-9],[1.9,5+hash(i+4)*3,1]);
 box(s,mat('#7a4a2a',.8),[0,-.15,1.0],[8,.3,1.7]);const front=canvasTex(1024,512,(c,w,h)=>{c.fillStyle='#1f7a6b';c.fillRect(0,0,w,h);c.fillStyle='#ffd23f';c.fillRect(0,20,w,14);c.fillRect(0,h-90,w,14);c.font='800 150px Poppins, sans-serif';c.textAlign='center';c.fillText('CHAI',w/2,225)});add(s,new T.PlaneGeometry(8,3.2),new T.MeshStandardMaterial({map:front,roughness:.8}),[0,-1.9,1.86]);
 for(let i=0;i<15;i++){const m=mat(i%2?'#fff6ea':'#e2483d',.85),x=-3.5+i*.5;box(s,m,[x,6.1,1.85],[.5,3.6,.06]).castShadow=false;const c=add(s,new T.CylinderGeometry(.25,.25,.06,32),m,[x,4.3,1.85],1,[1.5708,0,0]);c.castShadow=false}
 for(const x of[-3.0,3.0])cyl(s,mat('#5d3920',.8),[x,1.8,.9],.09,.09,4.6);
 const ket=new T.Group();ket.position.set(-1.95,0,1.05);s.add(ket);ball(ket,mat('#b9c0c8',.28,{metalness:.75}),[0,.36,0],[.42,.36,.42]);cyl(ket,mat('#8d949c',.3,{metalness:.7}),[0,.73,0],.17,.24,.08);ball(ket,mat('#222'),[0,.82,0],.06);cyl(ket,mat('#b9c0c8',.28,{metalness:.75}),[.46,.5,0],.05,.09,.42,[0,0,-.8]);add(ket,new T.TorusGeometry(.34,.03,8,24,Math.PI),mat('#222'),[0,.68,0]);
 for(let i=0;i<3;i++){cyl(s,mat('#c98a5a',.4),[1.65+i*.38,.17,1.15+i%2*.2],.15,.11,.34)}
 const stm=[...Array(6)].map(()=>{const m=ball(s,new T.MeshBasicMaterial({color:'#fff',transparent:true,opacity:.3,depthWrite:false}),[0,0,0],.1);m.castShadow=m.receiveShadow=false;return m});
 const a=makeChar('teacher'),b=makeChar('student');a.position.set(-.98,.12,-.55);b.position.set(.95,.42,-.6);s.add(a,b);
 const cups=[0,1].map(()=>{const g=new T.Group();s.add(g);cyl(g,mat('#e9c9a0',.15,{transparent:true,opacity:.55}),[0,.17,0],.15,.12,.36);cyl(g,mat('#b8743c',.35),[0,.14,0],.135,.115,.27);return g});
 const h=new T.HemisphereLight('#fff','#c99a6a',1.7),k=shadow(new T.DirectionalLight('#ffdfae',2.6),{left:-4,right:4,top:5,bottom:-3,near:.5,far:20});k.position.set(-3.5,4,7);const rm=new T.DirectionalLight('#ffd08a',1.2);rm.position.set(4,4,-4);s.add(h,k,rm);
 const cam=new T.PerspectiveCamera(46,W/HH,.1,80);cam.position.set(0,2.6,9.4);cam.lookAt(0,2.6,0);
 return{s,cam,a,b,cups,stm}})();
function drawStall(t){const u=t-25,ck=[[0,0],[.75,0],[1.25,1],[1.42,.9],[1.75,.9],[2.2,0]],c=key(ck,u),sip=ss(u,2.2,2.5)-ss(u,2.95,3.2),ch3=ss(u,3.3,3.6),lau=Math.max(0,Math.sin(u*13))*(ss(u,1.3,1.5)-ss(u,1.9,2.1));
 const ca=[lerp(-.42,-.15,c),lerp(1.0,1.3,c),1.35],cb=[lerp(.45,.17,c),lerp(1.0,1.3,c),1.35];
 ca[0]=lerp(ca[0],-.92,sip);ca[1]=lerp(ca[1],1.24,sip)+ch3*.18;cb[0]=lerp(cb[0],.92,sip);cb[1]=lerp(cb[1],1.7,sip)+ch3*.18;ca[2]=lerp(ca[2],.42,sip);cb[2]=lerp(cb[2],.3,sip);
 const bk=(o)=>[1.1,3.3,4.6].reduce((v,b)=>Math.max(v,1-clamp(Math.abs(u-b-o)/.09)),0);
 [[st.a,ca,1],[st.b,cb,-1]].forEach(([ch,q,s],i)=>{const o=st.cups[i];o.position.set(q[0],q[1],q[2]);o.rotation.set(-sip*.8,0,-s*c*.22);
  const hl=[q[0]-ch.position.x+s*-.2,q[1]-ch.position.y+.06,q[2]-ch.position.z],hold={p:hl,r:[0,s*1.4,s*-.12],curl:[.45,.45,.45,.45,.2],pole:[s*.6,-1,.1]},other={p:[-s*.85,.12,1.35],r:[FL,0,-s*.3],curl:.2};
  const turn=ss(u,.35,.75)*(1-ss(u,2.95,3.25)*.8);
  ch.update({br:Math.sin(u*2.2+i),neck:[0,(i?1.12:1.08)+lau*.05,.02],head:[-lau*.12-sip*.12+(1-turn)*.05,s*turn*.55,s*-.05],gaze:[s*turn*.35,i?-turn*.2:turn*.2],lid:Math.max(bk(i*.13),lau*.7,sip*.8),brow:.5+c*.4,worry:0,smile:1,open:clamp((ss(u,.7,1.1)-ss(u,2.0,2.2))*.55+lau*.2+ss(u,3.2,3.45)*.5,0,1),hands:s>0?[other,hold]:[hold,other]})});
 st.stm.forEach((m,i)=>{const p=((u*.45+i/6)%1+1)%1;m.position.set(-1.62+Math.sin(p*5+i)*.08+p*.12,.75+p*1.1,1.05);m.scale.setScalar(.05+p*.16);m.material.opacity=.32*Math.sin(p*Math.PI)});
 st.cam.position.z=9.4-ss(u,0,5.5)*.35}
// ---- overlay
const $=id=>document.getElementById(id),show=(e,o)=>{e.style.opacity=o;e.style.visibility=o>.002?'visible':'hidden'},pop=(u)=>{u=clamp(u/.28);return u<=0?0:1+2.7*Math.pow(u-1,3)+1.7*Math.pow(u-1,2)};
const labs=[[0,'11 PM'],[4,'12 AM'],[8,'1 AM'],[12,'2 AM'],[16,'3 AM']];
const TOP=850,BOT=1040;
function overlay(t,off){
 const L=[...labs].reverse().find(l=>t>=l[0])||labs[0];$('time').textContent=L[1];const lp=L[0]===0?1:pop(t-L[0]);$('time').style.transform=`scale(${lp})`;show($('time'),t<19?1:0);
 $('band').style.background=t<19?'#14151A':'#1f6bff';show($('hook'),t<19?1:0);show($('with'),t>=19?1:0);$('with').style.transform=`scale(${lerp(.7,1,pop(t-19))})`;show($('band'),t<25.02?1:0);$('band').style.transform=`scaleX(${1-ss(t,24.8,25.02)})`;
 [['m1',0],['m2',.07]].forEach(([i,o])=>{const u=t-12.5-o;show($(i),u>0&&t<14.55+o?1:0);$(i).style.transform=`scale(${pop(u)*(1-ss(t,14.35+o,14.55+o))})`});
 document.querySelectorAll('.z').forEach((z,i)=>{const k=i%3,u=((t-17.6-k*.45)%1.35)/1.35;const on=t>17.6+k*.45&&t<19;show(z,on?Math.sin(clamp(u)*Math.PI):0);z.style.transform=`translate(${u*70+k*8}px,${-u*150}px) scale(${.6+u*.7})`});
 [['u1',0],['u2',.12]].forEach(([i,o])=>{const u=t-19.95-o,e=1-Math.pow(1-clamp(u/.5),3);show($(i),u>0&&t<25.6?1:0);$(i).style.transform=`translate(${(1-e)*640}px,${i==='u1'?-off:off}px)`});
 const v=ss(t,22.15,22.35);show($('ver'),v);$('ver').style.transform=`scale(${pop(t-22.15)})`;show($('pend'),1-v);
 const sc=ss(t,20.5,21.4);$('ring1').style.background=`conic-gradient(#2F7CF6 0 ${sc*75}%,#E7ECF5 ${sc*75}% 100%)`;$('num1').textContent=(Math.round(sc*15)/2).toString();
 $('why').style.background=t>21.6?`rgba(255,210,63,${.55*ss(t,21.6,22)})`:'transparent';$('bar').style.width=sc*60+'%';$('bar0').style.width=sc*90+'%';
 show($('flash'),Math.max(0,1-Math.abs(t-19.02)/.22));
 const e=1-Math.pow(1-clamp((t-28.05)/.45),3);show($('end'),t>28.05?1:0);$('end').style.transform=`translateY(${(e-1)*900}px)`;[['e1',28.35],['e2',28.6],['e3',28.95],['e4',29.25]].forEach(([i,b])=>{show($(i),t>b?1:0);$(i).style.transform=`scale(${lerp(.75,1,pop(t-b))})`});
 $('line').style.opacity=0}
function renderAt(t){
 t=clamp(t,0,31);const off=t>24.95?Math.pow(ss(t,24.98,25.55),1.2)*1000:0;
 R.setScissorTest(true);R.setScissor(0,0,W,HH);R.setViewport(0,0,W,HH);R.clear();
 if(t>24.95){drawStall(t);R.render(st.s,st.cam)}
 if(t<25.55){rooms.forEach((r,i)=>{drawRoom(r,t);const h=i?HH-BOT+(t>24.8?ss(t,24.8,25.02)*95:0):TOP+(t>24.8?ss(t,24.8,25.02)*95:0),y=i?HH-h+off:-off;/* top y in css px */
   i?r.cam.setViewOffset(W,W,0,HH-BOT+45-h,W,h):r.cam.setViewOffset(920,920,-80,-55,W,h);const zt=1+.05*ss(t%4<0?0:(t<16?(t%4):(t-16)),0,4)*(t<19?1:0);r.cam.zoom=zt;r.cam.updateProjectionMatrix();
   R.setViewport(0,HH-y-h,W,h);R.setScissor(0,Math.max(0,HH-y-h),W,h);R.clearDepth();R.render(r.s,r.cam)})}
 overlay(t,off)}
window.renderAt=renderAt;window.addEventListener('hf-seek',e=>renderAt(e.detail.time));renderAt(0);window.__ready=true;
