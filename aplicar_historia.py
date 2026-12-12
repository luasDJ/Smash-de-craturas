#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Añade a tu index (el index_nuevo.html del paso anterior, o tu index.html):
  1. MODO HISTORIA "Ceniza y la Última Luna" (8 capítulos, escenas animadas)
  2. TALLER DE PERSONAJES para admin (crear, dar a una persona o a todos)
  3. Joystick y botones táctiles de ESTE4

Uso:   python aplicar_historia.py index_nuevo.html
Crea:  <archivo>_backup2.html  y  index_historia.html
Antes, ejecuta taller.sql en Supabase (y pon tu correo en su última línea).
"""
import re, shutil, sys
from pathlib import Path

avisos = []
def ok(m): print("  [OK]  " + m)
def fallo(m):
    avisos.append(m); print("  [!!]  " + m)

def una(t, viejo, nuevo, nombre):
    n = t.count(viejo)
    if n != 1:
        fallo("%s: esperaba 1 coincidencia y hay %d (no se aplicó)." % (nombre, n)); return t
    ok(nombre); return t.replace(viejo, nuevo)

def rx(t, patron, repl, nombre, flags=0):
    nuevo, n = re.subn(patron, repl, t, count=1, flags=flags)
    if n != 1:
        fallo("%s: no encontré el sitio (no se aplicó)." % nombre); return t
    ok(nombre); return nuevo

# ====================================================================
HERO = r"""D.push({id:'ceniza',art:'fox',story:true,name:'Ceniza',type:'Brasa lunar',w:.95,spd:1.12,jmp:1.1,pow:1.05,sp:{kind:'proj',name:'Chispa lunar',dmg:8,kb:5.5,speed:560,life:.9,size:11,ang:25,cd:.65},base:{c1:'#ffa94d',c2:'#fff0c8',c3:'#4a2a7a'},bm:'charge',th:['dorada','galaxia','abismo'],ult:'Eclipse invertido'});
"""

# ====================================================================
MAIN_JS = r"""/* ===================== MODO HISTORIA + TALLER ===================== */
var storyRun=null,storyGo=false;
function storyDone(){try{return localStorage.getItem('brawl_story_done')==='1';}catch(e){return false;}}
function storyN(){try{return Math.max(0,Math.min(STORY_CH.length,+localStorage.getItem('brawl_story_n')||0));}catch(e){return 0;}}
function storySet(n){try{localStorage.setItem('brawl_story_n',String(n));if(n>=STORY_CH.length)localStorage.setItem('brawl_story_done','1');}catch(e){}}
const LORE='Hace mil años, la Luna Madre selló a Rey Eclipse bajo las islas flotantes. La noche en que el sello se rompió nació Ceniza, una pequeña zorra de brasa lunar. Con la ayuda de Hadra, un hada misteriosa, debe cruzar el Valle Lunar, el Volcán y la Ciudad Nube antes de que la oscuridad lo devore todo.';
const SC_CAST={ceni:{id:'ceniza',s:0,n:'Ceniza',col:'#ffa94d'},hadra:{id:'fairy',s:0,n:'Hadra',col:'#ff9ad8'},sombri:{id:'ghost',s:0,n:'Sombri',col:'#b48cff'},zapo:{id:'mouse',s:0,n:'Zapo',col:'#d8ff5a'},rokk:{id:'golem',s:2,n:'Rokk',col:'#d8a060'},venomo:{id:'scorpion',s:0,n:'Venomo',col:'#ff7a5a'},gustar:{id:'bird',s:0,n:'Gustar',col:'#7ec8f0'},ferro:{id:'steel',s:0,n:'Ferro',col:'#b8c4d4'},nocto:{id:'bat',s:1,n:'Nocto',col:'#a47cff'},rey:{id:'dragon',s:2,n:'Rey Eclipse',col:'#9a4cff'}};
const STORY_CH=[
{t:'Prólogo: La noche sin luna',stage:0,foe:{k:'sombri',lvl:.25,pow:.85,lives:2},
 intro:[['n','Hace mil años, la Luna Madre selló a Rey Eclipse bajo las islas flotantes.'],['n','Esa noche el sello se rompió en siete Fragmentos Lunares.','crack'],['n','Y en el Valle Lunar, entre brasas y ceniza, despertó una pequeña zorra.','flash'],['ceni','¿Dónde estoy...? Todo está oscuro. ¿Y por qué me brilla la cola?'],['hadra','¡Por fin! Soy Hadra. Llevas la última Chispa Lunar, Ceniza. Sin ella, el Eclipse lo devorará todo.'],['ceni','¿Yo? ¡Pero si apenas sé pelear!'],['sombri','Chispa... lunar... ¡dámela! La oscuridad me lo ordena...','shake'],['hadra','¡Está poseído por el Eclipse! ¡Defiéndete, Ceniza!']],
 outro:[['sombri','Ay... ¿qué ha pasado? Tenía una voz fría dentro de la cabeza.'],['hadra','Tu chispa le ha limpiado la sombra. ¿Ves? Eres más fuerte de lo que crees.'],['ceni','¡Funciona! ¿Y ahora qué hacemos?'],['hadra','Hay fragmentos repartidos por las islas. Vamos a por el más cercano.']]},
{t:'El ladrón veloz',stage:0,foe:{k:'zapo',lvl:.35,pow:.9,lives:2},
 intro:[['zapo','¡Je, je! ¿Buscas el fragmento? Demasiado lenta, zorrita.'],['ceni','¡Devuélvelo! No es un juguete.'],['hadra','Es rapidísimo. Usa el escudo y la esquiva, Ceniza.']],
 outro:[['zapo','Vale, vale... me rindo. Lo guardaba para que no lo robara el Eclipse. Toma.'],['ceni','Un fragmento... ¡y brilla igual que mi cola!','flash']]},
{t:'Corazón de lava',stage:1,foe:{k:'rokk',lvl:.45,pow:1,lives:2,w:1.1},
 intro:[['n','En el Volcán, el calor deforma el aire. Un coloso de roca bloquea el camino.'],['rokk','NADIE... PASA... Órdenes... del Eclipse...','shake'],['ceni','¡Está dormido por dentro! ¡Hay que despertarlo a golpes!']],
 outro:[['rokk','Mmm... ¿he estado roncando? Perdón. Ese fragmento me daba pesadillas.'],['hadra','El Eclipse sabe que vamos tras sus fragmentos... y envía a sus mejores.']]},
{t:'Veneno en las brasas',stage:1,mods:{items:true},foe:{k:'venomo',lvl:.55,pow:1.05,lives:2},
 intro:[['venomo','Caen objetos locos del cielo... ¡y yo tengo veneno! Va a ser divertido.'],['ceni','¡Cuidado con los plátanos, Hadra!'],['hadra','¡Tú preocúpate de esquivar ese aguijón!']],
 outro:[['venomo','Mi aguijón se apagó. El Eclipse me prometió poder y solo me dio dolor de cola.'],['ceni','Nadie merece esa voz fría en la cabeza.']]},
{t:'Cielos de acero',stage:2,mods:{grav:true},foe:{k:'gustar',lvl:.6,pow:1.05,lives:2},
 intro:[['n','En Ciudad Nube la gravedad se vuelve ligera. Los saltos duran una eternidad.'],['gustar','¡Bienvenida a mi cielo! Aquí nadie toca el suelo... ni tú lo tocarás.'],['hadra','¡Aprovecha el doble salto, Ceniza!']],
 outro:[['gustar','Perdí en mi propio cielo... Está bien. Cuida ese fragmento, zorra.'],['ceni','¡Ya casi los tenemos todos!']]},
{t:'El general de acero',stage:2,foe:{k:'ferro',lvl:.75,pow:1.15,lives:2,w:1.2},
 intro:[['ferro','Soy el General Ferro. El Eclipse ordena: ni una chispa más.','shake'],['ceni','No pienso rendirme. ¡Ya casi llegamos!'],['hadra','Ferro es durísimo... pero no es invencible.']],
 outro:[['ferro','Mis órdenes... se desvanecen. La voz se ha ido. Gracias, pequeña.'],['ferro','Cuidado con Nocto. Sabe un secreto sobre tu guía.','dark']]},
{t:'La traición de la noche',stage:0,foe:{k:'nocto',lvl:.85,pow:1.2,lives:2},
 intro:[['nocto','El último fragmento no está en ninguna isla, Ceniza. Está a tu lado.','dark'],['ceni','¿De qué hablas?'],['hadra','...Es verdad. Yo soy el corazón de la Luna. Tenía miedo de decírtelo.'],['ceni','Hadra... da igual lo que seas. Eres mi amiga.','flash'],['nocto','Qué tierno. ¡El Eclipse os espera!']],
 outro:[['nocto','Te he subestimado, zorra. El Rey despierta en el Valle. Os espera.'],['hadra','Ceniza, si unimos mi luz y tu chispa... podemos sellarlo de nuevo.'],['ceni','No pienso perderte.']]},
{t:'Rey Eclipse',stage:0,foe:{k:'rey',lvl:.95,pow:1.3,lives:3,big:1.5,w:1.6},
 intro:[['n','El cielo se oscurece. La Luna entera se apaga.','crack'],['rey','Mil años bajo la tierra... Ahora la luz se acabó para siempre.','shake'],['hadra','¡Ceniza! ¡Toma mi luz! ¡Ahora!','flash'],['ceni','¡Chispa Lunar... y Hadra... juntas!','flash']],
 outro:[['rey','Imposible... Una zorra... y un hada...','shake'],['n','La Luna volvió a brillar. El sello se cerró con luz de brasa y de hada.','flash'],['hadra','Lo logramos, Ceniza. Ahora el valle tendrá noches en paz.'],['ceni','Y días de aventura. ¿Vamos a por el siguiente?'],['n','FIN. Ceniza queda desbloqueada para el resto de modos.','flash']]}
];
{const s=document.createElement('style');s.textContent=`
.sto{position:fixed;inset:0;z-index:800;background:radial-gradient(60% 50% at 50% 0,#2a2f5a,#0b0e1a 70%);overflow:auto;padding:max(14px,env(safe-area-inset-top)) 14px 28px}
.sto-in{max-width:1000px;margin:0 auto;display:flex;flex-direction:column;gap:14px}
.sto-head{display:flex;gap:12px;align-items:center;flex-wrap:wrap}
.sto-head h2{font:700 clamp(22px,4vw,34px) var(--display);margin:0;text-transform:uppercase}
.sto-head p{margin:0;color:var(--mute)}
.sto-lore{background:rgba(22,27,38,.8);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:10px;padding:12px 14px;color:#cfd6ea;line-height:1.5}
.sto-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:12px}
.sto-card{display:flex;flex-direction:column;align-items:center;gap:6px;padding:12px;border-radius:12px;border:2px solid var(--line);background:linear-gradient(170deg,#202845,#12162a);color:var(--fg);cursor:pointer;text-align:center;font:600 13px var(--body)}
.sto-card b{font:700 16px var(--display);text-transform:uppercase}
.sto-card.cur{border-color:var(--accent);box-shadow:0 0 0 3px rgba(255,178,61,.25)}
.sto-card.done{border-color:#5ad07a}.sto-card.lock{opacity:.4;filter:grayscale(1);cursor:not-allowed}
.sto-scene{position:fixed;inset:0;z-index:810;background:#000;display:flex;align-items:center;justify-content:center}
.sto-scene canvas{width:min(100vw,calc(100vh*16/9));height:auto;aspect-ratio:16/9;cursor:pointer}
.sto-scene button{position:absolute;top:max(10px,env(safe-area-inset-top));right:12px;background:rgba(10,13,22,.7)}
.sto-res{position:fixed;left:50%;top:50%;transform:translate(-50%,-50%);z-index:820;background:var(--panel);border:2px solid var(--accent);border-radius:14px;padding:20px 24px;text-align:center;max-width:90vw}
.sto-res h3{font:700 26px var(--display);margin:0 0 6px}.sto-res p{margin:0 0 14px;color:var(--mute)}
.hb.story{border-color:var(--accent);box-shadow:0 0 0 2px rgba(255,178,61,.2)}
.wk{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px}
.wk label{display:flex;flex-direction:column;gap:4px;font-size:12px;color:var(--mute)}
.wk input,.wk select{background:var(--panel2);color:var(--fg);border:1px solid var(--line);border-radius:6px;padding:7px;font:inherit;min-width:0}
.wk input[type=color]{padding:2px;height:36px}
.wk-top{display:grid;grid-template-columns:230px 1fr;gap:16px}
@media(max-width:700px){.wk-top{grid-template-columns:1fr}}
.wk-prev{background:radial-gradient(circle at 50% 70%,#2a3150,#10131b);border:1px solid var(--line);border-radius:12px;display:flex;flex-direction:column;align-items:center;padding:8px;gap:6px}
.wk-prev canvas{width:200px;height:200px}
.mh.err{color:var(--p1)}
`;document.head.appendChild(s);}
document.body.insertAdjacentHTML('beforeend','<section id="storyScr" class="sto" hidden><div id="stoMap"></div></section><section id="stoScene" class="sto-scene" hidden><canvas id="stoCv" width="960" height="540"></canvas><button type="button" id="stoSkip" class="ghost">Saltar escena ▸▸</button></section><div id="stoRes" class="sto-res" hidden><h3 id="stoResT"></h3><p id="stoResP"></p><div><button type="button" id="stoRetry" class="okbtn" style="margin:0 6px 0 0">Reintentar</button><button type="button" id="stoLeave" class="ghost">Volver al mapa</button></div></div>');

