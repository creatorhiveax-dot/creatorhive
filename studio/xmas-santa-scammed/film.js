'use strict';
/* CreatorChahiye Christmas reel "Santa Got Scammed": 24 December, 11:47 PM, Santa reports a crime.
   Dialogue is timed text (LINES) plus synthesised character voices, so there is no voice file.
   render(t) draws the frame for time t (seconds). Stateless, so renders are resumable.
   Variants: film.html (offer end card) and film.html?offer=0 (no offer on the end card). */
const W=1080,H=1920,TAU=Math.PI*2;
const stage=document.getElementById('stage');
const OFFER=new URLSearchParams(location.search).get('offer')!=='0';

/* ---------- helpers ---------- */
const es=x=>(1-Math.cos(Math.PI*C(x)))/2;
const rnd=i=>{let x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const px=v=>v.toFixed(2)+'px', f3=v=>v.toFixed(3), fmt=n=>Math.round(n).toLocaleString('en-US');
function K(t,keys){if(t<=keys[0][0])return keys[0][1];for(let i=1;i<keys.length;i++)if(t<=keys[i][0]){const a=keys[i-1],b=keys[i];return L(a[1],b[1],(b[2]||eio)(P(t,a[0],b[0])))}return keys[keys.length-1][1]}
const pop=(t,t0,d=.35)=>t<t0?0:eb(P(t,t0,t0+d)), fin=(t,t0,d=.3)=>eo(P(t,t0,t0+d));
const box=(x,y,w,h,extra='',inner='')=>`<div class="abs" style="left:${px(x)};top:${px(y)};width:${px(w)};height:${px(h)};${extra}">${inner}</div>`;
const abs=(x,y,inner,extra='')=>`<div class="abs" style="left:${px(x)};top:${px(y)};${extra}">${inner}</div>`;
const put=(svg,x,fy,sc,extra='',cx=260)=>`<div class="abs" style="left:${px(x-cx*sc)};top:${px(fy-880*sc)};width:${(520*sc).toFixed(1)}px;${extra}">${svg}</div>`;
const cam=(inner,cx,cy,z,rot=0)=>`<div class="abs" style="left:0;top:0;width:1080px;height:1920px;transform-origin:0 0;transform:translate(540px,960px) rotate(${rot.toFixed(3)}deg) scale(${z.toFixed(5)}) translate(${px(-cx)},${px(-cy)})">${inner}</div>`;
const settle=lt=>1-eo(P(lt,0,.35));
const TICK=s=>`<svg width="${s}" height="${s}" viewBox="0 0 24 24"><circle cx="12" cy="12" r="12" fill="#2F8CFF"/><path d="M6.5 12.5 L10.4 16.2 L17.6 8.4" stroke="#fff" stroke-width="2.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const HEART=(s,c)=>`<svg width="${s}" height="${s}" viewBox="0 0 24 24"><path d="M12 21 C-2 12 4 2 12 7 C20 2 26 12 12 21Z" fill="${c}"/></svg>`;
const ENV=(s,seal='#E02A25')=>`<svg width="${s}" height="${s*.7}" viewBox="0 0 100 70" style="overflow:visible"><rect x="1" y="1" width="98" height="68" rx="7" fill="#FFF8EC" stroke="#D9C6A8" stroke-width="2"/><path d="M3 5 L50 42 L97 5" stroke="#D9C6A8" stroke-width="3" fill="#FFFDF8"/><circle cx="50" cy="40" r="11" fill="${seal}"/><path d="M50 46 c-9 -6 -5 -12 0 -8 c5 -4 9 2 0 8Z" fill="#FFF8EC"/></svg>`;

/* ---------- timeline: [name, duration] ---------- */
const DUR=[['hook',2.7],['name',1.15],['claus',1.45],['what',1.55],['xmas',2.0],['rocky',3.4],['deal',2.8],['mail',4.2],['look',1.5],['bots',3.7],['over',2.0],['photo',3.2],['nani',2.8],['flood',3.3],['sleigh',2.9],['twist',5.4],['end',4.6]];
const T0={};{let a=0;for(const[n,d]of DUR){T0[n]=a;a+=d}T0.END=a}
const END=T0.END;

/* ---------- dialogue: who, shot, offset, text (*word* = highlighted), seconds per syllable ---------- */
const syl=w=>Math.max(1,(w.toLowerCase().replace(/[^a-z]/g,'').replace(/e$/,'').match(/[aeiouy]+/g)||[1]).length);
const SAY=[
 ['monk','name',.2,'Name?',.26],
 ['santa','claus',.45,'...*Claus.*',.4],
 ['monk','what',.12,'What did they *take?*',.2],
 ['santa','xmas',.45,'*Christmas.*',.45],
 ['santa','rocky',.15,'I hired an *influencer.*',.17],
 ['santa','rocky',1.85,'*Ten million* followers.',.19],
 ['santa','deal',.12,'I paid with the *reindeer.*',.2],
 ['monk','mail',.12,'And the letters?',.19],
 ['elf','mail',2.3,'*Zero,* sir.',.27],
 ['monk','look',.12,'Look at his *followers.*',.17],
 ['monk','bots',.7,"Those aren't children.",.2],
 ['monk','bots',2.2,"They're *bots.*",.3],
 ['santa','over',.2,"It's over. It's 11:52.",.15],
 ['monk','photo',.1,'This is *Nani.*',.17],
 ['santa','photo',1.25,'4,812 followers?!',.13],
 ['monk','photo',2.45,'All *real.*',.27],
 ['nani','nani',.3,'Write to *Santa,* okay?',.21],
 ['santa','sleigh',.55,'*HO HO HO!*',.38],
 ['santa','twist',.12,'How did you know?',.17],
 ['monk','twist',1.3,'I made a list.',.21],
 ['monk','twist',2.45,'Checked it *twice.*',.25],
 ['santa','twist',3.95,"That's *MY* line.",.24]];
const LINES=SAY.map(([s,shot,off,txt,r])=>{let a=T0[shot]+off;const words=txt.split(' ').map(w=>{const em=/\*/.test(w),v=w.replace(/\*/g,'');let n=syl(v);if(/\d/.test(v))n=v.length>3?5:2;const st=a;a+=n*r+(/[.?!]$/.test(v)?.05:0);return{w:v,em,t:st,n,d:n*r}});return{s,shot,words,t0:words[0].t,t1:a}});
/* emphasised phrases of two words keep the highlight on both */
for(const l of LINES){const raw=SAY[LINES.indexOf(l)][3].split(' ');let on=false;raw.forEach((w,i)=>{const n=(w.match(/\*/g)||[]).length;if(on||n)l.words[i].em=true;if(n===1)on=!on})}
const talk=(t,s)=>{for(const l of LINES)if(l.s===s)for(const w of l.words)if(t>=w.t&&t<w.t+w.d){const q=(t-w.t)/w.d*w.n;return .25+.75*Math.abs(Math.sin(q*Math.PI))}return 0};
const said=(shot,k=0)=>LINES.filter(l=>l.shot===shot)[k];
const HMOUTH=(t,s,rest)=>{const k=talk(t,s);return k>.7?'o':k>.35?'grin':k>0?'smile':rest};

/* ---------- cast ---------- */
const FEDORA=`<g><path d="M96 158 Q255 96 414 158 Q430 176 404 182 Q255 138 106 182 Q80 176 96 158Z" fill="#2A211C"/><path d="M150 148 Q150 34 214 34 Q236 34 255 52 Q276 34 300 34 Q360 36 360 148 Q255 116 150 148Z" fill="#3B2E27"/><path d="M150 146 Q255 112 360 146 L360 118 Q255 86 150 118Z" fill="#FF6A00"/><path d="M176 60 Q190 44 214 44" stroke="#6E5A4E" stroke-width="6" fill="none" stroke-linecap="round"/></g>`;
const SANTAHAT=`<g transform="translate(-4 -14)"><path d="M136 158 C146 70 214 4 296 10 C330 14 352 32 362 60 L330 74 C360 96 380 122 384 158Z" fill="#D8261F"/><path d="M280 12 C350 -2 420 40 436 124 L396 132 C384 88 352 64 316 62Z" fill="#B81A1A"/><circle cx="418" cy="142" r="32" fill="#fff"/><rect x="116" y="138" width="288" height="50" rx="25" fill="#fff"/><path d="M140 172 Q260 188 380 172" stroke="#B9C2D4" stroke-width="5" fill="none" opacity=".6"/></g>`;
const BADGE=`<g transform="translate(176 560)"><path d="M0 -34 L10 -12 L34 -10 L16 6 L22 30 L0 17 L-22 30 L-16 6 L-34 -10 L-10 -12Z" fill="#E8B84A" stroke="#8A6212" stroke-width="3"/><circle r="9" fill="#8A6212"/></g>`;
const MK=(t,o)=>monk2({tw:t*3.6,chest:BADGE,headExtra:FEDORA,mouth:talk(t,'monk')>.45?'grin':'smirk',tilt:Math.sin(t*1.3)*1.2+talk(t,'monk')*2.4,bob:-talk(t,'monk')*4,...o});
const SN=(t,o)=>santa({talk:talk(t,'santa'),pom:Math.sin(t*2.2)*5,bob:-talk(t,'santa')*4,...o});
const RK=(t,o)=>human({outfit:'hoodie',hoodie:['#2E2924','#141110'],string:'#E8B84A',skin:['#D9A27A','#B07650'],hair:'quiff',pants:'#1A1816',shades:1,chain:1,...o});
const ELFX=`<path d="M124 236 L52 206 L122 292Z M396 236 L468 206 L398 292Z" fill="#D99C74"/><path d="M130 168 C140 90 200 20 300 -6 C292 30 330 50 372 60 L338 84 C366 108 384 138 390 168 Q260 128 130 168Z" fill="#2F9C63"/><path d="M124 152 Q260 108 396 152 L396 186 Q260 142 124 186Z" fill="#F2493C"/><circle cx="372" cy="62" r="20" fill="#E8B84A"/><circle cx="372" cy="68" r="5" fill="#8A6212"/>`;
const EL=(t,o)=>human({outfit:'hoodie',plain:1,hoodie:['#3DB377','#1E6B45'],skin:['#F0C09A','#CB8F68'],hair:'curly',hairC:['#C8622A','#7E3412'],pants:'#7E1518',shoe:'loafer',headExtra:ELFX,...o});
const SHAWL=`<path d="M124 400 Q260 356 396 400 L420 560 Q330 500 262 600 Q190 500 100 560Z" fill="#F4E7D3"/><path d="M124 400 Q260 356 396 400" stroke="#E2C9A2" stroke-width="8" fill="none"/><path d="M106 536 Q190 482 262 580 Q330 482 414 536" stroke="#D8261F" stroke-width="7" fill="none"/>`;
const NN=(t,o)=>human({outfit:'hoodie',plain:1,hoodie:['#B24A7C','#7A2A55'],skin:['#D39B72','#A86F49'],hair:'bun',hairC:['#E9E6E4','#A8A3A4'],glasses:true,pants:'#5A3450',shoe:'loafer',...o});

/* ---------- light and weather ---------- */
const snow=(t,n,seed,sp,sz,o,w=1080,h=1920)=>{let s='';for(let i=0;i<n;i++){const z=.5+rnd(i+seed)*.9,x=(rnd(i+seed+40)*w+Math.sin(t*(.6+rnd(i+seed+9))+i)*26*z+w)%w,y=((rnd(i+seed+80)*h+t*sp*z)%(h+40))-20,r=sz*z;s+=`<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r.toFixed(1)}" fill="#fff" opacity="${(o*(.45+.55*rnd(i+seed+7))).toFixed(2)}"/>`}
  return `<svg class="abs" style="left:0;top:0" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${s}</svg>`};
