/* =====================================================================
   PARCHE DE MAPA Y TEXTURAS (de ESTE2 a tu index)
   Todo va dentro del <script> principal (el que empieza con (function(){).
   No toca login, online, tienda ni admin.
   ===================================================================== */

/* ---------- PASO 1: AÑADIR (justo debajo de la función rng) ---------- */
function hexA(a){return('0'+Math.max(0,Math.min(255,Math.round(a*255))).toString(16)).slice(-2);}


/* ---------- PASO 2: SUSTITUIR la función buildBG completa ---------- */
function buildBG(st){
 const o={sky:mkCanvas(W*LS,H*LS),layers:[]},g=o.sky.getContext('2d');g.scale(LS,LS);
 const R=rng(st.n.length*977+st.sky[0].charCodeAt(2)),s=st.sun,n=st.sky.length,hz=st.sky[n-1],glowRGB=hex2rgb(s.glow).join(',');
 let r=g.createLinearGradient(0,0,0,H);st.sky.forEach((cl,i)=>r.addColorStop(i/(n-1),cl));g.fillStyle=r;g.fillRect(0,0,W,H);
 r=g.createLinearGradient(0,H*.3,0,H*.95);r.addColorStop(0,hz+'00');r.addColorStop(1,shade(hz,.2)+'aa');g.fillStyle=r;g.fillRect(0,0,W,H);
 if(st.stars){
  g.globalCompositeOperation='screen';
  for(let i=0;i<170;i++){const k=R(),x=k*W,y=40+k*200+(R()-.5)*110,rad=18+R()*58,rg=g.createRadialGradient(x,y,0,x,y,rad),hue=R()<.55?'150,140,255':'255,170,220';rg.addColorStop(0,'rgba('+hue+','+(.04+R()*.05).toFixed(3)+')');rg.addColorStop(1,'rgba('+hue+',0)');g.fillStyle=rg;g.fillRect(x-rad,y-rad,rad*2,rad*2);}
  g.globalCompositeOperation='multiply';
  for(let i=0;i<70;i++){const k=R(),x=k*W,y=45+k*200+(R()-.5)*40,rad=6+R()*22,rg=g.createRadialGradient(x,y,0,x,y,rad);rg.addColorStop(0,'rgba(10,8,30,.35)');rg.addColorStop(1,'rgba(10,8,30,0)');g.fillStyle=rg;g.fillRect(x-rad,y-rad,rad*2,rad*2);}
  g.globalCompositeOperation='source-over';const SCOL=['#ffffff','#cfe0ff','#fff1d8','#ffd2bf','#bcd2ff'];
  for(let i=0;i<1500;i++){const band=i<550,k=R(),x=band?k*W:R()*W,y=band?40+k*200+(R()-.5)*90:R()*H*.72,mg=Math.pow(R(),band?9:7);g.globalAlpha=Math.max(0,(.12+mg*.88)*(1-y/(H*.78)));g.fillStyle=SCOL[i%5];g.beginPath();g.arc(x,y,.3+mg*1.4,0,6.3);g.fill();}
  g.globalAlpha=1;}
 r=g.createRadialGradient(s.x,s.y,s.r*.3,s.x,s.y,s.r*6.5);r.addColorStop(0,s.glow+'aa');r.addColorStop(.22,s.glow+'40');r.addColorStop(1,s.glow+'00');g.fillStyle=r;g.fillRect(0,0,W,H);
 g.save();g.globalCompositeOperation='lighter';
 for(let i=0;i<22;i++){const a=R()*6.283,wd=.012+R()*.035,len=s.r*(4+R()*7),rg=g.createRadialGradient(s.x,s.y,s.r,s.x,s.y,len);rg.addColorStop(0,s.glow+(s.moon?'07':'12'));rg.addColorStop(1,s.glow+'00');g.fillStyle=rg;g.beginPath();g.moveTo(s.x,s.y);g.lineTo(s.x+Math.cos(a-wd)*len,s.y+Math.sin(a-wd)*len);g.lineTo(s.x+Math.cos(a+wd)*len,s.y+Math.sin(a+wd)*len);g.closePath();g.fill();}
 g.restore();
 if(s.moon){g.save();g.beginPath();g.arc(s.x,s.y,s.r,0,6.3);g.clip();
  r=g.createRadialGradient(s.x-s.r*.35,s.y-s.r*.35,s.r*.1,s.x,s.y,s.r*1.05);r.addColorStop(0,'#fdfbff');r.addColorStop(.6,'#dadaea');r.addColorStop(1,'#8a8caa');g.fillStyle=r;g.fillRect(s.x-s.r,s.y-s.r,s.r*2,s.r*2);
  g.globalCompositeOperation='multiply';g.globalAlpha=.5;g.fillStyle=g.createPattern(rockTex(),'repeat');g.fillRect(s.x-s.r,s.y-s.r,s.r*2,s.r*2);g.globalAlpha=1;
  [[-14,-8,14],[12,10,11],[-6,16,8],[8,-16,8],[19,-4,6]].forEach(q=>{const rg=g.createRadialGradient(s.x+q[0],s.y+q[1],0,s.x+q[0],s.y+q[1],q[2]*1.3);rg.addColorStop(0,'rgba(95,100,140,.5)');rg.addColorStop(1,'rgba(95,100,140,0)');g.fillStyle=rg;g.fillRect(s.x-s.r,s.y-s.r,s.r*2,s.r*2);});
  g.globalCompositeOperation='source-over';
  for(let i=0;i<26;i++){const a=R()*6.283,d=Math.sqrt(R())*s.r*.9,cx=s.x+Math.cos(a)*d,cy=s.y+Math.sin(a)*d,cr=.8+Math.pow(R(),2)*4.5;
   g.fillStyle='rgba(70,72,105,.32)';g.beginPath();g.arc(cx,cy,cr,0,6.3);g.fill();
   g.lineWidth=.7;g.strokeStyle='rgba(255,255,255,.45)';g.beginPath();g.arc(cx,cy,cr,.1,1.9);g.stroke();g.strokeStyle='rgba(40,40,70,.45)';g.beginPath();g.arc(cx,cy,cr,3.3,4.9);g.stroke();}
  r=g.createRadialGradient(s.x-s.r*.2,s.y-s.r*.2,s.r*.55,s.x,s.y,s.r);r.addColorStop(0,'rgba(0,0,20,0)');r.addColorStop(1,'rgba(10,10,40,.45)');g.fillStyle=r;g.fillRect(s.x-s.r,s.y-s.r,s.r*2,s.r*2);
  g.restore();}
 else{r=g.createRadialGradient(s.x,s.y,0,s.x,s.y,s.r*1.15);r.addColorStop(0,'#ffffff');r.addColorStop(.5,'#fffaf0');r.addColorStop(.8,s.col);r.addColorStop(1,s.col+'00');g.fillStyle=r;g.beginPath();g.arc(s.x,s.y,s.r*1.15,0,6.3);g.fill();}
 const nL=st.layers.length;
 st.layers.forEach((L,li)=>{const WW=W+2*PADX,cv2=mkCanvas(WW*LS,(H+80)*LS),c2=cv2.getContext('2d');c2.scale(LS,LS);
  const depth=nL>1?1-li/(nL-1):0,R2=rng(li*131+7+st.n.length*17),ph=[R2()*9,R2()*9,R2()*9,R2()*9],ys=[];
  for(let x=0;x<=WW+8;x+=4){const q=x-PADX;ys.push(L.base+40+Math.sin(q*L.f1)*L.a1+Math.sin(q*L.f2+1.7)*L.a2+Math.sin(q*L.f2*2.7+ph[0])*L.a2*.5+Math.sin(q*L.f2*6.3+ph[1])*L.a2*.25+Math.sin(q*.19+ph[2])*1.8+Math.sin(q*.47+ph[3])*1);}
  const path=()=>{c2.beginPath();c2.moveTo(0,H+90);ys.forEach((y,i)=>c2.lineTo(i*4,y));c2.lineTo(WW+8,H+90);c2.closePath();};
  let gr=c2.createLinearGradient(0,L.base-L.a1,0,H+80);gr.addColorStop(0,L.c1);gr.addColorStop(1,L.c2);c2.fillStyle=gr;path();c2.fill();
  c2.save();path();c2.clip();
  c2.globalCompositeOperation='overlay';c2.globalAlpha=.35+.4*(1-depth);c2.fillStyle=c2.createPattern(rockTex(),'repeat');c2.fillRect(0,0,WW,H+80);
  c2.globalCompositeOperation='source-over';c2.globalAlpha=1;
  const sunX=s.x+PADX;
  for(let i=0;i<ys.length-1;i++){const x=i*4,i0=Math.max(0,i-4),i1=Math.min(ys.length-1,i+5),sl=(ys[i1]-ys[i0])/((i1-i0)*4),side=Math.sign(sunX-x)||1,lit=Math.max(-1,Math.min(1,-sl*side*1.6));if(Math.abs(lit)<.05)continue;
   const col=lit>0?glowRGB:'0,0,12',al=Math.abs(lit)*(lit>0?.2:.28),sg=c2.createLinearGradient(0,ys[i],0,ys[i]+95);sg.addColorStop(0,'rgba('+col+','+al.toFixed(3)+')');sg.addColorStop(1,'rgba('+col+',0)');c2.fillStyle=sg;c2.fillRect(x,ys[i]-2,4.6,97);}
  c2.lineCap='round';for(let i=0;i<60;i++){const xi=(R2()*(ys.length-1))|0;let x=xi*4,y=ys[xi]+2;c2.beginPath();c2.moveTo(x,y);const len=12+R2()*45;for(let d=0;d<len;d+=6){x+=(R2()-.5)*4;y+=6;c2.lineTo(x,y);}c2.strokeStyle='rgba(0,0,0,'+(.06+R2()*.1).toFixed(3)+')';c2.lineWidth=.6+R2()*1.5;c2.stroke();}
  c2.restore();
  if(st.tufts||st.clouds){const tc=st.clouds?shade(L.c2,-.08):shade(L.c2,-.3);c2.fillStyle=tc;
   for(let x=0;x<WW;x+=2+R2()*7){if(R2()<.4)continue;const i=Math.min(ys.length-1,(x/4)|0),y=ys[i],th=(5+R2()*13)*(1.5-depth*.7);c2.beginPath();
    if(st.clouds){c2.arc(x,y+1,th*.32,Math.PI,0);}else{c2.moveTo(x,y-th);c2.lineTo(x+th*.13,y-th*.6);c2.lineTo(x+th*.07,y-th*.6);c2.lineTo(x+th*.28,y+2);c2.lineTo(x-th*.28,y+2);c2.lineTo(x-th*.07,y-th*.6);c2.lineTo(x-th*.13,y-th*.6);}
    c2.closePath();c2.fill();}}
  c2.globalCompositeOperation='source-atop';gr=c2.createLinearGradient(0,L.base-L.a1,0,H+80);gr.addColorStop(0,hz+hexA(.12+depth*.48));gr.addColorStop(1,hz+hexA(.04+depth*.22));c2.fillStyle=gr;c2.fillRect(0,0,WW,H+80);
  c2.globalCompositeOperation='source-over';c2.beginPath();ys.forEach((y,i)=>i?c2.lineTo(i*4,y):c2.moveTo(0,y));c2.strokeStyle=s.glow+hexA(.16+.22*depth);c2.lineWidth=1.1;c2.stroke();
  if(depth>0){const cv3=mkCanvas(cv2.width,cv2.height),c3=cv3.getContext('2d');c3.filter='blur('+(depth*1.5*LS).toFixed(1)+'px)';c3.drawImage(cv2,0,0);o.layers.push(cv3);}else o.layers.push(cv2);});
 if(st.clouds)o.clouds=[makeCloud(rng(11),0),makeCloud(rng(22),0),makeCloud(rng(33),0)];
 if(st.lava)o.smoke=[makeCloud(rng(44),1),makeCloud(rng(55),1)];
 o.fly=glowSprite('#d8ffb0');return o;}