/* ---- motor de escenas ---- */
var ST_={on:false,loop:false,lines:[],i:0,stage:0,txt:'',n:0,b:0,L:null,R:null,tL:0,tR:0,spk:null,fade:1,fadeTo:0,shake:0,flash:0,crack:0,crackP:0,dark:0,done:null,t:0,last:0,closing:false};
function sceneStart(lines,stage,done){Object.assign(ST_,{on:true,lines,i:-1,stage,L:null,R:null,spk:null,fade:1,fadeTo:0,crack:0,crackP:0,dark:0,flash:0,shake:0,done,txt:'',n:0,closing:false,last:0});
 $('stoScene').hidden=false;$('storyScr').hidden=true;sceneNext();if(!ST_.loop){ST_.loop=true;requestAnimationFrame(sceneLoop);}}
function sceneNext(){if(ST_.closing)return;if(ST_.i>=0&&ST_.n<ST_.txt.length){ST_.n=ST_.txt.length;return;}
 ST_.i++;if(ST_.i>=ST_.lines.length){ST_.closing=true;ST_.fadeTo=1;return;}
 const ln=ST_.lines[ST_.i],who=ln[0];ST_.txt=ln[1];ST_.n=0;ST_.spk=who;
 if(who==='ceni'){if(ST_.L!=='ceni'){ST_.L='ceni';ST_.tL=0;}}else if(who!=='n'&&ST_.R!==who){ST_.R=who;ST_.tR=0;}
 const fx=ln[2];if(fx==='shake')ST_.shake=1;else if(fx==='flash')ST_.flash=1;else if(fx==='crack')ST_.crack=1;else if(fx==='dark')ST_.dark=1;}