const glow=(x,y,r,c,o=1,mode='screen')=>box(x-r,y-r,r*2,r*2,`border-radius:50%;background:radial-gradient(circle,${c},rgba(0,0,0,0) 68%);opacity:${f3(o)};mix-blend-mode:${mode};`);
const flick=t=>1-.12*(Math.sin(t*37)>.86?1:0)-.05*Math.sin(t*11);

/* ---------- set: interview room at the North Pole Police Department ---------- */
const WALL=(()=>{let s='';for(let r=0;r<13;r++)for(let c=0;c<11;c++)s+=`<rect x="${-120+c*124+(r%2)*62}" y="${820+r*50}" width="118" height="44" rx="4" fill="#1F4A4C" opacity="${(.5+.5*rnd(r*13+c)).toFixed(2)}"/>`;return s})();
const XTREE=t=>`<svg viewBox="0 0 220 380" width="100%" style="overflow:visible"><rect x="96" y="318" width="28" height="44" fill="#4A2A18"/><path d="M110 40 L170 150 L140 146 L190 240 L154 236 L206 326 L14 326 L66 236 L30 240 L80 146 L50 150Z" fill="#1E5B40"/><path d="M110 40 L140 146 L154 236 L206 326 L110 326Z" fill="#164733"/>
  <path d="M74 158 Q116 184 148 156 M54 250 Q112 282 166 246" stroke="#0E2E22" stroke-width="4" fill="none"/>${[[86,168],[112,176],[138,164],[70,260],[98,270],[128,268],[154,254],[60,312],[110,316],[164,312]].map(([x,y],i)=>`<circle cx="${x}" cy="${y}" r="8" fill="${['#FF5A4A','#FFC54A','#5AC8FF'][i%3]}" opacity="${Math.sin(t*3+i*1.9)>0?1:.25}"/>`).join('')}
  <path d="M110 10 L118 32 L142 33 L123 47 L130 70 L110 56 L90 70 L97 47 L78 33 L102 32Z" fill="#E8B84A" transform="rotate(24 110 40)"/></svg>`;
const BOARD=`<svg viewBox="0 0 360 420" width="100%"><rect x="4" y="4" width="352" height="412" rx="8" fill="#6E4A30" stroke="#3E2817" stroke-width="10"/><rect x="18" y="18" width="324" height="384" fill="#8C6242"/>
  <g transform="rotate(-6 100 100)"><rect x="50" y="50" width="100" height="116" fill="#F3EADF"/><rect x="58" y="58" width="84" height="80" fill="#24303A"/><circle cx="100" cy="92" r="20" fill="#C08A64"/><rect x="80" y="84" width="40" height="13" rx="5" fill="#0E0C0B"/><path d="M70 138 Q100 108 130 138Z" fill="#14110F"/></g>
  <g transform="rotate(5 260 110)"><rect x="206" y="60" width="106" height="86" fill="#F3EADF"/><text x="259" y="100" text-anchor="middle" font-family="Outfit" font-weight="800" font-size="34" fill="#C9211F">10M</text><text x="259" y="130" text-anchor="middle" font-family="Outfit" font-weight="800" font-size="26" fill="#0A0908">???</text></g>
  <g transform="rotate(-3 110 290)"><rect x="50" y="240" width="122" height="98" fill="#F3EADF"/><path d="M92 312 v-26 q0 -16 20 -16 h18 M98 268 q-12 -10 -8 -22 M106 266 q8 -12 2 -22" stroke="#7A4526" stroke-width="7" fill="none" stroke-linecap="round"/><circle cx="134" cy="272" r="7" fill="#FF3D3D"/></g>
  <g transform="rotate(4 270 290)"><rect x="216" y="244" width="104" height="92" fill="#F7D774"/><text x="268" y="284" text-anchor="middle" font-family="Outfit" font-weight="800" font-size="20" fill="#0A0908">WHO SENT</text><text x="268" y="312" text-anchor="middle" font-family="Outfit" font-weight="800" font-size="20" fill="#0A0908">0 LETTERS?</text></g>
  <path d="M100 56 L260 64 L112 244 L268 248 L100 56" stroke="#FF3D3D" stroke-width="4" fill="none" opacity=".9"/>${[[100,56],[260,64],[112,244],[268,248]].map(([x,y])=>`<circle cx="${x}" cy="${y}" r="8" fill="#FF3D3D"/>`).join('')}</svg>`;
function room(t,o={}){
  let w=box(-300,-300,1680,2520,'background:linear-gradient(180deg,#0B1E24 0%,#143A3E 42%,#0C2226 100%)');
  w+=`<svg class="abs" style="left:-140px;top:0;overflow:visible" width="1360" height="1500" viewBox="-140 0 1360 1500">${WALL}<rect x="-200" y="800" width="1500" height="18" fill="#0C2A2C"/><rect x="-200" y="796" width="1500" height="5" fill="#4E8A86" opacity=".5"/></svg>`;
  // window with snow outside, blinds
  w+=box(40,330,330,420,'background:linear-gradient(180deg,#152A55,#3A5E96);border:14px solid #0A1A1E;overflow:hidden;box-shadow:0 0 90px rgba(90,150,255,.25)',
    `<div class="abs" style="left:150px;top:70px;width:90px;height:90px;border-radius:50%;background:#F3F0DC;box-shadow:0 0 60px rgba(255,250,220,.8)"></div>${snow(t,46,3,120,5,.95,302,392)}${[...Array(11)].map((_,i)=>`<div class="abs" style="left:0;top:${i*38}px;width:100%;height:13px;background:linear-gradient(180deg,#2D5458,#132F33)"></div>`).join('')}`);
  w+=box(400,330,300,104,'background:#0A1A1E;border-radius:14px;border:5px solid #E8B84A;display:flex;flex-direction:column;align-items:center;justify-content:center;font-weight:800;color:#E8B84A;letter-spacing:.06em',`<div style="font-size:33px;line-height:1.05">NORTH POLE</div><div style="font-size:24px;letter-spacing:.2em">POLICE DEPT.</div>`);
  w+=box(730,350,320,374,'transform:rotate(1.5deg);filter:drop-shadow(0 16px 24px rgba(0,0,0,.5))',BOARD);
  w+=box(830,1010,200,346,'filter:brightness(.85)',XTREE(t));
  // moonlight through the blinds
  w+=`<div class="abs" style="left:300px;top:560px;width:760px;height:760px;transform:skewY(16deg);background:repeating-linear-gradient(180deg,rgba(130,180,255,.15) 0 24px,rgba(0,0,0,0) 24px 58px);-webkit-mask-image:radial-gradient(ellipse at 40% 40%,#000 10%,transparent 68%)"></div>`;
  return w}
