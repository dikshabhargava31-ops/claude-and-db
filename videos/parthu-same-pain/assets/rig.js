import * as T from './three.module.min.js';
export { T };
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const ss=(t,a,b)=>{const x=clamp((t-a)/(b-a));return x*x*(3-2*x)};
export const lerp=(a,b,k)=>a+(b-a)*k;
export const hash=i=>{const s=Math.sin(i*127.1+11.7)*43758.5453;return s-Math.floor(s)};
// keyed value: [[t,v],...] eased; v is a number or an array
export function key(k,t){if(t<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++)if(t<k[i][0]){const e=ss(t,k[i-1][0],k[i][0]),a=k[i-1][1],b=k[i][1];return Array.isArray(a)?a.map((v,j)=>lerp(v,b[j],e)):lerp(a,b,e)}return k[k.length-1][1]}
const mats={};
export const mat=(c,r=.62,o={})=>{const id=c+'|'+r+JSON.stringify(o);return mats[id]??=new T.MeshStandardMaterial({color:c,roughness:r,...o})};
const S=new T.SphereGeometry(1,40,28),CY=new T.CylinderGeometry(1,1,1,24);
export function add(p,geo,m,pos=[0,0,0],sc=1,rot=[0,0,0]){const o=new T.Mesh(geo,m);o.position.set(...pos);Array.isArray(sc)?o.scale.set(...sc):o.scale.setScalar(sc);o.rotation.set(...rot);o.castShadow=o.receiveShadow=true;p.add(o);return o}
export const ball=(p,m,pos,sc,rot)=>add(p,S,m,pos,sc,rot);
export const box=(p,m,pos,sz,rot)=>add(p,new T.BoxGeometry(...sz),m,pos,1,rot);
export const cyl=(p,m,pos,r1,r2,h,rot)=>add(p,new T.CylinderGeometry(r1,r2,h,32),m,pos,1,rot);
const UP=new T.Vector3(0,1,0);
class Bone{constructor(p,m,r1,r2){this.g=new T.Group();this.c=add(this.g,new T.CylinderGeometry(r2,r1,1,24),m);p.add(this.g);ball(this.g,m,[0,-.5,0],1);this.a=this.g.children[1];ball(this.g,m,[0,.5,0],1);this.b=this.g.children[2];this.r1=r1;this.r2=r2}
 set(a,b){const d=b.clone().sub(a),l=d.length();this.c.scale.y=l;this.a.position.y=-l/2;this.b.position.y=l/2;this.a.scale.setScalar(this.r1);this.b.scale.setScalar(this.r2);this.g.position.copy(a).addScaledVector(d,.5);this.g.quaternion.setFromUnitVectors(UP,d.normalize())}}
function hand(p,skin,side){const g=new T.Group();p.add(g);ball(g,skin,[0,.13,0],[.145,.165,.08]);const f=[];
 for(let i=0;i<5;i++){const th=i===4,pv=new T.Group();if(th){pv.position.set(-side*.12,.08,.02);pv.rotation.z=side*.95}else{pv.position.set(-side*(.1-.066*i),.25-(i===3?.03:0),0);pv.rotation.z=side*(.14-.09*i)}
  g.add(pv);const l=[.15,.17,.16,.12,.13][i],r=th?.05:.043;add(pv,new T.CapsuleGeometry(r,l,6,14),skin,[0,l/2,0]);const p2=new T.Group();p2.position.y=l;pv.add(p2);add(p2,new T.CapsuleGeometry(r*.96,l*.6,6,14),skin,[0,l*.35,0]);f.push([pv,p2,th])}
 return{g,f}}