function sceneStop(){ST_.on=false;ST_.closing=false;$('stoScene').hidden=true;}
function sceneLoop(ts){if(!ST_.on){ST_.loop=false;return;}requestAnimationFrame(sceneLoop);
 const dt=Math.min(.05,ST_.last?(ts-ST_.last)/1000:.016);ST_.last=ts;ST_.t+=dt;sceneDraw($('stoCv').getContext('2d'),dt);
 if(ST_.closing&&ST_.fade>.97){const d=ST_.done;ST_.done=null;sceneStop();if(d)d();}}
function wrapTxt(c,txt,w){const ws=txt.split(' '),out=[];let l='';for(const x of ws){const t=l?l+' '+x:x;if(c.measureText(t).width>w&&l){out.push(l);l=x;}else l=t;}if(l)out.push(l);return out;}
function drawActor(c,key,x,sd,t,spk,tin){const q=SC_CAST[key],i=D.findIndex(d=>d.id===q.id);if(i<0)return;
 const e=Math.min(1,tin/.5),ease=1-Math.pow(1-e,3),bob=spk&&ST_.n<ST_.txt.length?Math.abs(Math.sin(t*10))*7:0;
 c.save();c.translate(x+(1-ease)*sd*280,392-bob);c.globalAlpha=(spk?1:.6)*Math.min(1,e*2);
 c.fillStyle='rgba(0,0,0,.35)';c.beginPath();c.ellipse(0,bob,64,10,0,0,6.3);c.fill();
 const s=spk?2.6:2.4;c.scale(-sd*s,s);drawCreature(c,D[i],skinOf(i,q.s),t,false);c.restore();}
function sceneDraw(c,dt){
 const t=ST_.t,st=ST[ST_.stage];cam.x=480;cam.y=300;cam.z=1;
 c.setTransform(1,0,0,1,0,0);c.fillStyle='#000';c.fillRect(0,0,960,540);
 ST_.n=Math.min(ST_.txt.length,ST_.n+dt*46);const bk=Math.floor(ST_.n/3);if(bk!==ST_.b){ST_.b=bk;if(ST_.n<ST_.txt.length)beep(260+Math.random()*120,.025,'square',.012);}
 c.save();if(ST_.shake>.02){c.translate((Math.random()-.5)*ST_.shake*16,(Math.random()-.5)*ST_.shake*16);ST_.shake*=Math.exp(-4*dt);}
 drawBG(c,st,t);drawIsland(c,st,t);
 if(ST_.crack){ST_.crackP=Math.min(1,ST_.crackP+dt*1.2);const s=st.sun;c.strokeStyle='rgba(255,255,255,.9)';c.lineWidth=2;c.beginPath();for(let k=0;k<7;k++){let a=k*.9+.3;c.moveTo(s.x,s.y);for(let j=1;j<=4;j++){a+=Math.sin(k*7+j)*.5;const l=s.r*.4*j*ST_.crackP;c.lineTo(s.x+Math.cos(a)*l,s.y+Math.sin(a)*l);}}c.stroke();}
 if(ST_.L)drawActor(c,ST_.L,250,-1,t,ST_.spk===ST_.L,ST_.tL);
 if(ST_.R)drawActor(c,ST_.R,710,1,t,ST_.spk===ST_.R,ST_.tR);
 ST_.tL+=dt;ST_.tR+=dt;
 if(ST_.dark){c.fillStyle='rgba(8,0,24,.45)';c.fillRect(0,0,960,540);}
 c.restore();
 c.fillStyle='#000';c.fillRect(0,0,960,36);c.fillRect(0,504,960,36);
 const ln=ST_.lines[ST_.i];
 if(ln){const q=SC_CAST[ln[0]],col=q?q.col:'#ffd24a';
  c.fillStyle='rgba(8,10,18,.9)';rr(c,40,408,880,92,14);c.fill();c.strokeStyle=col;c.lineWidth=3;c.stroke();
  c.textAlign='left';
  if(q){c.font='700 16px Chakra Petch,sans-serif';const w=c.measureText(q.n).width+28;c.fillStyle=col;rr(c,60,392,w,28,8);c.fill();c.fillStyle='#10131a';c.fillText(q.n,74,412);}
  c.font=(q?'500':'italic 500')+' 19px Inter,sans-serif';c.fillStyle='#eef1f8';
  let left=Math.floor(ST_.n);wrapTxt(c,ln[1],830).slice(0,3).forEach((s,k)=>{c.fillText(s.slice(0,Math.max(0,left)),62,444+k*26);left-=s.length+1;});
  if(ST_.n>=ST_.txt.length&&Math.floor(t*2)%2){c.fillStyle=col;c.fillText('▼',890,490);}}
 if(ST_.flash>0){c.fillStyle='rgba(255,255,255,'+ST_.flash.toFixed(2)+')';c.fillRect(0,0,960,540);ST_.flash=Math.max(0,ST_.flash-dt*2);}
 ST_.fade+=(ST_.fadeTo-ST_.fade)*Math.min(1,dt*3.5);
 if(ST_.fade>.01){c.fillStyle='rgba(0,0,0,'+ST_.fade.toFixed(3)+')';c.fillRect(0,0,960,540);}}