/* table in front of the characters; y = top edge */
function table(y=1420){return box(-300,y,1680,120,'background:linear-gradient(180deg,#9A6038,#6E3E22);box-shadow:0 -6px 0 #C08452 inset,0 -2px 30px rgba(0,0,0,.4)')+box(-300,y+120,1680,900,'background:linear-gradient(180deg,#3E2113,#150A05)')+box(-300,y+118,1680,12,'background:#2A140A')}
const MUG=t=>`<svg viewBox="0 0 170 170" width="100%" style="overflow:visible"><ellipse cx="74" cy="160" rx="70" ry="9" fill="#000" opacity=".4"/><path d="M120 56 q42 -4 38 34 q-4 34 -44 30" stroke="#F3EADF" stroke-width="14" fill="none"/><path d="M14 34 H126 L120 146 Q118 158 104 158 H36 Q22 158 20 146Z" fill="#FAF7F2"/><ellipse cx="70" cy="34" rx="56" ry="12" fill="#5A2E18"/><text x="70" y="86" text-anchor="middle" font-family="Outfit" font-weight="800" font-size="21" fill="#C9211F">WORLD'S</text><text x="70" y="108" text-anchor="middle" font-family="Outfit" font-weight="800" font-size="21" fill="#C9211F">OKAYEST</text><text x="70" y="130" text-anchor="middle" font-family="Outfit" font-weight="800" font-size="21" fill="#C9211F">SANTA</text>
   ${[0,1,2].map(i=>{const q=((t*.5+i*.33)%1);return `<path d="M${46+i*24} ${26-q*50} q10 -14 0 -28" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" opacity="${(Math.sin(q*Math.PI)*.5).toFixed(2)}"/>`}).join('')}</svg>`;
const COOKIE=`<svg viewBox="0 0 160 70" width="100%"><ellipse cx="80" cy="50" rx="76" ry="17" fill="#DFE6EA"/><ellipse cx="80" cy="46" rx="58" ry="11" fill="#B9C5CC"/><path d="M40 38 Q42 14 78 14 Q92 14 96 24 Q108 22 118 36 Q112 50 78 50 Q42 50 40 38Z" fill="#C98544"/><circle cx="64" cy="28" r="5" fill="#4A2412"/><circle cx="82" cy="36" r="5" fill="#4A2412"/><circle cx="56" cy="40" r="4" fill="#4A2412"/></svg>`;
/* hanging lamp and its cone; drawn above everything in the room */
function lamp(t,o={}){const a=(o.a==null?6:o.a)*Math.sin(t*1.9+.4), k=(o.k==null?1:o.k)*flick(t);
  return `<div class="abs" style="left:540px;top:-260px;transform-origin:0 0;transform:rotate(${a.toFixed(2)}deg)"><div class="abs" style="left:-3px;top:0;width:6px;height:${o.h||470}px;background:#060A0B"></div>
   <div class="abs" style="left:-640px;top:${(o.h||470)+70}px;width:1280px;height:1500px;clip-path:polygon(43% 0,57% 0,100% 100%,0 100%);background:linear-gradient(180deg,rgba(255,196,120,${f3(.5*k)}),rgba(255,160,80,${f3(.13*k)}) 60%,rgba(255,150,70,0));mix-blend-mode:screen;filter:blur(10px)"></div>
   <svg class="abs" style="left:-120px;top:${(o.h||470)-20}px" width="240" height="130" viewBox="0 0 240 130"><ellipse cx="120" cy="104" rx="60" ry="16" fill="#FFF3D0"/><path d="M96 0 H144 L150 26 Q222 44 234 104 Q120 78 6 104 Q18 44 90 26Z" fill="#1C2A2C"/><path d="M150 28 Q214 46 228 98" stroke="#6E9A98" stroke-width="5" fill="none" opacity=".7"/></svg></div>`+glow(540+Math.sin(a*Math.PI/180)*-300,330,340,'rgba(255,200,130,.75)',k*.8)}
const dim=(o)=>box(-300,-300,1680,2520,`background:rgba(3,8,14,${o})`);

/* ---------- shots ---------- */
function santaDesk(t,o){const sc=1.18,fy=1800;return put(SN(t,{blanket:1,la:SL_TABLE,ra:SR_TABLE,...o}),540,fy,sc,'filter:drop-shadow(0 0 26px rgba(255,170,90,.25))')+table(1440)+box(150,1330,170,170,'',MUG(t))+box(770,1424,190,84,'',COOKIE)+deskArms(fy,sc)}
function deskArms(fy,sc){return `<div class="abs" style="left:-400px;top:0;width:1880px;height:2400px;clip-path:inset(1442px 0 0 0)">${put(santa({only:'arms',la:SL_TABLE,ra:SR_TABLE}),940,fy,sc)}</div>`}
function shHook(t,lt,d){
  const slam=eo(P(lt,-.05,.22)), sh=(1-P(lt,.1,.5))*10*Math.sin(t*70);
  let w=room(t)+santaDesk(t,{brow:'worry',look:[Math.sin(t*1.1)*3,3],lid:.28+blink(t,[1.5]),tilt:Math.sin(t*22)*.5,bob:Math.sin(t*24)*1.6})+lamp(t,{h:380});
  let s=cam(w,540,1000+sh*.4,K(lt,[[0,1.0],[d,1.09,es]]));
  s+=box(0,0,1080,900,'background:linear-gradient(180deg,rgba(2,8,12,.9) 40%,rgba(2,8,12,0))');
  s+=abs(540,268,`<div class="pill" style="font-size:40px;padding:10px 30px 13px;letter-spacing:.04em;font-weight:800;color:#FFB27A">24 DEC · 11:47 PM</div>`,'transform:translateX(-50%)');
  s+=abs(540,360,`<div class="hl" style="text-align:center;font-size:158px;line-height:.94;letter-spacing:-.05em;color:#FAF7F2">SANTA GOT<br><span style="color:#FF6A00;font-size:178px">SCAMMED.</span></div>`,`transform:translate(-50%,0) translateX(${px(sh)}) rotate(-3deg) scale(${f3(L(1.18,1,slam))})`);
  return s}
const monkDesk=(t,o={})=>put(MK(t,o),540,1840,1.3,'filter:drop-shadow(0 0 26px rgba(255,170,90,.22))',255)+table(1440);
function shName(t,lt,d){return cam(room(t)+monkDesk(t)+lamp(t,{h:330}),540,960,1.02+.03*lt/d+settle(lt)*.05)}
function shClaus(t,lt,d){const sp=t>said('claus').t0;
  return cam(room(t)+santaDesk(t,{brow:'worry',look:sp?[0,2]:[Math.sin(lt*9)*7,2],lid:.2,tilt:sp?3:-2})+lamp(t,{h:300}),540,1010,1.24+.05*lt/d+settle(lt)*.05)}
function shWhat(t,lt,d){const k=eio(P(lt,.05,.5));
  return cam(room(t)+monkDesk(t,{ra:LJ(CROSS_R,PUSH_R,k),tilt:4*k})+lamp(t,{h:300}),540,930,1.2+.08*lt/d+settle(lt)*.05)}
function shXmas(t,lt,d){const l=said('xmas').t0,b=t>l;
  let w=room(t)+dim(b?.35:0)+santaDesk(t,{brow:'worry',look:[0,b?-2:3],lid:b?.05:.3,tear:P(lt,.1,1.7),headDy:0})+lamp(t,{h:300,k:b?.75+.25*(Math.sin(t*60)>0):1});
  return cam(w,540,K(lt,[[0,1000],[d,970]]),K(lt,[[0,1.5],[.45,1.56],[.62,2.0,eo],[d,2.12]]),Math.sin(t*50)*.5*(b?1-P(t,l,l+.4):0))+box(0,0,1080,1920,`background:radial-gradient(ellipse at 50% 45%,rgba(0,0,0,0) 40%,rgba(0,0,0,.75));opacity:${b?1:.4}`)}