/* ---------- PASO 3: SUSTITUIR la función drawBG completa ---------- */
function drawBG(c,st,t){
 const o=st._bg||(st._bg=buildBG(st)),ox=cam.x-480,oy=cam.y-300;
 c.drawImage(o.sky,0,0,W,H);
 if(st.stars){c.fillStyle='#ffffff';const sx=st.sun.x,sy=st.sun.y;for(let i=0;i<st.stars;i+=2){const x=((i*137.5)%W)-ox*.02,y=((i*71.3)%300)-oy*.01;if(Math.abs(x-sx)<60&&Math.abs(y-sy)<60)continue;c.globalAlpha=.3+.7*Math.abs(Math.sin(t*1.5+i));const z=i%4?1.5:2.6;c.fillRect(x,y,z,z);}c.globalAlpha=1;}
 if(o.clouds){for(let i=0;i<7;i++){const sc=.38+((i*37)%5)*.1,cw=260*sc,ch=115*sc,cx=(((i*230+t*(6+i%3*4))%(W+420))-210)-ox*.08,cy=70+((i*53)%170)-oy*.04;c.globalAlpha=.8+.2*sc;c.drawImage(o.clouds[i%3],cx-cw/2,cy-ch*.7,cw,ch);}c.globalAlpha=1;}
 if(o.smoke){for(let i=0;i<5;i++){const sc=.55+((i*29)%4)*.15,cw=260*sc,ch=115*sc,cx=(((i*260+t*(3+i%2*2))%(W+460))-230)-ox*.06,cy=30+((i*61)%120)-oy*.03;c.globalAlpha=.6;c.drawImage(o.smoke[i%2],cx-cw/2,cy-ch/2,cw,ch);}c.globalAlpha=1;}
 st.layers.forEach((L,i)=>{const sy0=Math.max(0,Math.floor(L.base+40-L.a1-L.a2-12)),off=ox*L.par*3,dy=-40-oy*L.par*.8;c.drawImage(o.layers[i],(PADX+off)*LS,sy0*LS,W*LS,(H+80-sy0)*LS,0,dy+sy0,W,H+80-sy0);});
 {const hz=st.sky[st.sky.length-1],mg=c.createLinearGradient(0,H*.5,0,H);mg.addColorStop(0,hz+'00');mg.addColorStop(1,hz+(st.lava?'22':'48'));c.fillStyle=mg;c.fillRect(0,H*.5,W,H*.5);}
 if(st.lava){const g=c.createLinearGradient(0,H-170,0,H);g.addColorStop(0,'rgba(255,90,20,0)');g.addColorStop(1,'rgba(255,110,30,.6)');c.fillStyle=g;c.fillRect(0,H-170,W,170);}
 c.globalCompositeOperation='lighter';
 if(st.amb==='fly'){for(let i=0;i<24;i++){const x=(((i*83.7+Math.sin(t*.4+i)*40+t*6)%W)+W)%W-ox*.1,y=250+((i*47.3)%240)+Math.sin(t*.8+i*2)*14;c.globalAlpha=.3+.7*Math.pow(Math.sin(t*2+i),2);c.drawImage(o.fly,x-12,y-12,24,24);}c.globalAlpha=1;}
 else if(st.amb==='ember'){for(let i=0;i<30;i++){const x=(i*71.7+Math.sin(t+i)*25)%W,y=H-((t*(30+i%5*12)+i*53)%(H+40));c.fillStyle=i%3?'rgba(255,150,40,.8)':'rgba(255,220,120,.9)';c.fillRect(x-1.5,y-1.5,3+i%3,3+i%3);}}
 else{c.fillStyle='rgba(255,255,255,.55)';for(let i=0;i<22;i++){const x=(i*91+t*8*(1+i%3))%W,y=(i*57+Math.sin(t*.5+i)*20)%H;c.fillRect(x-1,y-1,3,3);}}
 c.globalCompositeOperation='source-over';}