$('stoCv').addEventListener('pointerdown',sceneNext);
$('stoSkip').onclick=()=>{ST_.i=ST_.lines.length-1;ST_.n=1e9;sceneNext();};
document.addEventListener('keydown',e=>{if(!ST_.on)return;if(e.code==='Enter'||e.code==='Space'||e.code==='ArrowRight'){e.preventDefault();sceneNext();}});

/* ---- mapa de capítulos y combate ---- */
function openStory(){renderStoryMap();$('storyScr').hidden=false;}
function renderStoryMap(){const n=storyN();let arm=false;
 $('stoMap').innerHTML='<div class="sto-in"><div class="sto-head"><button type="button" class="back" id="stoBack" aria-label="Volver">◀</button><div><h2>Ceniza y la Última Luna</h2><p>Capítulos superados: '+n+' / '+STORY_CH.length+(storyDone()?' · ★ Historia completada: Ceniza desbloqueada':'')+'</p></div><button type="button" class="ghost" id="stoReset" style="margin-left:auto">Reiniciar historia</button></div><div class="sto-lore">'+LORE+'</div><div class="sto-grid" id="stoGrid"></div></div>';
 STORY_CH.forEach((ch,i)=>{const q=SC_CAST[ch.foe.k],fi=Math.max(0,D.findIndex(d=>d.id===q.id)),b=document.createElement('button');
  b.type='button';b.className='sto-card '+(i<n?'done':i===n?'cur':'lock');b.disabled=i>n;
  const cv=document.createElement('canvas');cv.width=110;cv.height=110;const g=cv.getContext('2d');g.translate(55,104);g.scale(1.15,1.15);drawCreature(g,D[fi],skinOf(fi,q.s),.5,false);
  const tt2=document.createElement('b');tt2.textContent=(i+1)+'. '+ch.t;const sub=document.createElement('span');sub.textContent=(i<n?'✔ Superado · ':i===n?'▶ Jugar · ':'🔒 ')+'Rival: '+q.n;
  b.append(cv,tt2,sub);b.onclick=()=>storyPlay(i);$('stoGrid').appendChild(b);});
 $('stoBack').onclick=()=>{$('storyScr').hidden=true;};
 $('stoReset').onclick=e=>{if(!arm){arm=true;e.target.textContent='¿Seguro? Pulsa otra vez';return;}try{localStorage.removeItem('brawl_story_n');localStorage.removeItem('brawl_story_done');}catch(_){}refresh(0,true,false);refresh(1,true,false);renderStoryMap();};}
function storyPlay(i){const ch=STORY_CH[i];sceneStart(ch.intro,ch.stage,()=>storyBattle(i));}
function storyEntry(){if(storyRun||ST_.on||!$('storyScr').hidden)return;openStory();}
function storyBattle(i){const ch=STORY_CH[i],f=ch.foe,q=SC_CAST[f.k],ei=Math.max(0,D.findIndex(d=>d.id===q.id)),hi=D.findIndex(d=>d.id==='ceniza');
 if(hi<0)return;
 const keep=storyRun?storyRun.keep:{mod:Object.assign({},MOD),s0:Object.assign({},sel[0]),s1:Object.assign({},sel[1]),m2:mode2,st:stageSel,mode:mode};
 $('stoRes').hidden=true;mode='story';
 sel[0]={c:hi,s:0};sel[1]={c:ei,s:q.s||0};mode2='cpu';stageSel=ch.stage;
 Object.keys(MOD).forEach(k=>{MOD[k]=!!(ch.mods&&ch.mods[k]);});
 storyRun={i,ch,keep,overT:0,shown:false};storyGo=true;
 try{startGame();}finally{storyGo=false;}
 if(state!=='count'){storyAbort();$('storyScr').hidden=false;return;}
 const e=fighters[1],p=fighters[0];startLives=3;p.stocks=3;e.stocks=f.lives||2;e.lvl=f.lvl;e.powM=f.pow||1;
 if(f.big){e.scale0=e.scale=f.big;e.boss=true;e.wM*=1.8;}if(f.w)e.wM*=f.w;
 ftext(480,70,ch.t,'#ffd24a',22);}
function restoreKeep(k){Object.assign(MOD,k.mod);sel[0]=k.s0;sel[1]=k.s1;mode2=k.m2;stageSel=k.st;mode=k.mode;}
function storyAbort(){if(!storyRun&&!ST_.on)return false;if(ST_.on){ST_.done=null;sceneStop();}
 if(storyRun){restoreKeep(storyRun.keep);storyRun=null;}$('stoRes').hidden=true;return true;}
function storyFinish(){const r=storyRun;storyRun=null;if(r)restoreKeep(r.keep);$('stoRes').hidden=true;toMenu();applyMode();refresh(0,true,false);refresh(1,true,false);openStory();}
function storyTick(dt){const r=storyRun;if(!r||state!=='over')return;r.overT+=dt;if(r.overT>1.9&&!r.shown){r.shown=true;
 if(winner&&winner.p===0){sceneStart(r.ch.outro,r.ch.stage,()=>{if(storyN()<=r.i)storySet(r.i+1);storyFinish();});}
 else{$('stoResT').textContent='Derrota';$('stoResP').textContent='Ceniza cayó... pero la chispa sigue encendida. ¿Lo intentas otra vez?';$('stoRes').hidden=false;}}}