export function makeChar(kind){
 const te=kind==='teacher',g=new T.Group(),skin=mat(te?'#c98a5e':'#c28050',.55),dark=mat('#17120f',.7),hair=mat(te?'#1d1a19':'#15110f',.75),
  cloth=mat(te?'#7fb2de':'#e3a11c',.85),cloth2=mat(te?'#98c4ea':'#c98a12',.85),white=mat('#ffffff',.25);
 const SH=te?.8:.56,SY=.95;
 // body
 const body=new T.Group();g.add(body);
 if(te){ball(body,cloth,[0,.2,0],[1.0,1.0,.78]);ball(body,cloth,[0,.78,-.02],[.86,.42,.52]);ball(body,skin,[0,1.12,0],[.27,.3,.27]);
  for(const s of[-1,1])box(body,cloth2,[s*.17,1.08,.38],[.26,.06,.2],[.7,s*.5,s*-.55]);
  for(let i=0;i<4;i++)ball(body,mat('#eef5fb',.4),[0,.86-i*.2,[.545,.68,.755,.79][i]],.027);
  box(body,cloth2,[.42,.62,.64],[.3,.3,.03],[-.32,.42,0]);cyl(body,mat('#d3202b',.35),[.47,.76,.62],.026,.026,.26,[-.25,0,0]);
 }else{ball(body,cloth,[0,.3,0],[.62,1.05,.5]);ball(body,cloth,[0,.8,0],[.62,.36,.42]);cyl(body,skin,[0,1.2,0],.15,.17,.5);
  add(body,new T.TorusGeometry(.3,.13,16,40),cloth2,[0,1.0,-.02],[1.12,1,1],[1.35,0,0]);ball(body,cloth2,[0,.93,-.36],[.42,.34,.2]);
  for(const s of[-1,1])add(body,new T.CapsuleGeometry(.018,.3,4,8),white,[s*.13,.72,.43],1,[-.12,0,s*.05]);
  box(body,cloth2,[0,.1,.47],[.66,.34,.08],[-.05,0,0])}
 // head
 const H=new T.Group();g.add(H);const hs=te?[.72,.74,.68]:[.56,.76,.6],hy=te?.7:.78;
 const face=new T.Group();face.position.y=hy;H.add(face);ball(face,skin,[0,0,0],hs);if(te)ball(face,skin,[0,-.3,.08],[.62,.42,.56]);else ball(face,skin,[0,-.42,.1],[.4,.36,.44]);
 for(const s of[-1,1]){ball(face,skin,[s*(te?.71:.6),-.02,0],te?[.12,.19,.14]:[.13,.25,.18],[0,s*-.4,0]);ball(face,mat('#a8683f',.6),[s*(te?.75:.65),-.02,.07],te?[.05,.1,.06]:[.06,.14,.07])}
 const nose=ball(face,mat(te?'#c37f55':'#ba7446',.5),[0,-.09,te?.74:.66],te?[.19,.17,.18]:[.125,.17,.17]);
 const eyes=[],ex=te?.255:.225,ez=te?.52:.44,er=te?.175:.18;
 for(const s of[-1,1]){const e=new T.Group();e.position.set(s*ex,.13,ez);face.add(e);ball(e,white,[0,0,0],er);const ir=new T.Group();e.add(ir);ball(ir,mat('#4a2814',.3),[0,0,er*.76],[er*.5,er*.5,er*.32]);ball(ir,mat('#070505',.15),[0,0,er*.88],[er*.3,er*.3,er*.24]);const gl=ball(ir,new T.MeshBasicMaterial({color:'#fff'}),[er*.16,er*.18,er*1.06],er*.1);gl.castShadow=false;
  const lid=add(e,new T.SphereGeometry(er*1.09,32,16,0,Math.PI*2,0,Math.PI/2),new T.MeshStandardMaterial({color:te?'#bd7d53':'#b57246',roughness:.6,side:T.DoubleSide}));
  const bag=ball(face,mat('#a9704f',.7),[s*ex,-.06,ez+.1],[er*.95,.05,.06]);
  const br=add(face,new T.CapsuleGeometry(te?.055:.062,te?.24:.26,6,14),hair,[s*ex,.42,ez+.13],1);eyes.push({s,ir,lid,br,bag})}
 if(te){for(const s of[-1,1]){const sh=new T.Shape(),w=.225,h=.18,r=.08;sh.moveTo(-w+r,-h);sh.lineTo(w-r,-h);sh.quadraticCurveTo(w,-h,w,-h+r);sh.lineTo(w,h-r);sh.quadraticCurveTo(w,h,w-r,h);sh.lineTo(-w+r,h);sh.quadraticCurveTo(-w,h,-w,h-r);sh.lineTo(-w,-h+r);sh.quadraticCurveTo(-w,-h,-w+r,-h);
   const pts=sh.getPoints(8).map(p=>new T.Vector3(p.x,p.y,0));add(face,new T.TubeGeometry(new T.CatmullRomCurve3(pts,true),80,.024,8,true),mat('#101014',.3),[s*.265,.11,.745]);add(face,new T.CapsuleGeometry(.02,.5,4,8),mat('#101014',.3),[s*.6,.14,.48],1,[1.35,0,s*.35])}
  add(face,new T.CapsuleGeometry(.022,.06,4,8),mat('#101014',.3),[0,.14,.77],1,[0,0,1.57]);
  for(const s of[-1,1]){ball(face,hair,[s*.13,-.27,.68],[.2,.095,.13],[0,s*.25,s*-.18]);ball(face,hair,[s*.29,-.32,.6],[.13,.07,.1],[0,s*.4,s*-.5])}
  add(face,new T.SphereGeometry(1,40,20,0,Math.PI*2,0,1.5),hair,[0,.05,-.07],[.765,.79,.74],[-.62,0,0]);
  for(let i=0;i<7;i++)ball(face,hair,[-.42+i*.15,.62+Math.sin(i*.55)*.07,.33-Math.abs(i-3)*.045],[.17,.13,.23],[.2,0,-.35+i*.05]);
  for(const s of[-1,1])ball(face,mat('#8d8a88',.8),[s*.67,.2,.06],[.08,.2,.2])
 }else{const n=170;for(let i=0;i<n;i++){const y=1-2*(i+.5)/n,r=Math.sqrt(1-y*y),a=i*2.39996,x=Math.cos(a)*r,z=Math.sin(a)*r;if(y<.05&&z>-.25||z>.25&&y<.62||y<-.35)continue;const q=.15+hash(i)*.07;ball(face,hair,[x*.62*(1+hash(i+9)*.14),y*.82+.06,z*.64-.02],[q,q*(.85+hash(i+3)*.3),q])}
  for(const s of[-1,1])ball(face,hair,[s*.07,-.29,.6],[.07,.013,.02],[0,s*.3,s*-.15])}
 const mouthM=mat('#3d1012',.6),lipM=mat(te?'#8a4a34':'#8a4430',.6),my=te?-.47:-.42,mz=te?.6:.5;
 const mo=ball(face,mouthM,[0,my,mz],.1),grin=new T.Group(),gm=add(grin,new T.SphereGeometry(1,40,20,0,Math.PI*2,Math.PI/2,Math.PI/2),new T.MeshStandardMaterial({color:'#3d1012',roughness:.6,side:T.DoubleSide}),[0,0,0]),gt=add(grin,new T.CapsuleGeometry(.032,.2,6,14),white,[0,-.012,.062],1,[0,0,1.5708]),tong=ball(grin,mat('#c8505a',.5),[0,-.12,.035],[.09,.05,.045]),teeth=ball(face,white,[0,my+.05,mz+.03],.05);let lip=add(face,new T.BufferGeometry(),lipM);
 // arms
 const arms=[-1,1].map(s=>({s,u:new Bone(g,cloth,te?.23:.18,te?.2:.15),f:new Bone(g,te?skin:cloth,te?.115:.145,te?.09:.125),h:hand(g,skin,s),cuff:te?null:ball(g,cloth2,[0,0,0],[.14,.09,.12])}));
 if(te)arms.forEach(a=>{a.sl=new Bone(g,cloth2,.21,.215)});
 g.update=p=>{
  body.rotation.x=p.lean||0;body.position.set(p.bx||0,p.by||0,p.bz||0);body.scale.set(1+(p.br||0)*.02,1+(p.br||0)*.03,1+(p.br||0)*.03);
  const n=p.neck||[0,1.1,0];H.position.set(...n);H.rotation.set(...(p.head||[0,0,0]));const q=p.sq||0;H.scale.set(1+q*.5,1-q,1+q*.5);
  eyes.forEach(e=>{const gz=p.gaze||[0,0];e.ir.rotation.set(-gz[1],gz[0],0);e.ir.visible=(p.lid||0)<.86;e.lid.rotation.x=lerp(-.35,1.55,clamp(p.lid||0));e.br.position.y=(te?.4:.42)+(p.brow||0)*.1;e.br.rotation.z=1.57+e.s*(p.worry||0)*-.38;e.bag.visible=!!p.tired});
  const op=p.open||0,sm=p.smile||0,w=(te?.17:.15)*(1+Math.max(0,sm)*.55);
  const gr=op>.03&&sm>.45;grin.visible=gr;if(!grin.parent)face.add(grin);grin.position.set(0,my+.06,mz-.005);gm.scale.set(w*1.1,.05+op*.3,.1);gt.scale.set(1,w*3.4,1);tong.position.y=-.03-op*.2;tong.visible=op>.3;mo.visible=op>.03&&!gr;mo.scale.set(w*.95,.02+op*.17,.07);mo.position.y=my-op*.06;teeth.visible=false;teeth.scale.set(w*.72,.035,.05);teeth.position.y=my+op*.07-.01;
  lip.visible=op<=.03;if(lip.visible){lip.geometry.dispose();const c=new T.QuadraticBezierCurve3(new T.Vector3(-w,my+sm*.09,mz-.04),new T.Vector3(0,my-sm*.12,mz+.11),new T.Vector3(w,my+sm*.09,mz-.04));lip.geometry=new T.TubeGeometry(c,16,.024,8)}
  arms.forEach((a,i)=>{const hd=p.hands[i],sh=new T.Vector3(a.s*SH,SY,0).applyEuler(body.rotation).add(body.position),t=new T.Vector3(...hd.p);const L1=.8,L2=.78;let d=t.clone().sub(sh),l=Math.min(d.length(),L1+L2-.02);d.normalize();const wr=sh.clone().addScaledVector(d,l);
   const c=(L1*L1+l*l-L2*L2)/(2*L1*l),pole=new T.Vector3(...(hd.pole||[a.s*.8,-1,.2]));pole.addScaledVector(d,-pole.dot(d)).normalize();const el=sh.clone().addScaledVector(d,L1*c).addScaledVector(pole,L1*Math.sqrt(Math.max(0,1-c*c)));
   a.u.set(sh,el);a.f.set(el,wr);if(a.sl){a.u.set(sh,sh.clone().lerp(el,.75));a.sl.set(sh.clone().lerp(el,.5),sh.clone().lerp(el,.76));a.skinU??=new Bone(g,skin,.13,.12);a.skinU.set(sh.clone().lerp(el,.6),el)}
   if(a.cuff)a.cuff.position.copy(wr);a.h.g.position.copy(wr);a.h.g.rotation.set(...(hd.r||[0,0,0]));
   a.h.f.forEach((f,j)=>{const cu=Array.isArray(hd.curl)?hd.curl[j]:hd.curl||0;f[0].rotation.x=cu*(f[2]?.7:1.5);f[1].rotation.x=cu*(f[2]?.9:1.6)})});
 };
 g.H=H;return g}
export function canvasTex(w,h,draw){const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;return t}