/* ---------- PASO 4: SUSTITUIR la función drawIslandStatic completa ---------- */
function drawIslandStatic(c,st,noPlats){
 const B=BLOCK,x0=B.x,x1=B.x+B.w,y0=B.y,mx=(x0+x1)/2;
 let g=c.createRadialGradient(mx,y0+120,20,mx,y0+120,380);g.addColorStop(0,st.acc+'38');g.addColorStop(1,st.acc+'00');c.fillStyle=g;c.fillRect(x0-300,y0-60,B.w+600,560);
 g=c.createLinearGradient(0,y0,0,y0+300);g.addColorStop(0,st.rock[0]);g.addColorStop(1,st.rock[1]);c.fillStyle=g;rockPath(c);c.fill();
 c.save();rockPath(c);c.clip();
 g=c.createLinearGradient(x0,0,x1,0);g.addColorStop(0,'rgba(0,0,0,.35)');g.addColorStop(.25,'rgba(0,0,0,0)');g.addColorStop(.75,'rgba(255,255,255,.04)');g.addColorStop(1,'rgba(0,0,0,.4)');c.fillStyle=g;c.fillRect(x0-10,y0,B.w+20,320);
 c.strokeStyle='rgba(255,255,255,.07)';c.lineWidth=2;for(let k=1;k<9;k++){c.beginPath();for(let x=x0;x<=x1;x+=20)c.lineTo(x,y0+k*30+Math.sin(x*.03+k)*5);c.stroke();}
 c.strokeStyle='rgba(0,0,0,.28)';c.lineWidth=1.5;for(let k=0;k<7;k++){const bx=x0+40+k*80;c.beginPath();c.moveTo(bx,y0+10);c.lineTo(bx+14,y0+50);c.lineTo(bx-4,y0+86);c.stroke();}
 {c.globalCompositeOperation='overlay';c.globalAlpha=.5;c.fillStyle=c.createPattern(rockTex(),'repeat');c.fillRect(x0-20,y0-10,B.w+40,340);
  c.save();c.scale(2.2,2.2);c.globalAlpha=.28;c.fillRect((x0-20)/2.2,(y0-10)/2.2,(B.w+40)/2.2,340/2.2);c.restore();
  c.globalCompositeOperation='source-over';c.globalAlpha=1;const R=rng(42+st.n.length);
  for(let k=0;k<80;k++){const fx=x0+R()*B.w,fy=y0+20+R()*260,fr=8+R()*26,fg=c.createLinearGradient(fx-fr,fy-fr,fx+fr,fy+fr);fg.addColorStop(0,'rgba(255,255,255,.12)');fg.addColorStop(.5,'rgba(255,255,255,0)');fg.addColorStop(1,'rgba(0,0,0,.25)');c.fillStyle=fg;c.beginPath();
   for(let j=0;j<6;j++){const a=j*1.047+R()*.5,q=fr*(.6+R()*.5);c.lineTo(fx+Math.cos(a)*q,fy+Math.sin(a)*q);}c.closePath();c.fill();}
  c.lineCap='round';c.lineJoin='round';
  for(let k=0;k<18;k++){let x=x0+R()*B.w,y=y0+16+R()*200;const pts=[x,y],seg=3+(R()*6|0);for(let j=0;j<seg;j++){x+=(R()-.5)*18;y+=5+R()*12;pts.push(x,y);}c.lineWidth=.7+R()*1.6;
   c.strokeStyle='rgba(255,255,255,.14)';c.beginPath();for(let j=0;j<pts.length;j+=2)c.lineTo(pts[j]+1.2,pts[j+1]+1.2);c.stroke();
   c.strokeStyle='rgba(0,0,0,.38)';c.beginPath();for(let j=0;j<pts.length;j+=2)c.lineTo(pts[j],pts[j+1]);c.stroke();}
  if(st.lava){c.globalCompositeOperation='lighter';for(let k=0;k<12;k++){let x=x0+40+R()*(B.w-80),y=y0+40+R()*160;c.beginPath();c.moveTo(x,y);for(let j=0;j<6;j++){x+=(R()-.5)*22;y+=6+R()*10;c.lineTo(x,y);}
   c.strokeStyle='rgba(255,90,20,.35)';c.lineWidth=6;c.stroke();c.strokeStyle='rgba(255,170,60,.9)';c.lineWidth=1.4;c.stroke();}c.globalCompositeOperation='source-over';}
  const lx=st.sun.x<480?x0:x1;g=c.createRadialGradient(lx,y0,10,lx,y0,560);g.addColorStop(0,st.sun.glow+'55');g.addColorStop(1,st.sun.glow+'00');c.globalCompositeOperation='soft-light';c.fillStyle=g;c.fillRect(x0-20,y0-10,B.w+40,340);c.globalCompositeOperation='source-over';
  g=c.createLinearGradient(0,y0,0,y0+48);g.addColorStop(0,'rgba(0,0,0,.6)');g.addColorStop(1,'rgba(0,0,0,0)');c.fillStyle=g;c.fillRect(x0-20,y0,B.w+40,48);
  g=c.createLinearGradient(0,y0+80,0,y0+310);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,.55)');c.fillStyle=g;c.fillRect(x0-20,y0+80,B.w+40,240);}
 c.restore();
 if(st.tufts){const R=rng(7);c.lineCap='round';for(let k=0;k<70;k++){const x=x0+R()*B.w,l=8+R()*40;c.strokeStyle=R()<.5?'rgba(40,30,25,.8)':shade(st.grass[0],-.45);c.lineWidth=.6+R()*1.2;c.beginPath();c.moveTo(x,y0+6);c.quadraticCurveTo(x+(R()-.5)*14,y0+6+l*.6,x+(R()-.5)*10,y0+6+l);c.stroke();}}
 c.strokeStyle=shade(st.rock[1],-.2);c.lineWidth=2;rockPath(c);c.stroke();
 for(let i=0;i<5;i++){const x=x0+70+i*105;c.fillStyle=st.acc;c.beginPath();c.moveTo(x,y0+30);c.lineTo(x+4,y0+36);c.lineTo(x,y0+42);c.lineTo(x-4,y0+36);c.closePath();c.fill();}
 g=c.createLinearGradient(0,y0-6,0,y0+10);g.addColorStop(0,st.grass[0]);g.addColorStop(1,shade(st.grass[0],-.3));c.fillStyle=g;c.beginPath();c.roundRect?c.roundRect(x0-8,y0-6,B.w+16,16,6):c.rect(x0-8,y0-6,B.w+16,16);c.fill();
 if(st.tufts){c.fillStyle=st.grass[0];for(let x=x0-4;x<x1+4;x+=11){const h=5+((x*7)%6);c.beginPath();c.moveTo(x,y0-5);c.lineTo(x+3,y0-5-h);c.lineTo(x+6,y0-5);c.fill();}}
 c.strokeStyle=st.grass[1];c.lineWidth=2.2;c.beginPath();c.moveTo(x0-6,y0-5.5);c.lineTo(x1+6,y0-5.5);c.stroke();
 {const R=rng(11);c.lineCap='round';
  if(st.tufts){for(let k=0;k<2600;k++){const x=x0-6+R()*(B.w+12),h=2.5+Math.pow(R(),1.6)*11,lean=(R()-.5)*5;c.strokeStyle=R()<.15?st.grass[1]:shade(st.grass[0],(R()-.6)*.6);c.lineWidth=.5+R()*.7;c.beginPath();c.moveTo(x,y0-3+R()*3);c.quadraticCurveTo(x+lean*.3,y0-4-h*.6,x+lean,y0-4-h);c.stroke();}
   for(let k=0;k<30;k++){const x=x0+R()*B.w,y=y0-5-R()*7;c.fillStyle=['#fff6d0','#c8b0ff','#ffd0e8'][k%3];c.beginPath();c.arc(x,y,1.1,0,6.3);c.fill();}}
  else{for(let k=0;k<700;k++){const x=x0-6+R()*(B.w+12),y=y0-4+R()*8,rd=.5+Math.pow(R(),3)*3.4;c.fillStyle=shade(st.grass[0],(R()-.5)*.7);c.beginPath();c.ellipse(x,y,rd*1.3,rd,0,0,6.3);c.fill();if(rd>1.4){c.fillStyle='rgba(255,255,255,.3)';c.beginPath();c.arc(x-rd*.35,y-rd*.35,rd*.35,0,6.3);c.fill();}}
   if(st.lava){c.globalCompositeOperation='lighter';for(let k=0;k<16;k++){let x=x0+R()*B.w,y=y0-1;c.beginPath();c.moveTo(x,y);for(let j=0;j<4;j++){x+=8+R()*10;y=y0-3+R()*7;c.lineTo(x,y);}c.strokeStyle='rgba(255,100,20,.4)';c.lineWidth=4;c.stroke();c.strokeStyle='#ffb048';c.lineWidth=1.1;c.stroke();}c.globalCompositeOperation='source-over';}}}
 for(const p of(noPlats?[]:PLATS)){
  g=c.createLinearGradient(0,p.y,0,p.y+14);g.addColorStop(0,st.plat[0]);g.addColorStop(1,st.plat[1]);c.fillStyle=g;
  c.beginPath();c.roundRect?c.roundRect(p.x,p.y,p.w,12,5):c.rect(p.x,p.y,p.w,12);c.fill();c.save();c.clip();c.globalCompositeOperation='overlay';c.globalAlpha=.75;c.fillStyle=c.createPattern(rockTex(),'repeat');c.fillRect(p.x,p.y,p.w,14);c.globalCompositeOperation='source-over';c.globalAlpha=1;g=c.createLinearGradient(0,p.y,0,p.y+12);g.addColorStop(0,'rgba(255,255,255,.2)');g.addColorStop(.3,'rgba(255,255,255,0)');g.addColorStop(1,'rgba(0,0,0,.4)');c.fillStyle=g;c.fillRect(p.x,p.y,p.w,12);c.restore();
  c.strokeStyle=st.acc;c.globalAlpha=.8;c.lineWidth=2;c.beginPath();c.moveTo(p.x+4,p.y+1);c.lineTo(p.x+p.w-4,p.y+1);c.stroke();c.globalAlpha=1;
  c.fillStyle=shade(st.plat[1],-.1);for(let k=0;k<3;k++){const bx=p.x+p.w*(.2+k*.3);c.beginPath();c.moveTo(bx-7,p.y+11);c.lineTo(bx,p.y+26+k%2*8);c.lineTo(bx+7,p.y+11);c.fill();}
  c.globalCompositeOperation='lighter';g=c.createRadialGradient(p.x+p.w/2,p.y+12,2,p.x+p.w/2,p.y+12,p.w*.5);g.addColorStop(0,st.acc+'40');g.addColorStop(1,st.acc+'00');c.fillStyle=g;c.fillRect(p.x-20,p.y,p.w+40,50);c.globalCompositeOperation='source-over';}
}