$('stoRetry').onclick=()=>{if(storyRun)storyBattle(storyRun.i);};
$('stoLeave').onclick=()=>storyFinish();
{const _am=applyMode;applyMode=function(){_am();if(mode==='story'){$('go').textContent='📖 Modo Historia';['livesOpt','cpuLevelOpt','mapOpt','vBallOpt','vPtsOpt','bossOpt'].forEach(id=>{if($(id))$(id).hidden=true;});}};}
if(typeof MODE_INFO!=='undefined'){
 MODE_INFO.story={i:'📖',n:'Historia',s:'Ceniza y la Última Luna',d:'Aventura de 8 capítulos con escenas animadas, rivales únicos y un jefe final.',a:'#ffb23d',b:'#7a2a8c'};MH.story='Historia: sigue a Ceniza por 8 capítulos con escenas animadas y combates contra rivales únicos. Al terminar, Ceniza se desbloquea para los demás modos.';
 const ord=['story'].concat(Object.keys(MODE_INFO).filter(k=>k!=='story'));
 $('modeCards').innerHTML=ord.map(k=>{const m=MODE_INFO[k];return '<button type="button" class="mc" role="option" data-md="'+k+'" style="--a:'+m.a+';--b:'+m.b+'"><span class="ic" aria-hidden="true">'+m.i+'</span><b>'+m.n+'</b><em>'+m.s+'</em><p>'+m.d+'</p></button>';}).join('');}
{const row=document.querySelector('#pgHome .hubrow');if(row){const b=document.createElement('button');b.type='button';b.id='hbStory';b.className='hb story';b.innerHTML='<i aria-hidden="true">📖</i><span>Historia</span>';b.onclick=openStory;row.prepend(b);}}