/* flashback: snowy North Pole night */
function pole(t,o={}){let w=box(-300,-300,1680,2520,'background:linear-gradient(180deg,#070B2A 0%,#1B2A6E 45%,#5A62B8 72%,#B9A8E0 100%)');
  for(let i=0;i<50;i++)w+=box(rnd(i)*1080,rnd(i+60)*900,4,4,`border-radius:50%;background:#fff;opacity:${f3(.3+.7*Math.abs(Math.sin(t*1.5+i)))}`);
  // aurora
  w+=`<svg class="abs" style="left:-100px;top:0;mix-blend-mode:screen;filter:blur(26px)" width="1280" height="900" viewBox="0 0 1280 900">${[0,1].map(j=>{let p='';for(let x=0;x<=1280;x+=80)p+=`${x?'L':'M'}${x} ${300+j*130+Math.sin(x*.006+t*.7+j*2)*90}`;return `<path d="${p}" stroke="${j?'#7A5CFF':'#3DF0B0'}" stroke-width="${j?90:130}" fill="none" opacity="${j?.35:.4}"/>`}).join('')}</svg>`;
  w+=`<svg class="abs" style="left:-140px;top:900px;overflow:visible" width="1360" height="1100" viewBox="-140 0 1360 1100"><path d="M-140 260 Q80 120 300 220 T720 180 T1220 240 V1100 H-140Z" fill="#8C95D8"/><path d="M-140 380 Q200 260 520 340 T1220 340 V1100 H-140Z" fill="#C9CEF2"/><path d="M-140 560 Q240 460 620 530 T1220 520 V1100 H-140Z" fill="#EEF1FF"/>
   ${o.noHut?'':`<g transform="translate(70 90)"><path d="M20 130 L150 30 L280 130 V270 H20Z" fill="#7A2A20"/><path d="M-6 146 L150 18 L306 146" stroke="#fff" stroke-width="34" fill="none" stroke-linecap="round" stroke-linejoin="round"/><rect x="118" y="180" width="64" height="92" rx="30" fill="#3A140E"/><rect x="50" y="170" width="46" height="46" fill="#FFD27A"/><rect x="204" y="170" width="46" height="46" fill="#FFD27A"/><rect x="210" y="10" width="34" height="70" fill="#5A2018"/></g>`}
   ${[[900,230,1],[1010,270,1.25],[800,280,.8]].map(([x,y,s])=>`<g transform="translate(${x} ${y}) scale(${s})"><path d="M0 -190 L60 -80 H34 L80 10 H-80 L-34 -80 H-60Z" fill="#28407E"/><path d="M0 -190 L26 -140 Q0 -120 -26 -140Z M-34 -80 Q0 -56 34 -80 L52 -46 Q0 -26 -52 -46Z" fill="#fff" opacity=".9"/></g>`).join('')}</svg>`+box(-300,1950,1680,400,'background:#EEF1FF');
  return w}
const memo=inner=>`<div class="abs" style="inset:0;filter:saturate(1.08)">${inner}</div>`;
function shRocky(t,lt,d){
  const n0=said('rocky',1).t0, c=eo(P(t,n0,n0+.8)), q=pop(t,n0,.4);
  let w=pole(t);
  w+=box(150,560,780,780,'border-radius:50%;border:34px solid #FFF6E8;box-shadow:0 0 110px rgba(255,236,205,.95),inset 0 0 90px rgba(255,236,205,.65)');
  w+=put(RK(t,{arms:'custom',la:[[150,404],[96,500],[150,600]],ra:[[372,404],[446,380],[470,300]],rprop:'phone',phoneGlow:1,mouth:t>n0?'grin':'smirk',brow:'up',tilt:Math.sin(t*3)*3,sway:Math.sin(t*3)*4,bob:-Math.abs(Math.sin(t*4.2))*8}),540,1760,1.2);
  w+=snow(t,60,11,210,6,.9);
  if(t>=n0-.05){w+=abs(540,330,`<div style="background:#FAF7F2;border-radius:44px;padding:20px 52px 28px;text-align:center;box-shadow:0 24px 60px rgba(0,0,0,.45);white-space:nowrap"><div style="display:flex;align-items:center;justify-content:center;gap:14px;font-weight:800;font-size:46px;color:#0A0908">Rocky ${TICK(46)}</div><div style="font-weight:800;font-size:138px;line-height:1.02;letter-spacing:-.05em;color:#FF6A00">${fmt(1e7*c)}</div></div>`,`transform:translateX(-50%) scale(${f3(L(.5,1,q))}) rotate(-2deg);opacity:${q>0?1:0}`);
    for(let i=0;i<16;i++){const a=P(t,n0+i*.05,n0+1.5+i*.05);if(a>0&&a<1)w+=abs(100+rnd(i)*860,1250-a*760,HEART(50+rnd(i+3)*50,i%2?'#FF6A00':'#FF3D6E'),`opacity:${f3(Math.sin(a*Math.PI))}`)}}
  return memo(cam(w,540,1010,1.02+.07*es(lt/d)+settle(lt)*.05))}
function shDeal(t,lt,d){
  const x=K(lt,[[0,430],[d,760,x=>x]]), ph=lt*TAU*1.25;
  let w=pole(t);
  w+=put(SN(t,{brow:'worry',look:[9,2],la:SL_IDLE,ra:LJ(SR_IDLE,[[394,476],[470,440],[500,330]],eo(P(lt,.5,1))).map((p,i)=>i===2?[p[0]+Math.sin(t*9)*14*P(lt,.7,1),p[1]]:p),tilt:3,lid:.2,tear:P(lt,1.2,2.4)}),250,1640,.86);
  w+=box(x-250,1650-470,440,460,'',reindeer({phase:ph,amp:1,sad:1,back:lt>.9&&lt<2.5}));
  w+=`<svg class="abs" style="left:0;top:0" width="1080" height="1920"><path d="M${x+70} 1385 Q${x+130} 1500 ${x+200} ${1450-Math.abs(Math.sin(ph))*5}" stroke="#E8B84A" stroke-width="9" fill="none"/></svg>`;
  w+=put(RK(t,{arms:'custom',la:[[150,404],[112,510],[74,610]],ra:[[370,404],[392,520],[374,620]],rprop:null,lhand:true,walk:{phase:ph,amp:1},mouth:'smirk',bob:-Math.abs(Math.sin(ph))*6}),x+345,1660,.78);
  w+=snow(t,60,31,210,6,.9);
  return memo(cam(w,K(lt,[[0,560],[d,600]]),1130,1.04+settle(lt)*.05))}

/* mail room at the North Pole */
function mailroom(t,cnt,o={}){
  let w=box(-300,-300,1680,2520,'background:linear-gradient(180deg,#4A1C16,#8A3A24 60%,#6A2A1A)');
  w+=`<svg class="abs" style="left:-140px;top:0" width="1360" height="1700" viewBox="-140 0 1360 1700">${[...Array(9)].map((_,i)=>`<rect x="${-140+i*156}" y="0" width="150" height="1500" fill="#fff" opacity="${i%2?.02:.05}"/>`).join('')}
   ${[0,1,2].map(r=>[0,1,2,3,4,5].map(c=>`<rect x="${40+c*170}" y="${760+r*130}" width="150" height="112" rx="8" fill="#3E1610" stroke="#A9603C" stroke-width="7"/>`).join('')).join('')}
   <path d="M-140 690 Q20 780 180 690 T500 690 T820 690 T1220 690" stroke="#1F6B47" stroke-width="26" fill="none"/>${[...Array(16)].map((_,i)=>{const x=-100+i*82;return `<circle cx="${x}" cy="${716+Math.sin((x+140)/320*TAU+1.6)*-26}" r="14" fill="${['#FFC54A','#FF6A5A','#7AD8FF'][i%3]}" opacity="${Math.sin(t*4+i*2)>-.2?1:.35}"/>`}).join('')}</svg>`;
  w+=box(140,300,800,270,`border-radius:34px;background:#150705;border:10px solid #E8B84A;box-shadow:0 0 70px rgba(255,180,80,${o.hot?.7:.2});text-align:center;padding-top:20px`,`<div style="font-weight:800;font-size:44px;letter-spacing:.14em;color:#E8B84A">LETTERS TO SANTA</div><div style="font-weight:800;font-size:168px;line-height:1;letter-spacing:-.03em;color:${o.hot?'#FFD27A':'#FF4A3D'};text-shadow:0 0 40px ${o.hot?'rgba(255,190,90,.7)':'rgba(255,60,50,.5)'}">${fmt(cnt)}</div>`);
  w+=box(-300,1500,1680,700,'background:linear-gradient(180deg,#5A2C18,#2A120A)')+box(-300,1492,1680,14,'background:#9A5A34');
  return w}