/* ---------- PASO 5: AÑADIR la función postFx (junto a banner/render) ---------- */
let BL1=null,BL2=null,BL3=null,GRN=null;
function postFx(c){const st=ST[stageIdx];
 if(Q>=1){if(!BL1){BL1=mkCanvas(240,135);BL2=mkCanvas(120,68);BL3=mkCanvas(240,135);}
  const b1=BL1.getContext('2d'),b2=BL2.getContext('2d'),b3=BL3.getContext('2d');
  b1.clearRect(0,0,240,135);b1.drawImage(cv,0,0,240,135);
  b2.globalCompositeOperation='source-over';b2.clearRect(0,0,120,68);b2.drawImage(BL1,0,0,120,68);
  b2.globalCompositeOperation='multiply';b2.drawImage(BL2,0,0);b2.drawImage(BL2,0,0);b2.globalCompositeOperation='source-over';
  b3.clearRect(0,0,240,135);b3.drawImage(BL2,0,0,240,135);
  c.save();c.globalCompositeOperation='screen';c.globalAlpha=st.clouds?.18:st.lava?.4:.6;c.drawImage(BL3,0,0,W,H);c.restore();}
 c.save();c.globalCompositeOperation='soft-light';let g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,'rgba(255,236,210,.32)');g.addColorStop(.6,'rgba(128,128,128,0)');g.addColorStop(1,'rgba(10,20,50,.5)');c.fillStyle=g;c.fillRect(0,0,W,H);
 c.globalCompositeOperation='screen';const sx=st.sun.x-(cam.x-480)*.05,sy=st.sun.y-(cam.y-300)*.03;g=c.createRadialGradient(sx,sy,0,sx,sy,560);g.addColorStop(0,st.sun.glow+'2c');g.addColorStop(1,st.sun.glow+'00');c.fillStyle=g;c.fillRect(0,0,W,H);
 if(!GRN){const g0=mkCanvas(160,160),gx=g0.getContext('2d'),id=gx.createImageData(160,160);for(let i=0;i<id.data.length;i+=4){const v=128+(Math.random()-.5)*120;id.data[i]=id.data[i+1]=id.data[i+2]=v;id.data[i+3]=255;}gx.putImageData(id,0,0);GRN=c.createPattern(g0,'repeat');}
 c.globalCompositeOperation='overlay';c.globalAlpha=.08;c.fillStyle=GRN;const ox=(Math.random()*160)|0,oy=(Math.random()*160)|0;c.translate(-ox,-oy);c.fillRect(0,0,W+ox,H+oy);
 c.restore();}


/* ---------- PASO 6: EN render() ----------
   a) Justo DESPUÉS de la línea  "c.restore();"  que cierra el bloque del mapa
      (la que va antes del comentario  /* pantalla *​/ ), añade:
          postFx(c);
   b) En la viñeta, cambia  rgba(0,0,0,.45)  por  rgba(0,0,0,.58)
*/


/* ---------- PASO 7: SOMBRA SUAVE de los luchadores ----------
   En drawFighter, sustituye esta línea:
     if(f.ground){c.fillStyle=f.p>1?'rgba(90,20,130,.4)':'rgba(0,0,0,.3)';c.beginPath();c.ellipse(0,1,20*sc,5*sc,0,0,6.3);c.fill();}
   por esta:
*/
if(f.ground){const s0=f.p>1?'60,10,90':'0,0,0',sg=c.createRadialGradient(0,2,0,0,2,27*sc);sg.addColorStop(0,'rgba('+s0+',.65)');sg.addColorStop(.35,'rgba('+s0+',.38)');sg.addColorStop(1,'rgba('+s0+',0)');c.save();c.scale(1,.24);c.fillStyle=sg;c.beginPath();c.arc(0,2,27*sc,0,6.3);c.fill();c.restore();}