/* ---- personajes personalizados (los crea el Taller) ---- */
const WK_KIND={proj:{n:'Proyectil',d:{speed:540,life:.9,size:10,ang:25}},whip:{n:'Látigo',d:{reach:140,ang:32}},dash:{n:'Embestida',d:{speed:720,dur:.25,ang:32}},slam:{n:'Pisotón',d:{ang:68}},up:{n:'Ascenso',d:{up:740,ang:80}},tele:{n:'Teletransporte',d:{dist:190,ang:50}},spin:{n:'Remolino',d:{ang:40}},breath:{n:'Aliento',d:{count:4}}};
const wkClean=s=>String(s==null?'':s).replace(/[<>&"'`\\]/g,'').trim();
function mkCustom(raw){if(!raw||!SH[raw.art])return null;const cl=(v,a,b,d)=>{v=parseFloat(v);return isFinite(v)?Math.max(a,Math.min(b,v)):d;},col=(v,d)=>/^#[0-9a-f]{6}$/i.test(v||'')?v:d;
 const id=String(raw.id||'').toLowerCase().replace(/[^a-z0-9_]/g,'').slice(0,32);if(id.length<3)return null;
 const kind=WK_KIND[raw.sp&&raw.sp.kind]?raw.sp.kind:'proj',rs=raw.sp||{};
 const sp=Object.assign({kind,name:wkClean(rs.name).slice(0,24)||'Golpe',dmg:cl(rs.dmg,1,60,8),kb:cl(rs.kb,1,12,5),cd:cl(rs.cd,.2,3,.9)},WK_KIND[kind].d);
 const rb=raw.base||{},d={id:'c_'+id,art:raw.art,custom:true,name:wkClean(raw.name).slice(0,20)||'Criatura',type:wkClean(raw.type).slice(0,16)||'Taller',w:cl(raw.w,.5,3,1),spd:cl(raw.spd,.5,1.6,1),jmp:cl(raw.jmp,.6,1.6,1),pow:cl(raw.pow,.5,3,1),sp,base:{c1:col(rb.c1,'#ffa94d'),c2:col(rb.c2,'#fff0c8'),c3:col(rb.c3,'#4a2a7a')},bm:MODN[raw.bm]?raw.bm:'agile',th:(raw.th||[]).filter(k=>TH[k]).slice(0,3),ult:wkClean(raw.ult).slice(0,24)||'Ultra'};
 d.skins=[mkSkin(d.base,null,d.bm)].concat(d.th.map(k=>mkSkin(d.base,TH[k])));
 const t=Object.values(TH).find(x=>x.deco===raw.deco);if(t)Object.assign(d.skins[0],{deco:t.deco,acc:t.acc,glow:!!t.glow});
 return d;}
function addCard(p,i){const d=D[i],b=document.createElement('button'),sp=document.createElement('span');b.className='card';b.type='button';b.title=d.name;b.dataset.i=i;
 b.innerHTML='<canvas width="128" height="152"></canvas>';sp.textContent=d.name;b.appendChild(sp);b.onclick=()=>{sel[p].c=i;refresh(p,false);};$('grid'+p).appendChild(b);}
window.addCustomCharacter=function(raw){const d=mkCustom(raw);if(!d)return false;const at=D.findIndex(x=>x.id===d.id);
 if(at>=0)D[at]=d;else{D.push(d);[0,1].forEach(p=>addCard(p,D.length-1));}
 refresh(0,true,false);refresh(1,true,false);return true;};

/* ---- Taller de personajes (solo admin) ---- */
var wkEditId='',wkLast='',wkTmp=null;
function buildWorkshop(){const menu=$('menu');if(!menu||$('pgWorkshop'))return;
 const arts=Object.keys(SH).filter(k=>typeof SH[k]==='function'),thO='<option value="">—</option>'+Object.keys(TH).map(k=>'<option value="'+k+'">'+TH[k].n+'</option>').join('');
 const decos=[...new Set(Object.values(TH).map(t=>t.deco))],F=(id,l,h)=>'<label>'+l+h.replace('<input','<input id="wk'+id+'"').replace('<select','<select id="wk'+id+'"')+'</label>';
 const num=(id,l,v,a,b,s)=>F(id,l,'<input type="number" value="'+v+'" min="'+a+'" max="'+b+'" step="'+s+'">');
 const d=document.createElement('div');d.className='pg';d.id='pgWorkshop';d.hidden=true;
 d.innerHTML='<div class="top"><button type="button" class="back" data-pg="home" aria-label="Volver al inicio">◀</button><h2>Taller de personajes</h2></div>'+
 '<div class="wk-top"><div class="wk-prev"><canvas id="wkCv" width="200" height="200"></canvas><select id="wkPv"><option value="0">Aspecto original</option><option value="1">Aspecto 1</option><option value="2">Aspecto 2</option><option value="3">Aspecto 3</option></select></div><div class="wk">'+
 F('Name','Nombre','<input maxlength="20" value="Nuevo">')+F('Type','Tipo','<input maxlength="16" value="Taller">')+F('Art','Cuerpo (dibujo base)','<select>'+arts.map(k=>'<option>'+k+'</option>').join('')+'</select>')+
 F('C1','Color principal','<input type="color" value="#ffa94d">')+F('C2','Color claro','<input type="color" value="#fff0c8">')+F('C3','Color oscuro','<input type="color" value="#4a2a7a">')+
 F('Deco','Aura del aspecto original','<select><option value="">Sin aura</option>'+decos.map(k=>'<option>'+k+'</option>').join('')+'</select>')+
 F('Bm','Efecto del aspecto original','<select>'+Object.keys(MODN).map(k=>'<option value="'+k+'">'+MODN[k]+'</option>').join('')+'</select>')+
 F('T1','Aspecto 1','<select>'+thO+'</select>')+F('T2','Aspecto 2','<select>'+thO+'</select>')+F('T3','Aspecto 3','<select>'+thO+'</select>')+'</div></div>'+
 '<h3 class="subh">Estadísticas y poderes</h3><div class="wk">'+num('W','Peso',1,.5,3,.05)+num('Spd','Velocidad',1,.5,1.6,.05)+num('Jmp','Salto',1,.6,1.6,.05)+num('Pow','Fuerza',1,.5,3,.05)+
 F('Kind','Tipo de especial','<select>'+Object.keys(WK_KIND).map(k=>'<option value="'+k+'">'+WK_KIND[k].n+'</option>').join('')+'</select>')+F('SpN','Nombre del especial','<input maxlength="24" value="Golpe lunar">')+
 num('Dmg','Daño del especial',8,1,60,1)+num('Kb','Empuje',5,1,12,.5)+num('Cd','Recarga (s)',.9,.2,3,.05)+F('Ult','Nombre de la ULTRA','<input maxlength="24" value="Ultra">')+'</div>'+
 '<h3 class="subh">Guardar y entregar</h3><div class="wk">'+F('Mail','Correo de la persona','<input type="email" placeholder="jugador@ejemplo.com">')+'</div>'+
 '<div class="opts"><button type="button" class="okbtn" id="wkSave" style="margin:0">Guardar personaje</button><button type="button" class="ghost" id="wkMe">Dármelo a mí</button><button type="button" class="ghost" id="wkUser">Dar a esa persona</button><button type="button" class="ghost" id="wkAll">Dar a TODOS</button><button type="button" class="ghost" id="wkRevUser">Quitar a esa persona</button><button type="button" class="ghost" id="wkRevAll">Quitar a todos</button></div>'+
 '<h3 class="subh">Mis creaciones</h3><div class="opts"><select id="wkList" style="min-width:240px"></select><button type="button" class="ghost" id="wkLoad">Cargar</button><button type="button" class="ghost" id="wkDel">Borrar</button><button type="button" class="ghost" id="wkRef">Actualizar lista</button></div><div id="wkMsg" class="mh"></div>';
 menu.appendChild(d);PAGES.workshop='pgWorkshop';
 const row=document.querySelector('#pgHome .hubrow');if(row){const b=document.createElement('button');b.type='button';b.className='hb';b.id='hbWork';b.hidden=true;b.dataset.pg='workshop';b.innerHTML='<i aria-hidden="true">🧪</i><span>Taller</span>';row.appendChild(b);}
 const api=()=>{if(!window.workshopApi)throw new Error('Taller no disponible: ejecuta taller.sql en Supabase');return window.workshopApi;},msg=(t,e)=>{$('wkMsg').textContent=t;$('wkMsg').className='mh'+(e?' err':'');},
 run=async(fn,okm)=>{msg('Trabajando...');try{const r=await fn();msg(okm||'Hecho.');return r;}catch(e){msg('Error: '+(e.message||e),true);}},
 save=async()=>{const def=wkDef();if(!mkCustom(def))throw new Error('Revisa el nombre y el cuerpo');await api().save(def);wkEditId=def.id;addCustomCharacter(def);return def;},
 refreshList=async()=>{const rows=await api().list();$('wkList').innerHTML=rows.map(r=>'<option value="'+wkClean(r.id)+'">'+wkClean((r.def&&r.def.name)||r.id)+(r.is_global?' (todos)':'')+(r.grants&&r.grants.length?' ['+r.grants.length+' pers.]':'')+'</option>').join('');window.wkRows=rows;};
 $('wkSave').onclick=()=>run(async()=>{await save();await refreshList();},'Guardado. Los admins lo ven siempre.');
 $('wkMe').onclick=()=>run(async()=>{const def=await save();const me=window.currentLogin&&window.currentLogin.email;if(!me)throw new Error('Inicia sesión con una cuenta con correo');await api().grant(def.id,me,false,false);},'Guardado y concedido a tu cuenta.');
 $('wkUser').onclick=()=>run(async()=>{const def=await save(),m=$('wkMail').value.trim();if(!m)throw new Error('Escribe el correo');await api().grant(def.id,m,false,false);await refreshList();},'Concedido a esa persona (le aparece al entrar).');
 $('wkAll').onclick=()=>run(async()=>{const def=await save();await api().grant(def.id,null,true,false);await refreshList();},'Concedido a TODOS los jugadores.');
 $('wkRevUser').onclick=()=>run(async()=>{const id=wkDef().id,m=$('wkMail').value.trim();if(!m)throw new Error('Escribe el correo');await api().grant(id,m,false,true);await refreshList();},'Acceso retirado a esa persona.');
 $('wkRevAll').onclick=()=>run(async()=>{await api().grant(wkDef().id,null,true,true);await refreshList();},'Ya no es global.');
 $('wkRef').onclick=()=>run(refreshList,'Lista actualizada.');
 $('wkLoad').onclick=()=>{const r=(window.wkRows||[]).find(x=>x.id===$('wkList').value);if(r&&r.def){wkFill(Object.assign({},r.def,{id:r.id}));msg('Personaje cargado.');}};
 $('wkDel').onclick=()=>run(async()=>{await api().remove($('wkList').value);await refreshList();},'Borrado (los jugadores lo pierden al recargar).');
 requestAnimationFrame(wkFrame);}
function wkDef(){const v=id=>$('wk'+id).value,f=(id,d)=>{const x=parseFloat(v(id));return isFinite(x)?x:d;};
 const name=wkClean(v('Name')).slice(0,20)||'Criatura',idb=name.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]+/g,'_').replace(/^_+|_+$/g,'');
 let id=wkEditId||idb||'criatura';if(id.length<3)id+='_cr';
 return{id:id.slice(0,32),name,type:wkClean(v('Type')),art:v('Art'),w:f('W',1),spd:f('Spd',1),jmp:f('Jmp',1),pow:f('Pow',1),sp:{kind:v('Kind'),name:wkClean(v('SpN')),dmg:f('Dmg',8),kb:f('Kb',5),cd:f('Cd',.9)},base:{c1:v('C1'),c2:v('C2'),c3:v('C3')},bm:v('Bm'),th:[v('T1'),v('T2'),v('T3')].filter(Boolean),ult:wkClean(v('Ult')),deco:v('Deco')};}