const MAILBOX=(open,back)=>`<svg viewBox="0 0 400 620" width="100%" style="overflow:visible"><ellipse cx="200" cy="606" rx="180" ry="16" fill="#000" opacity=".45"/><rect x="172" y="360" width="56" height="244" fill="#6A3A20"/><path d="M40 370 V190 Q40 70 200 70 Q360 70 360 190 V370Z" fill="#C9211F"/><path d="M200 70 Q360 70 360 190 V370 H300 V190 Q300 90 200 70Z" fill="#8E1216"/><path d="M74 360 V196 Q74 106 200 106 Q326 106 326 196 V360Z" fill="#1A0605"/>
   ${open<.98?`<g transform="translate(0 ${360}) scale(1 ${Math.max(.02,Math.cos(open*Math.PI/2)).toFixed(3)}) translate(0 -360)"><path d="M74 360 V196 Q74 106 200 106 Q326 106 326 196 V360Z" fill="#E23A30"/><rect x="170" y="170" width="60" height="16" rx="8" fill="#FFD27A"/><text x="200" y="270" text-anchor="middle" font-family="Outfit" font-weight="800" font-size="52" fill="#FFF4E0">MAIL</text></g>`:''}
   ${open>.3?`<path d="M74 360 L50 ${L(360,440,open)} H350 L326 360Z" fill="#E23A30"/><path d="M50 ${L(360,440,open)} H350" stroke="#8E1216" stroke-width="8"/>`:''}<path d="M362 260 V150 h50 v44 h-34" fill="#FFC54A" stroke="#FFC54A" stroke-width="10" stroke-linejoin="round" transform="rotate(${back?0:82} 362 262)"/></svg>`;
function shMail(t,lt,d){
  const op=eo(P(lt,.95,1.25)), z=said('mail',1).t0, m=P(lt,1.35,3.4), mx=L(620,1000,m)+Math.sin(lt*6)*60, my=L(1090,640,m)+Math.sin(lt*9)*44, fl=Math.abs(Math.sin(t*26));
  const look=[C((mx-430)/40,-10,10),C((my-1000)/40,-10,8)];
  let w=mailroom(t,0)+box(480,900,460,713,'',MAILBOX(op,false));
  w+=put(EL(t,{arms:'custom',la:[[150,404],[128,520],[146,620]],ra:LJ([[370,404],[392,520],[374,620]],[[370,404],[450,440],[520,430]],eo(P(lt,.6,.95))*(1-eo(P(t,z-.5,z-.1)))),rprop:null,look:t>z-.15?[0,0]:look,brow:'worry',lid:blink(t,[T0.mail+2.0,T0.mail+3.6]),mouth:HMOUTH(t,'elf','flat'),tilt:t>z?-3:2,headDy:talk(t,'elf')*-4}),300,1650,.86);
  if(m>0)w+=abs(mx-40,my-30,`<svg width="140" height="107" viewBox="0 0 84 64" style="overflow:visible"><g transform="translate(42 32)"><path d="M0 0 Q-30 -30 -38 0 Q-30 20 0 4Z" fill="#D9CDB8" transform="scale(${f3(.35+.65*fl)} 1)"/><path d="M0 0 Q30 -30 38 0 Q30 20 0 4Z" fill="#F0E6D4" transform="scale(${f3(.35+.65*fl)} 1)"/><ellipse rx="5" ry="15" fill="#7A6A54"/></g></svg>`);
  w+=glow(560,1200,620,'rgba(255,170,90,.35)',.9);
  return cam(w,K(lt,[[0,540],[d,500]]),K(lt,[[0,960],[d,1000]]),K(lt,[[0,1.0],[2.1,1.04],[2.5,1.1,eo],[d,1.14]])+settle(lt)*.05)}
function shLook(t,lt,d){const k=eio(P(lt,.1,.45));
  let w=room(t)+monkDesk(t,{ra:LJ(CROSS_R,[[316,404],[420,470],[386,380]],k),tilt:-2});
  const y=L(1500,980,k);
  w+=box(655,y+20,190,370,`transform:rotate(${f3(L(30,9,k))}deg);border-radius:30px;background:#141110;border:9px solid #3A3431;box-shadow:0 0 90px rgba(160,200,255,.75)`,`<div class="abs" style="inset:8px;border-radius:18px;background:linear-gradient(180deg,#EAF2FF,#A9C6F2)"></div>`)+glow(700,y+180,420,'rgba(150,190,255,.55)',k)+lamp(t,{h:300});
  return cam(w,570,980,1.12+.1*lt/d+settle(lt)*.05)}
const FACE=['👦','👧'];
function shBots(t,lt,d){
  const z=said('bots',1).words[1].t, tr=P(t,z-.02,z+.25), gl=t>z-.05&&t<z+.35, sc=(K(lt,[[0,0],[.9,700,eo],[d,1500]]))%(134*4);
  const names=['user_83721','user_83722','user_83723','user_83724'];
  const row=i=>{const n=83721+i, on=tr*14>i%9;return `<div style="display:flex;align-items:center;gap:24px;height:134px;padding:0 34px;border-bottom:2px solid ${on?'#4A1512':'#EFE6DA'};background:${on?'#1E0A0A':'#FAF7F2'}"><div style="width:92px;height:92px;flex:none;border-radius:50%;background:${on?'#3A0E0C':'#C9C2BA'};display:flex;align-items:center;justify-content:center;overflow:hidden">${on?`<svg width="66" height="66" viewBox="0 0 40 40"><path d="M20 3 V9" stroke="#FF6A5A" stroke-width="3"/><circle cx="20" cy="4" r="3" fill="#FF3D3D"/><rect x="6" y="9" width="28" height="22" rx="5" fill="#8A8F98"/><circle cx="14" cy="19" r="4.5" fill="#FF2A2A"/><circle cx="26" cy="19" r="4.5" fill="#FF2A2A"/><path d="M13 27 H27" stroke="#2A2D33" stroke-width="3" stroke-dasharray="3 2"/></svg>`:`<svg width="56" height="56" viewBox="0 0 40 40"><circle cx="20" cy="14" r="8" fill="#F3EEE8"/><path d="M5 38 C6 26 34 26 35 38Z" fill="#F3EEE8"/></svg>`}</div>
     <div style="flex:1"><div style="font-weight:800;font-size:42px;letter-spacing:-.02em;color:${on?'#FF6A5A':'#0A0908'}">user_${n}</div><div style="font-weight:600;font-size:30px;color:${on?'#B0605A':'#A49A91'}">0 posts · joined yesterday</div></div></div>`};
  const rows=[...Array(16)].map((_,i)=>row(i)).join('');
  let w=box(-300,-300,1680,2520,`background:radial-gradient(ellipse at 50% 45%,${tr>0?'#4A0E0C':'#1A3A4A'},#030608)`);
  w+=box(120,230,840,1500,`border-radius:110px;background:#141110;border:24px solid #2A2523;box-shadow:0 50px 120px rgba(0,0,0,.7),0 0 140px ${tr>0?'rgba(255,50,40,.55)':'rgba(140,190,255,.3)'};overflow:hidden`,`<div class="abs" style="inset:14px;border-radius:80px;overflow:hidden;background:#FAF7F2"><div class="abs" style="left:0;right:0;top:230px"><div style="transform:translateY(${px(-sc)})">${rows}</div></div>
     <div class="abs" style="left:0;right:0;top:0;height:230px;background:#FAF7F2;border-bottom:3px solid #E4D9CB;padding:92px 40px 0"><div style="display:flex;align-items:center;gap:14px;font-weight:800;font-size:54px;letter-spacing:-.03em;color:#0A0908">Rocky ${TICK(48)}</div><div style="font-weight:700;font-size:36px;color:#8A7F76">10,000,000 followers</div></div></div><div class="abs" style="left:290px;top:34px;width:200px;height:44px;border-radius:30px;background:#141110"></div>`);
  if(gl)w=`<div class="abs" style="inset:0;transform:translateX(${px(Math.sin(t*140)*26)});filter:hue-rotate(${Math.round(Math.sin(t*90)*30)}deg) contrast(1.3)">${w}</div>`+[0,1,2,3].map(i=>box(0,(rnd(Math.floor(t*30)+i)*1900),1080,20+rnd(i+Math.floor(t*30))*60,'background:rgba(255,60,50,.4);mix-blend-mode:screen')).join('');
  return cam(w,540,1000,K(lt,[[0,1.0],[z-(t-lt)-.02,1.1],[z-(t-lt)+.12,1.26,eo],[d,1.3]])+settle(lt)*.04,tr>0?-2:0)}
function shOver(t,lt,d){const k=eio(P(lt,.95,1.25));
  let w=room(t)+put(SN(t,{blanket:1,la:SL_TABLE,ra:SR_TABLE,brow:'worry',lid:L(.45,1,P(lt,.8,1)),look:[0,6],tilt:0,headDy:k*140}),540,1800,1.18)+table(1440)+box(150,1330+Math.sin(P(lt,1.2,1.5)*Math.PI)*-34,170,170,`transform:rotate(${f3(Math.sin(P(lt,1.2,1.6)*TAU)*8)}deg)`,MUG(t))+box(770,1424+Math.sin(P(lt,1.2,1.45)*Math.PI)*-40,190,84,'',COOKIE);
  w+=deskArms(1800,1.18)+lamp(t,{h:300,k:.8});
  // wall clock insert
  w+=box(420,470,240,240,'border-radius:50%;background:#FAF7F2;border:16px solid #1C1916;box-shadow:0 20px 50px rgba(0,0,0,.6)',`<svg viewBox="0 0 100 100" width="100%">${[...Array(12)].map((_,i)=>`<path d="M50 8 V16" stroke="#1C1916" stroke-width="${i%3?2:4}" transform="rotate(${i*30} 50 50)"/>`).join('')}<path d="M50 50 V26" stroke="#1C1916" stroke-width="6" stroke-linecap="round" transform="rotate(${-4} 50 50)"/><path d="M50 50 V14" stroke="#C9211F" stroke-width="4" stroke-linecap="round" transform="rotate(${-48+Math.floor(lt*2)*1} 50 50)"/><circle cx="50" cy="50" r="5" fill="#1C1916"/></svg>`);
  const sh=(1-P(lt,1.22,1.6))*(lt>1.22?1:0)*14;
  return cam(w,540,1000+Math.sin(t*70)*sh,1.1+.04*lt/d+settle(lt)*.05)}
function polaroid(t,rot,x,y,s){return box(x,y,560,680,`transform:rotate(${f3(rot)}deg) scale(${f3(s)});background:#FBF7EF;box-shadow:0 40px 80px rgba(0,0,0,.6);border-radius:8px`,
  `<div class="abs" style="left:36px;top:36px;width:488px;height:470px;overflow:hidden;background:linear-gradient(180deg,#FFC98A,#E8875A)"><div class="abs" style="left:-6px;top:40px;width:500px">${NN(t,{arms:'idle',mouth:'smile',lid:.12,look:[0,0]})}</div></div><div class="abs" style="left:0;right:0;top:528px;text-align:center;font-weight:800;font-size:58px;letter-spacing:-.03em;color:#0A0908;line-height:1.05">Nani</div><div class="abs" style="left:0;right:0;top:594px;text-align:center;font-weight:700;font-size:36px;color:#8A5A3A">4,812 followers</div>`)}
function shPhoto(t,lt,d){
  const k=eo(P(lt,.0,.5)), ok=pop(t,said('photo',2).words[1].t,.3);
  let w=box(-300,-300,1680,2520,'background:repeating-linear-gradient(90deg,#7A4526 0 176px,#6E3D21 176px 180px,#824B2B 180px 390px,#6A3A20 390px 394px)');
  w+=box(-300,-300,1680,2520,'background:radial-gradient(ellipse 60% 46% at 50% 46%,rgba(255,205,130,.42),rgba(8,4,2,.82))');
  w+=box(40,1240,300,300,'transform:rotate(-18deg)',`<svg viewBox="0 0 100 100" width="100%"><circle cx="52" cy="54" r="40" fill="#000" opacity=".35"/><circle cx="50" cy="50" r="40" fill="#FAF7F2"/><circle cx="50" cy="50" r="32" fill="#5A2E18"/><path d="M34 40 Q50 28 66 40" stroke="#9A5A34" stroke-width="4" fill="none"/></svg>`);
  w+=polaroid(t,L(38,-5,k),260,L(1900,440,k),1);
  // monk's hand pushing the photo
  const h=1-eio(P(lt,.6,1.0));
  if(h>0)w+=`<svg class="abs" style="left:0;top:${px(L(1900,440,k)+620+(1-h)*700)}" width="1080" height="1000"><path d="M640 60 L820 900" stroke="#2A2622" stroke-width="150" stroke-linecap="round"/><circle cx="632" cy="40" r="66" fill="#B4642F"/><path d="M590 0 V-40 M625 -12 V-60 M662 -8 V-48" stroke="#B4642F" stroke-width="30" stroke-linecap="round"/></svg>`;
  if(ok>0)w+=abs(620,700,`<div style="border:14px solid #1F9E5A;color:#1F9E5A;border-radius:24px;padding:4px 34px 12px;font-weight:800;font-size:104px;letter-spacing:-.02em;background:rgba(255,255,255,.75)">REAL</div>`,`transform:rotate(-14deg) scale(${f3(L(2.2,1,C(ok,0,1.1)))})`);
  return cam(w,540,900,1.0+.08*es(lt/d)+settle(lt)*.05,1.2*Math.sin(lt*.8))}
function shNani(t,lt,d){
  let w=box(-300,-300,1680,2520,'background:linear-gradient(180deg,#7A3226,#C46A3C 70%,#8A4426)');
  w+=box(110,330,300,380,'background:linear-gradient(180deg,#14214E,#33488E);border:16px solid #F3E3CF;border-radius:10px;overflow:hidden',snow(t,40,5,130,5,.95,268,348)+`<div class="abs" style="left:126px;top:0;width:12px;height:100%;background:#F3E3CF"></div><div class="abs" style="top:170px;left:0;height:12px;width:100%;background:#F3E3CF"></div>`);
  w+=box(760,760,330,570,'filter:drop-shadow(0 0 40px rgba(255,190,90,.5))',XTREE(t));
  w+=`<svg class="abs" style="left:0;top:250px" width="1080" height="200"><path d="M-20 20 Q270 150 540 40 T1100 30" stroke="#3A1810" stroke-width="5" fill="none"/>${[...Array(13)].map((_,i)=>{const x=20+i*86,y=52+Math.sin(x/540*Math.PI)*46*(x<540?1:-.4);return `<circle cx="${x}" cy="${y+12}" r="13" fill="${['#FFC54A','#FF6A5A','#7AD8FF','#7AE8A0'][i%4]}" opacity="${Math.sin(t*4+i*1.7)>-.1?1:.4}"/>`}).join('')}</svg>`;
  // armchair
  w+=box(160,900,760,860,'border-radius:180px 180px 60px 60px;background:linear-gradient(180deg,#2F7A6A,#174A40)')+box(90,1230,200,480,'border-radius:90px 90px 40px 40px;background:#246456')+box(790,1230,200,480,'border-radius:90px 90px 40px 40px;background:#1B5348');
  const kn=Math.sin(t*13);
  w+=put(NN(t,{arms:'custom',la:[[148,404],[104,530],[208,566+kn*7]],ra:[[372,404],[416,530],[312,566-kn*7]],rprop:null,look:[0,0],mouth:HMOUTH(t,'nani','smile'),lid:.08+blink(t,[T0.nani+2.1]),tilt:Math.sin(t*2)*2.4,bob:-talk(t,'nani')*5,brow:'up'}),540,1850,1.12);
  w+=`<svg class="abs" style="left:300px;top:1330px;overflow:visible" width="480" height="420" viewBox="0 0 480 420"><path d="M130 120 Q240 170 350 120 L366 330 Q240 372 114 330Z" fill="#E23A30"/>${[0,1,2].map(i=>`<path d="M${122-i*3} ${180+i*54} Q240 ${222+i*54} ${358+i*3} ${180+i*54}" stroke="#FFF4E0" stroke-width="13" fill="none" stroke-dasharray="16 12"/>`).join('')}<path d="M96 ${60+kn*12} L276 ${168-kn*6} M384 ${60-kn*12} L204 ${168+kn*6}" stroke="#F3E3CF" stroke-width="11" stroke-linecap="round"/></svg>`;
  for(let i=0;i<12;i++){const q=((t*.55+rnd(i))%1);w+=abs(80+rnd(i+8)*880,1240-q*800,HEART(44+rnd(i+2)*34,i%3?'#FF6A00':'#FF3D6E'),`opacity:${f3(Math.sin(q*Math.PI)*P(lt,.5,1.2))}`)}
  w+=abs(80,770,`<div style="display:inline-flex;align-items:center;gap:12px;background:#FF3D3D;color:#fff;border-radius:18px;padding:8px 24px 11px;font-weight:800;font-size:38px">● LIVE</div>`,`opacity:${Math.sin(t*6)>-.6?1:.7}`);
  w+=glow(540,900,900,'rgba(255,190,110,.4)',.9);
  return cam(w,540,1010,1.02+.08*es(lt/d)+settle(lt)*.05)}