function wkFill(d){const s=(id,x)=>{$('wk'+id).value=x==null?'':x;};s('Name',d.name);s('Type',d.type);s('Art',d.art);s('C1',d.base&&d.base.c1);s('C2',d.base&&d.base.c2);s('C3',d.base&&d.base.c3);s('Deco',d.deco||'');s('Bm',d.bm);
 [0,1,2].forEach(i=>s('T'+(i+1),d.th&&d.th[i]||''));s('W',d.w);s('Spd',d.spd);s('Jmp',d.jmp);s('Pow',d.pow);s('Kind',d.sp&&d.sp.kind);s('SpN',d.sp&&d.sp.name);s('Dmg',d.sp&&d.sp.dmg);s('Kb',d.sp&&d.sp.kb);s('Cd',d.sp&&d.sp.cd);s('Ult',d.ult);wkEditId=d.id;}
function wkFrame(ts){requestAnimationFrame(wkFrame);const pg=$('pgWorkshop');if(!pg||pg.hidden)return;
 const def=wkDef(),k=JSON.stringify(def);if(k!==wkLast){wkLast=k;wkTmp=mkCustom(def);}if(!wkTmp)return;
 const cv=$('wkCv'),c=cv.getContext('2d');c.clearRect(0,0,200,200);const sk=wkTmp.skins[Math.min(+$('wkPv').value,wkTmp.skins.length-1)];
 c.save();c.translate(100,185);c.scale(2.3,2.3);drawCreature(c,wkTmp,sk,ts/1000,false);c.restore();}