/* the flood: letter i lands at (x,y) at time tl; the pile rises */
const FL=[...Array(210)].map((_,i)=>{const q=i/210;return{tl:.55+2.2*Math.pow(q,.72),x:-40+rnd(i+300)*1160,y:1650-q*620+rnd(i+500)*70,r:(rnd(i+700)-.5)*80,s:130+rnd(i+900)*90,x0:640+(rnd(i+110)-.5)*160,c:['#E02A25','#FF6A00','#1F9E5A'][i%3]}});
function shFlood(t,lt,d){
  const c=Math.round(lt*30)/30, cnt=lt<.35?0:Math.min(4812,4812*Math.pow(P(c,.35,2.5),1.5)), rise=eio(P(lt,.7,2.7));
  const sh=P(lt,.3,.5)*(1-P(lt,2.6,3.1))*7;
  let w=mailroom(t,cnt,{hot:lt>.4})+box(480,900,460,713,`transform:translate(${px(Math.sin(t*80)*sh)},0) rotate(${f3(Math.sin(t*60)*sh*.2)}deg)`,MAILBOX(1,true));
  const elf=put(EL(t,{arms:'custom',la:[[150,404],[70,300],[90,190+Math.sin(t*20)*16]],ra:[[370,404],[450,300],[430,190-Math.sin(t*20)*16]],rprop:null,look:[6,-4],brow:'up',mouth:lt>.4?'yawn':'o',tilt:Math.sin(t*12)*4,bob:-Math.abs(Math.sin(t*10))*12}),300,1650-rise*330,.86);
  let back='',front='';
  FL.forEach((e,i)=>{const k=P(lt,e.tl-.55,e.tl);if(k<=0)return;const x=L(e.x0,e.x,k),y=k<1?L(1100,e.y,k)-Math.sin(k*Math.PI)*(380+rnd(i)*260):e.y,s=abs(x-e.s/2,y,ENV(e.s,e.c),`transform:rotate(${f3(e.r+(1-k)*500)}deg);filter:drop-shadow(0 6px 5px rgba(0,0,0,.28))`);if(i%3===0&&k>=1)back+=s;else front+=s});
  w+=back+elf+front+glow(620,1050,700,'rgba(255,190,90,.5)',P(lt,.3,.7));
  return cam(w,540+Math.sin(t*63)*sh,1000+Math.cos(t*71)*sh,K(lt,[[0,1.08],[.35,1.1],[.6,1.0,eo],[d,1.05]]))}
const SLEIGH=`<svg viewBox="0 0 520 330" width="100%" style="overflow:visible"><path d="M20 306 H430 Q500 306 500 250" stroke="#E8B84A" stroke-width="15" fill="none" stroke-linecap="round"/><path d="M110 240 V300 M340 240 V300" stroke="#E8B84A" stroke-width="12"/><path d="M20 60 Q60 40 74 100 Q90 150 150 150 H330 Q400 150 420 90 Q436 60 470 74 Q450 230 380 252 H110 Q20 240 20 60Z" fill="#C9211F"/><path d="M20 60 Q60 40 74 100 Q90 150 150 150 H330 Q400 150 420 90 Q436 60 470 74" stroke="#FFD27A" stroke-width="13" fill="none" stroke-linecap="round"/><path d="M100 200 Q240 236 390 196" stroke="#8E1216" stroke-width="10" fill="none"/></svg>`;
const ANTLERS=`<path d="M190 66 Q160 10 176 -60 M182 14 Q146 4 134 -34 M330 66 Q360 10 344 -60 M338 14 Q374 4 386 -34" stroke="#B98A56" stroke-width="17" fill="none" stroke-linecap="round"/><circle cx="260" cy="302" r="21" fill="#FF2A2A"/><circle cx="253" cy="295" r="7" fill="#FFC9C0"/>`;
function shSleigh(t,lt,d){
  const x=K(lt,[[0,-160],[.55,330,eo],[d,470,x=>x]]), y=1080+Math.sin(t*2.6)*20-lt*12, ph=t*TAU*2.2, a=-7+Math.sin(t*2.6)*2;
  let w=box(-300,-300,1680,2520,'background:linear-gradient(180deg,#050824,#152058 50%,#3A3A8E)');
  for(let i=0;i<70;i++)w+=box((rnd(i)*1300-t*14*(1+rnd(i+4))+2600)%1300-100,rnd(i+60)*1500,5,5,`border-radius:50%;background:#fff;opacity:${f3(.3+.7*Math.abs(Math.sin(t*2+i)))}`);
  w+=glow(540,810,820,'rgba(255,235,180,.8) 34%,rgba(255,235,180,.22) 50%',.7)+box(150,420,780,780,'border-radius:50%;background:radial-gradient(circle at 40% 38%,#FFFDF0,#FFE9B8 70%,#F0CF8E)')+box(330,600,120,120,'border-radius:50%;background:rgba(210,170,110,.28)')+box(650,860,170,170,'border-radius:50%;background:rgba(210,170,110,.22)');
  w+=`<svg class="abs" style="left:-200px;top:1400px" width="1600" height="560" viewBox="0 0 1600 560"><g transform="translate(${(-(t*90)%800).toFixed(1)} 0)">${[...Array(16)].map((_,i)=>{const k=i%8,x=i*100*2/2*2,hh=110+rnd(k+70)*150;return `<path d="M${i*100} ${360-hh} l50 -46 l50 46 V560 H${i*100}Z" fill="#0C1338"/><path d="M${i*100-4} ${364-hh} l54 -50 l54 50" stroke="#DCE4FF" stroke-width="14" fill="none"/>${[0,1,2].map(j=>`<rect x="${i*100+22+(j%2)*34}" y="${390-hh+j*50}" width="22" height="28" fill="#FFD27A"/>`).join('')}`}).join('')}</g></svg>`;
  let s=`<svg class="abs" style="left:0;top:0;overflow:visible" width="1080" height="1920"><path d="M${x+190} ${y+60} Q${x+290} ${y+90} ${x+372} ${y-22} M${x+190} ${y+20} Q${x+290} ${y+30} ${x+366} ${y-40}" stroke="#E8B84A" stroke-width="7" fill="none"/></svg>`;
  s+=box(x-275,y-50,190,190,'border-radius:50% 50% 40% 40%;background:radial-gradient(circle at 35% 30%,#A0643A,#5E331B);transform:rotate(-10deg)');
  s+=put(SN(t,{sit:1,joy:1,brow:'happy',look:[8,0],la:[[126,476],[60,380],[70,250+Math.sin(t*14)*24]],ra:[[394,476],[440,560],[410,620]],tilt:-4+Math.sin(t*9)*2,pom:-30+Math.sin(t*9)*8}),x-10,y+300,.62);
  s+=box(x-250,y-20,470,300,'',SLEIGH);
  s+=put(RK(t,{arms:'custom',la:[[150,404],[110,500],[150,560]],ra:[[370,404],[420,500],[390,560]],rprop:null,lhand:true,air:1,walk:{phase:ph,amp:1.5},shades:0,mouth:'yawn',brow:'worry',look:[4,2],headExtra:ANTLERS,tilt:Math.sin(ph)*4,bob:Math.sin(ph*2)*8}),x+430,y+210,.5);
  for(let i=0;i<34;i++){const q=((t*1.1+rnd(i))%1);s+=abs(x-260-q*380,y+150+(rnd(i+6)-.3)*110+q*60,`<svg width="34" height="34" viewBox="0 0 24 24"><path d="M12 0 L14 10 L24 12 L14 14 L12 24 L10 14 L0 12 L10 10Z" fill="${i%2?'#FFE9B8':'#FFB547'}"/></svg>`,`opacity:${f3(1-q)};transform:scale(${f3(1.2-q)})`)}
  w+=`<div class="abs" style="inset:0;transform-origin:${px(x)} ${px(y)};transform:rotate(${f3(a)}deg)">${s}</div>`+snow(t,50,61,260,6,.8);
  w+=abs(700,1330,`<div style="background:#FAF7F2;color:#0A0908;border-radius:30px;padding:8px 24px 11px;font-weight:800;font-size:34px;white-space:nowrap">new reindeer ↑</div>`,`transform:rotate(-4deg) scale(${f3(pop(lt,1.35))});transform-origin:60% 0`);
  return cam(w,560,1010,1.0+.05*es(lt/d)+settle(lt)*.05)}
function shTwist(t,lt,d){
  const l=LINES.filter(q=>q.shot==='twist'), b=l[1].t0-.12, c=l[2].t0-.1, e=l[3].t0-.45;
  if(t<b)return cam(room(t)+santaDesk(t,{blanket:0,brow:'up',look:[0,0],lid:.05})+lamp(t,{h:300}),540,1010,1.24+settle(lt)*.05);
  if(t<e){const k=eio(P(t,c-.2,c+.1)), gl=P(t,c+.55,c+1.0);
    let w=room(t)+dim(.25)+put(MK(t,{ra:LJ(CROSS_R,SHADE_R,k),shades:k}),540,1840,1.3,'',255)+table(1440)+lamp(t,{h:300});
    if(gl>0&&gl<1)w+=abs(L(400,640,gl),720,`<svg width="150" height="150" viewBox="0 0 24 24"><path d="M12 0 L14 10 L24 12 L14 14 L12 24 L10 14 L0 12 L10 10Z" fill="#FFF4D6"/></svg>`,`opacity:${f3(Math.sin(gl*Math.PI))};transform:scale(${f3(.5+Math.sin(gl*Math.PI)*.8)}) rotate(${f3(gl*60)}deg)`);
    return cam(w,540,900,K(t,[[b,1.2],[c-.05,1.27],[c+.1,1.55,eo],[e,1.62]])+(t<b+.35?(1-eo(P(t,b,b+.35)))*.05:0))}
  const q=t-e;
  return cam(room(t)+santaDesk(t,{blanket:0,brow:talk(t,'santa')?'angry':'flat',look:[0,0],lid:.42*(1-P(q,.35,.5)),tilt:K(q,[[0,0],[.4,-4]])})+lamp(t,{h:300}),540,960,1.62+.06*q)}