buildWorkshop();
setInterval(()=>{const b=$('hbWork');if(b)b.hidden=!window.workshopAdmin;},800);
"""

# ====================================================================
CSS_JOY = r"""
/* ===== joystick y botones táctiles (ESTE4) ===== */
#touch .cl{display:flex;flex-direction:column;align-items:flex-start;gap:10px}
#touch .mini{display:flex;gap:8px}
#touch .mini .tb{width:46px;height:46px;font-size:10px;border-width:1.5px}
#joy{pointer-events:auto;touch-action:none;position:relative;width:150px;height:150px;border-radius:50%;background:radial-gradient(circle,rgba(22,27,38,.35) 0,rgba(22,27,38,.55) 100%);border:2px solid rgba(255,255,255,.35);-webkit-tap-highlight-color:transparent}
#joy::before{content:'';position:absolute;inset:50% auto auto 50%;width:2px;height:70%;transform:translate(-50%,-50%);background:rgba(255,255,255,.12)}
#joy::after{content:'';position:absolute;inset:50% auto auto 50%;height:2px;width:70%;transform:translate(-50%,-50%);background:rgba(255,255,255,.12)}
#joy i{position:absolute;left:50%;top:50%;width:64px;height:64px;margin:-32px 0 0 -32px;border-radius:50%;background:radial-gradient(circle at 35% 30%,rgba(255,255,255,.75),rgba(200,210,235,.45) 55%,rgba(120,135,170,.5));box-shadow:0 3px 10px rgba(0,0,0,.45);transition:transform .08s;pointer-events:none}
#joy.on{border-color:var(--accent)}#joy.on i{transition:none;background:radial-gradient(circle at 35% 30%,#fff,rgba(255,200,110,.85) 60%,rgba(255,150,40,.7))}
#touch .cr{display:block;position:relative;width:236px;height:196px}
#touch .cr .tb{position:absolute}
#touch .cr .b-atk{right:0;bottom:0;width:92px;height:92px;font-size:15px;background:rgba(255,107,94,.5);border-color:#ff9a90}
#touch .cr .b-jump{right:102px;bottom:6px;width:70px;height:70px;font-size:13px}
#touch .cr .b-sp{right:8px;bottom:102px;width:66px;height:66px;font-size:11px}
#touch .cr .b-dg{right:84px;bottom:90px;width:52px;height:52px;font-size:10px}
#touch .cr .b-sh{right:150px;bottom:84px;width:52px;height:52px;font-size:10px}
#touch .cr .b-ult{right:60px;bottom:146px;width:58px;height:50px;border-radius:26px;font-size:11px}
@media(max-width:430px){#joy{width:128px;height:128px}#joy i{width:54px;height:54px;margin:-27px 0 0 -27px}#touch .cr{transform:scale(.85);transform-origin:right bottom}}
"""

HTML_TOUCH = r"""<div id="touch"><div class="cl"><div class="mini"><button type="button" class="tb" data-k="tn">Burla</button><button type="button" class="tb" data-k="st" aria-label="Pegatina">☺</button></div><div id="joy" role="application" aria-label="Joystick: mueve, arriba para saltar, abajo para bajar"><i></i></div></div><div class="cr"><button type="button" class="tb b-sh" data-k="sh">Escudo</button><button type="button" class="tb b-dg" data-k="dg">Esquiva</button><button type="button" class="tb ult b-ult" data-k="ult" id="tult">ULTRA</button><button type="button" class="tb b-sp" data-k="sp">Especial</button><button type="button" class="tb b-jump" data-k="jump">Salto</button><button type="button" class="tb b-atk" data-k="atk">Ataque</button></div></div>"""

JS_JOY = r"""(function(){const J=$('joy'),knob=J.firstChild;let pid=null;const R=()=>J.getBoundingClientRect();
 function set(e){const r=R(),cx=r.left+r.width/2,cy=r.top+r.height/2,max=r.width*.36;let dx=e.clientX-cx,dy=e.clientY-cy;const m=Math.hypot(dx,dy);if(m>max){dx*=max/m;dy*=max/m;}
  knob.style.transform='translate('+dx+'px,'+dy+'px)';const x=dx/max,y=dy/max,u0=touch.u;
  touch.l=x<-.3?1:0;touch.r=x>.3?1:0;touch.u=y<-.55?1:0;touch.d=y>.55?1:0;if(touch.u&&!u0)touch.e.jump=true;}
 function end(){pid=null;touch.l=touch.r=touch.u=touch.d=0;knob.style.transform='';J.classList.remove('on');}
 J.addEventListener('pointerdown',e=>{e.preventDefault();touchOn=true;pid=e.pointerId;try{J.setPointerCapture(pid);}catch(_){}J.classList.add('on');set(e);});
 J.addEventListener('pointermove',e=>{if(e.pointerId===pid)set(e);});
 for(const t of['pointerup','pointercancel','lostpointercapture'])J.addEventListener(t,e=>{if(e.pointerId===pid||t==='lostpointercapture')end();});
 J.addEventListener('contextmenu',e=>e.preventDefault());})();
"""

# ====================================================================
MODULE_JS = r"""
  const loadCustomCharacters = async () => {
    try {
      const { data, error } = await supabase.rpc('get_my_custom_characters')
      if (error) throw error
      for (const def of data || []) window.addCustomCharacter?.(def)
    } catch (error) {
      console.error('No se pudieron cargar los personajes del taller (¿ejecutaste taller.sql?):', error.message)
    }
    try {
      const { data } = await supabase.rpc('taller_is_admin')
      window.workshopAdmin = data === true
    } catch (_) {
      window.workshopAdmin = false
    }
  }

  const workshopCall = async (fn, args) => {
    const { data, error } = await supabase.rpc(fn, args)
    if (error) throw error
    return data
  }
  window.workshopApi = {
    save: (def) => workshopCall('admin_save_custom_character', { p_id: def.id, p_def: def }),
    grant: (id, email, isGlobal, revoke) => workshopCall('admin_grant_custom_character', {
      p_id: id, p_target_email: email, p_global: Boolean(isGlobal), p_revoke: Boolean(revoke)
    }),
    remove: (id) => workshopCall('admin_delete_custom_character', { p_id: id }),
    list: () => workshopCall('admin_list_custom_characters', {})
  }

"""

# ====================================================================
def main():
    ent = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("index_nuevo.html")
    if not ent.exists():
        raise SystemExit("No encuentro %s. Uso: python aplicar_historia.py index_nuevo.html" % ent)
    t = ent.read_text(encoding="utf-8")
    shutil.copyfile(ent, ent.with_name(ent.stem + "_backup2.html"))
    print("Copia de seguridad: %s_backup2.html\n" % ent.stem)

    if "MODO HISTORIA + TALLER" in t:
        print("Este archivo ya tiene el modo historia. No hago nada."); return

    print("== MODO HISTORIA Y TALLER ==")
    t = una(t, "let unlocked=false;try{unlocked=localStorage.getItem('brawl_secret')==='1';}catch(e){}",
            HERO + "let unlocked=false;try{unlocked=localStorage.getItem('brawl_secret')==='1';}catch(e){}", "Protagonista Ceniza")
    t = una(t, "function characterAccessible(d){return d.secret?unlocked:ownedCharacters.has(d.id);}",
            "function characterAccessible(d){if(d.custom)return true;if(d.story)return storyDone();return d.secret?unlocked:ownedCharacters.has(d.id);}",
            "Acceso a Ceniza y personajes del taller")
    t = una(t, "D.slice(BASE_N).forEach(d=>{const fig=document.createElement('figure');",
            "D.slice(BASE_N).filter(d=>d.secret).forEach(d=>{const fig=document.createElement('figure');", "Página de ocultos solo con ocultos")
    t = una(t, "Este personaje está bloqueado. Cómpralo con un sobre en la tienda.",
            "Este personaje está bloqueado: consíguelo en un sobre de la tienda o completando el Modo Historia.", "Mensaje de bloqueado")
    t = una(t, "function startGame(){", "function startGame(){if(mode==='story'&&!storyGo){storyEntry();return;}", "startGame abre la historia")
    t = una(t, "if(!testLevel)window.rewards?.beginMatch(mode);", "if(!testLevel)window.rewards?.beginMatch(mode==='story'?'vs':mode);", "Recompensas del modo historia")
    t = una(t, "function toMenu(){", "function toMenu(){storyAbort();", "toMenu limpia la historia")
    t = una(t, "if(state!=='pause')updateCam(dt);", "if(state!=='pause')updateCam(dt);\n  if(storyRun)storyTick(dt);", "Fin de combate de historia")
    t = rx(t, r"initEditor\(\);\s*requestAnimationFrame\(frame\);",
           lambda m: MAIN_JS + "\ninitEditor();\nrequestAnimationFrame(frame);", "Bloque principal de Historia y Taller")

    print("\n== JOYSTICK Y BOTONES (ESTE4) ==")
    marca = t.find("Interfaz arcade inspirada")
    fin = t.find("</style>", marca if marca >= 0 else 0)
    if fin < 0: fallo("No encontré dónde pegar el CSS del joystick.")
    else:
        t = t[:fin] + CSS_JOY + t[fin:]; ok("CSS del joystick")
    t = rx(t, r'<div id="touch">.*?(?=\s*<div class="gbar">)', lambda m: HTML_TOUCH, "HTML de botones táctiles", re.S)
    t = una(t, "if('ontouchstart' in window||navigator.maxTouchPoints>0){document.body.classList.add('touch');touchOn=true;}",
            JS_JOY + "if('ontouchstart' in window||navigator.maxTouchPoints>0){document.body.classList.add('touch');touchOn=true;}", "Lógica del joystick")
    t = una(t, "jump:!!edge[K.u],atk:!!edge[K.a]", "jump:!!edge[K.u]||(inputPlayer===0&&!!edge.Space),atk:!!edge[K.a]", "Espacio también salta")

    print("\n== SUPABASE (módulo) ==")
    t = rx(t, r"\n\s*async function restoreSession\(\)", lambda m: "\n" + MODULE_JS + "  async function restoreSession()", "API del taller")
    t = rx(t, r"(await loadAdminPanel\(\)\s*\n)(\s*)", lambda m: m.group(1) + m.group(2) + "await loadCustomCharacters()\n" + m.group(2), "Cargar personajes al iniciar sesión")

    saldia = ent.with_name("index_historia.html")
    saldia.write_text(t, encoding="utf-8")
    print("\nListo: " + str(saldia))
    if avisos:
        print("\nATENCIÓN: %d cambio(s) no se aplicaron:" % len(avisos))
        for a in avisos: print("  - " + a)
        print("Mándame estas líneas y te digo cómo arreglarlo.")
    else:
        print("Todo aplicado. Abre index_historia.html.")

if __name__ == "__main__":
    main()