function shEnd(t,lt,d){
  let w=box(-300,-300,1680,2520,'background:radial-gradient(ellipse 90% 60% at 50% 74%,#5A2A10,#1A0B05 60%,#0A0605)')+snow(t,70,81,110,6,.75);
  const k=eo(P(lt,.1,.45)), sh=eo(P(lt,2.2,2.5));
  const dy=OFFER?0:-90;
  w+=put(monk2({tw:t*4,headExtra:SANTAHAT,mouth:lt>1?'grin':'smirk',ra:LJ(CROSS_R,SHADE_R,sh),shades:sh,tilt:Math.sin(t*2)*2}),540,OFFER?1860:1800,OFFER?.66:.86,'',255);
  w+=abs(0,262,`<div style="width:1080px;text-align:center;font-weight:800;font-size:66px;letter-spacing:-.03em;color:#FFB27A">We check it twice.</div>`,`opacity:${f3(k)};transform:translateY(${px((1-k)*30)})`);
  const lk=P(lt,.3,.8);
  w+=`<div class="abs" style="left:0;width:1080px;top:${370}px;text-align:center;opacity:${f3(es(lk))};transform:scale(${f3(L(.92,1,eo(lk)))});white-space:nowrap;line-height:1"><span style="font-weight:800;font-size:138px;letter-spacing:-.04em;color:#FAF7F2">Creator</span><span style="font-family:'Baloo 2';font-weight:800;font-size:148px;color:#FF6A00;position:relative;top:6px;margin-left:20px">चाहिए?</span></div>`;
  if(OFFER){const g=pop(lt,.9,.45);
    w+=box(120,590,840,470,`transform:scale(${f3(L(.7,1,g))}) rotate(${f3(L(-8,-1.5,g))}deg);opacity:${f3(P(lt,.9,1.05))};border-radius:46px;background:#FAF7F2;box-shadow:0 30px 80px rgba(0,0,0,.5);text-align:center;color:#0A0908;padding-top:44px;overflow:hidden`,
      `<div class="abs" style="left:0;right:0;top:0;height:20px;background:repeating-linear-gradient(115deg,#D8261F 0 34px,#FAF7F2 34px 60px)"></div><div style="font-weight:700;font-size:44px;color:#8A5A3A">Christmas gift for brands</div><div style="font-weight:800;font-size:62px;letter-spacing:-.03em;margin-top:12px">Creator shortlisting fee</div><div style="font-weight:800;font-size:168px;line-height:1;letter-spacing:-.05em;color:#D8261F">₹0</div><div style="font-weight:700;font-size:40px;margin-top:6px">First 12 brands · till 5 January</div>`)}
  else w+=abs(0,560,`<div style="width:1080px;text-align:center;font-weight:700;font-size:50px;line-height:1.25;color:#FAF7F2">Creators with a real audience.<br>Merry Christmas.</div>`,`opacity:${f3(fin(lt,.9,.4))}`);
  const cy=OFFER?1110:770, cp=pop(lt,1.5,.4);
  w+=abs(540,cy,`<div class="cta" style="font-size:64px;padding:22px 60px 30px">Comment “SANTA”</div>`,`transform:translateX(-50%) scale(${f3(cp*(1+.025*Math.sin(t*6)))})`);
  w+=abs(0,cy+146,`<div style="width:1080px;text-align:center;font-weight:600;font-size:38px;color:#D9C7B6">creatorchahiye.com</div>`,`opacity:${f3(fin(lt,1.7,.4))}`);
  return w}

const SHOTS=[shHook,shName,shClaus,shWhat,shXmas,shRocky,shDeal,shMail,shLook,shBots,shOver,shPhoto,shNani,shFlood,shSleigh,shTwist,shEnd];

/* ---------- captions: the whole line keeps its layout, words appear as they are said ---------- */
function caption(t){
  let cur=null;for(const l of LINES){const nx=LINES[LINES.indexOf(l)+1], shotEnd=T0[l.shot]+DUR.find(d=>d[0]===l.shot)[1];if(t>=l.t0-.03&&t<Math.min(nx?nx.t0-.03:99,shotEnd,l.t1+1.1))cur=l}
  if(!cur)return '';
  const words=cur.words.map(w=>{const k=P(t,w.t-.03,w.t+.1);return `<span style="display:inline-block;margin:0 .13em;opacity:${f3(P(k,0,.4))};transform:scale(${f3(L(1.25,1,eo(k)))});color:${w.em?'#FF8A2A':'#FAF7F2'}">${w.w}</span>`}).join(' ');
  const big=cur.words.length<3, top={deal:560,sleigh:270}[cur.shot]||1260, fs=cur.shot==='nani'?76:cur.shot==='bots'&&!big?80:big?124:88;
  return `<div class="abs" style="left:90px;width:900px;top:${top}px;height:240px;display:flex;align-items:flex-start;justify-content:center"><div style="${cur.shot==='bots'?'white-space:nowrap;background:rgba(10,9,8,.94);border-radius:40px;padding:14px 40px 26px;':''}text-align:center;font-weight:800;font-size:${fs}px;line-height:1.08;letter-spacing:-.035em;-webkit-text-stroke:16px #0A0908;paint-order:stroke fill;text-shadow:0 10px 26px rgba(0,0,0,.6)">${words}</div></div>`}

/* ---------- grain + vignette ---------- */
const GRAIN=(()=>{const c=document.createElement('canvas');c.width=c.height=512;const x=c.getContext('2d'),d=x.createImageData(512,512);let s=20281;const r=()=>{s|=0;s=s+0x6D2B79F5|0;let q=Math.imul(s^s>>>15,1|s);q=q+Math.imul(q^q>>>7,61|q)^q;return((q^q>>>14)>>>0)/4294967296};
  for(let i=0;i<d.data.length;i+=4){const v=128+(r()+r()+r()-1.5)*120;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}x.putImageData(d,0,0);return c.toDataURL('image/png')})();
const gst=document.createElement('style');gst.textContent=`.grain{background-image:url(${GRAIN});background-size:256px 256px}`;document.head.appendChild(gst);
const fx=(f,v=.55)=>`<div class="abs" style="inset:0;background:radial-gradient(ellipse 80% 68% at 50% 47%,rgba(0,0,0,0) 55%,rgba(0,0,0,${v*.45}) 82%,rgba(0,0,0,${v}) 100%)"></div><div class="abs grain" style="inset:0;opacity:.08;mix-blend-mode:overlay;background-position:${Math.floor(rnd(f)*256)}px ${Math.floor(rnd(f+.5)*256)}px"></div>`;

/* ---------- frame ---------- */
function shotAt(t){let i=0,a=0;for(let j=0;j<DUR.length;j++){if(t>=a-1e-6)i=j;a+=DUR[j][1]}return i}
function render(t){t=C(t,0,END-.001);HU=0;const i=shotAt(t),t0=T0[DUR[i][0]];stage.innerHTML=SHOTS[i](t,Math.max(0,t-t0),DUR[i][1])+caption(t)+fx(Math.round(t*30))}
window.render=render;window.cues=()=>({END,T0,DUR,LINES,FL:FL.map(e=>e.tl)});
/* cover: the hook frame with the key content inside the centre 1080x1350 */
function renderThumb(){HU=0;const t=1.1;
  let w=room(t)+santaDesk(t,{brow:'worry',look:[0,3],lid:.22,tear:.75,tilt:-3})+lamp(t,{h:380});
  stage.innerHTML=cam(w,540,1010,1.1)+box(0,0,1080,860,'background:linear-gradient(180deg,rgba(2,8,12,.92) 45%,rgba(2,8,12,0))')+abs(540,372,`<div class="hl" style="text-align:center;font-size:162px;line-height:.94;letter-spacing:-.05em;color:#FAF7F2">SANTA GOT<br><span style="color:#FF6A00;font-size:184px">SCAMMED.</span></div>`,'transform:translate(-50%,0) rotate(-3deg)')+fx(3)}
window.renderThumb=renderThumb;
render(0);
