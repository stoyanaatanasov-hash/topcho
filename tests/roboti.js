// Роботи: играят всяко ниво със самата логика от index.html, без екран. Връщат номерата на нивата, които не могат да минат.
const rnd=s=>()=>(s=s*48271%2147483647)/2147483647,dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
// вади кода между <логика-X> и </логика-X>
const cut=(html,name,ret,en=false)=>{const p=html.split('<логика-'+name+'>');if(p.length!==2)throw Error('няма <логика-'+name+'>');const a=p[1].split('</логика-'+name+'>')[0];
  return new Function('EN',a.slice(a.indexOf('*/')+2,a.lastIndexOf('/*'))+';return {'+ret+'}')(en);};
// n нива; play(i,опит) връща true при победа; до tries опита с различен късмет
const all=(n,tries,play)=>{const bad=[];for(let i=0;i<n;i++){let ok=false;for(let a=0;a<tries&&!ok;a++)ok=play(i,a);if(!ok)bad.push(i+1);}return {n,bad};};

const R={};
R.arrows_=h=>{const A=cut(h,'arrows','pathBoard,blocker');return all(100,1,i=>{const {w,h:H,list:L}=A.pathBoard(i);for(let left=L.length;left;left--){const q=L.find(x=>!x.gone&&!A.blocker(L,x,w,H));if(!q)return false;q.gone=true;}return L.length>4;});};

R.crowd_=h=>{const C=cut(h,'crowd','newGame,step,ap,swapped,sawX');return all(200,1,i=>{const S=C.newGame(i);
  for(let g=0;!S.over&&g<20000;g++){const r=S.rows.find(r=>r.u<0),s=S.saws.find(s=>!s.u),c=S.cl.find(c=>!c.u);let x=0;
    if(r){const k=C.swapped(S,r);x=C.ap(S.n,r.g[k?1:0])>=C.ap(S.n,r.g[k?0:1])?-.5:.5;}
    const o=[s&&{z:s.z,x:C.sawX(S,s)},c].filter(Boolean).sort((a,b)=>a.z-b.z)[0];if(o&&(!r||o.z<r.z))x=o.x>0?-.85:.85;
    C.step(S,1/60,x);}return S.over==='win';});};

R.guard_=h=>{const C=cut(h,'guard','newGame,step');return all(200,1,i=>{const S=C.newGame(i);
  for(let g=0;!S.over&&g<18000;g++){const near=S.en.slice().sort((a,b)=>a.z-b.z)[0],o=near&&near.z<12?near:S.cr[0]||near||S.boss,b=S.bl.find(b=>b.z<14&&Math.abs(b.x-S.x)<.35);
    C.step(S,1/60,b?b.x+(b.x>0?-.45:.45):o?o.x:0);}return S.over==='win';});};

// минава зад най-далечното животно и го бута към портата (или към моста)
R.sheep_=h=>{const C=cut(h,'sheep','newGame,step,PEN');return all(200,8,(i,a)=>{const S=C.newGame(i),r=rnd(a*77+i+1);let jx=0,jy=0;
  for(let g=0;!S.over&&g<36000;g++){if(a&&g%90===0){jx=(r()-.5)*60*a;jy=(r()-.5)*30*a;}
    let s,p,far=-1;for(const q of S.a){const k=S.pens.find(k=>k.c<0||k.c===q.c),d=dist(q,{x:k.x,y:C.PEN});if(d>far){far=d;s=q;p=k;}}
    let x,y;if(s.c===2){if(dist(s,S)>130){x=s.x;y=s.y+30;}else{x=p.x;y=C.PEN+26;}}
    else{let gx=p.x,gy=C.PEN;if(S.L.river&&s.y>S.L.river[0]){gx=S.L.river[1].slice().sort((a,b)=>Math.abs(a-s.x)-Math.abs(b-s.x))[0];gy=S.L.river[0]-40;}
      const q=Math.atan2(s.y-gy,s.x-gx);x=s.x+Math.cos(q)*60+jx;y=s.y+Math.sin(q)*60+jy;
      if(S.y<s.y&&Math.hypot(x-S.x,y-S.y)>30){x=s.x+(S.x<s.x?-120:120);y=S.y;if(Math.abs(S.x-x)<20||x<16||x>384||Math.abs(S.x-s.x)>90){x=S.x;y=s.y+90;}}}
    C.step(S,1/60,x,y);}return S.over==='win';});};

// обикаля в кръг най-близкия спящ приятел; заседне ли, прави крачка встрани
R.meadow_=h=>{const C=cut(h,'meadow','make,step,W,H,C');return all(200,400,(i,a)=>{const S=C.make(i),r=rnd(a*31+i+7),lim=(v,m)=>Math.max(6,Math.min(m*C.C-6,v));let g=0;
  while(!S.over&&g<14400){const left=S.fr.filter(f=>!f.up).sort((p,q)=>dist(p,S)-dist(q,S)),f=left[a%3===2?left.length-1:0];if(!f)break;
    const rad=22+r()*(a>10?60:22),hp=S.hp,s=r()<.5?1:-1;let ox=0,oy=0,by=0,bd=0;
    for(let n=1;!S.over&&!f.up&&S.hp===hp&&n<540;n++){g++;if(n%20===0){if(Math.hypot(S.x-ox,S.y-oy)<16&&!by){by=70;bd=r()*6.28;}ox=S.x;oy=S.y;}
      const c=Math.atan2(S.y-f.y,S.x-f.x)+(dist(S,f)>rad+12?0:s*.6);
      C.step(S,1/60,by?(by--,bd):Math.atan2(lim(f.y+Math.sin(c)*rad,C.H)-S.y,lim(f.x+Math.cos(c)*rad,C.W)-S.x));}}
  return S.over==='win';});};

R.flow_=h=>{const C=cut(h,'flow','newGame,send,lock,asleep,full');return all(200,3000,(i,a)=>{const S=C.newGame(i),r=rnd(i*3001+a+1);
  while(!S.over&&!C.full(S)){const o=S.jars.map((q,j)=>j).filter(j=>S.jars[j].length&&!C.lock(S,j)&&!C.asleep(S,j)).map(j=>{const b=S.jars[j].at(-1);
      return [(b.c===9?1:S.cr.some((q,m)=>q[S.at[m]]&&q[S.at[m]].c===b.c)?3:0)+r()*(a?2.5:.1),j];}).sort((x,y)=>y[0]-x[0]);
    if(!o.length)break;C.send(S,o[0][1]);}return S.over==='win';});};

// пробва няколко ъгъла и избира най-добрия залп
R.volley_=h=>{const C=cut(h,'volley','newGame,fire,tick,settle'),val=S=>S.over==='win'?1e9:S.over?-1e9:S.balls*4+(S.friends+S.sparks)*60-S.br.reduce((a,b)=>a+b.hp*(1+b.y*b.y*.12),0);
  return all(200,4,(i,a)=>{const r=rnd(i*13+a*7+3);let S=C.newGame(i);for(let n=0;!S.over&&n<40;n++){let best,bv=-Infinity;
    for(let k=0;k<10+a*10;k++){const q=structuredClone(S),V=C.fire(q,.3+r()*2.54);while(!C.tick(q,V));C.settle(q,V);const v=val(q);if(v>bv){bv=v;best=q;}}S=best;}
  return S.over==='win';});};

// за всеки цвят намира път надолу през пръстта (наклон до 45°), копае го и чака пясъка да изтече
R.sand_=h=>{const C=cut(h,'sand','newGame,step,digLine,score,SW,SH,TOP,BOT,inEl'),W=C.SW;
  const route=(S,p,goal,gap,r,up=.6,sx=0)=>{const bad=new Uint8Array(W*C.SH),own=(x,y)=>C.inEl(p,x+.5,y+.5,1);
    for(let y=C.TOP;y<C.BOT;y++)for(let x=0;x<W;x++){const v=S.g[y*W+x];if(v===2||v===3||v===4||x<6||x>93||v>=10&&!own(x,y))
      for(let b=-gap;b<=gap;b++)for(let a=-gap;a<=gap;a++)if(a*a+b*b<=gap*gap&&x+a>=0&&x+a<W)bad[(y+b)*W+x+a]=1;}
    const from=new Map(),s0=Math.floor(p.y+p.ry*up)*W+Math.floor(p.x+sx*p.rx);let F=[[s0,0]];from.set(s0,-1);
    while(F.length){const nx=new Map();for(const [c,d] of F){const x=c%W,y=c/W|0;
        if(goal(x,y)){const o=[];for(let k=c;k>=0;k=from.get(k))o.push([k%W+.5,(k/W|0)+.5]);return o.reverse();}if(y>=C.BOT-1)continue;
        for(const [a,w] of [[0,1],[-1,1.3],[1,1.3]]){const n=c+W+a;if(bad[n]&&!own(n%W,n/W|0))continue;const e=d+w+r()*.4;if(!nx.has(n)||nx.get(n)[0]>e)nx.set(n,[e,c]);}}
      F=[...nx].map(([n,v])=>(from.set(n,v[1]),[n,v[0]])).sort((a,b)=>a[1]-b[1]);}return null;};
  const dig=(S,r)=>{if(!r)return false;for(let i=1;i<r.length;i++)C.digLine(S,...r[i-1],...r[i]);S.q=0;return true;};
  const run=(S,f,m=2500)=>{for(let n=0;!S.over&&n<m&&!f();n++)C.step(S);};
  return all(200,54,(i,a)=>{const S=C.newGame(i),r=rnd(i*17+a*101+5),gap=[6,5,4,3,7,2][a%6],up=[.6,0,-.6][(a/6|0)%3],out=(x,y)=>y>=C.BOT-1&&x>20&&x<80,one=L=>L.slice().sort((a,b)=>Math.abs(a.x-from.x)-Math.abs(b.x-from.x))[(a/3|0)%L.length];let from;if(!S)return false;
    for(const c of S.want){from=S.P.find(p=>p.w===c);const gate=from.c===4&&S.G.find(g=>g.c===c);
      if(gate){const w=route(S,from,(x,y)=>C.inEl(gate,x,y,-2)&&y>=gate.y,gap,r,up);if(!dig(S,w))return false;from={...gate,rx:3,ry:2,x:w.at(-1)[0],y:w.at(-1)[1]-1};}
      if(S.plug.length&&from.y<S.shelf){const o=one(S.plug),w=route(S,from,(x,y)=>y>=S.shelf-gap-3&&Math.abs(x-o.x)<8,gap,r,up,a>17?Math.sign(o.x-from.x)*.7:0);if(!dig(S,w))return false;
        dig(S,[w.at(-1),[o.x+(w.at(-1)[0]-o.x)*.6,S.shelf-1],[o.x,S.shelf-1]]);if(o.on)run(S,()=>!o.on);
        const z=route(S,{x:o.x,y:S.shelf+6,rx:3,ry:2},out,gap,r,up);if(!z||!dig(S,[[o.x,S.shelf+4],...z]))return false;}
      else if(S.port&&from.y<S.shelf){const o=one(S.port.a);if(!dig(S,route(S,from,(x,y)=>C.inEl(o,x,y),gap,r,up))||!dig(S,route(S,S.port.b,out,gap,r,up)))return false;}
      else if(!dig(S,route(S,from,out,gap,r,up)))return false;
      let last=-1,still=0;run(S,()=>{if(S.t%30)return false;const v=C.score(S).n[c]/S.vol;still=v-last<.002?still+1:0;last=v;return v>.93||still>8&&v>.3||still>20;});}
    run(S,()=>false,3000);return S.over==='win';});};

// „Приятели“: собственият ѝ решател трябва да реши всяка дъска докрай
R.friends_=h=>{const data=new Function('return '+/const DATA=(\{.*\});?\n/.exec(h)[1])(),Eng=new Function(h.split('/*ENGINE*/')[1].split('/*END*/')[0]+';return Eng')(),bad=[];
  const L=[...data.levels.map((r,i)=>[i+1,r]),...data.daily.map((r,i)=>['дневна '+(i+1),r]),...Object.entries(data.packs).flatMap(([k,p])=>p.map((r,i)=>[k+' '+(i+1),r]))];
  for(const [name,r] of L){let P,sol;if(typeof r==='string'){const [g,s]=r.split('|'),n=s.length;P={n,k:1,g:[...g].map(Number)};sol=[...s].map((c,y)=>y*n+ +c);}
    else{P={n:Math.sqrt(r.g.length),k:r.k||1,g:[...r.g].map(Number),x:r.x,t:r.t};sol=r.s;}
    const st=Array(P.n*P.n).fill(0);(r.f||[]).forEach(c=>st[c]=2);const e=Eng(P).solve(st);if(!e.solved||sol.some(c=>e.st[c]!==2))bad.push(name);}
  return {n:L.length,bad};};


// Роботи в самата игра (10-те без отделна <логика>): тестовият сървър добавя __e, с което роботът „вижда“ вътрешните променливи.
// Всеки е функция на един кадър и натиска като играч.
const BOTS={
orbit_:()=>{const h=G.__e('!fly&&deadT<=0&&aim(ang).p?(a=>{const q=a.p;return Math.abs((q.x-cur.x-Math.cos(ang)*cur.R)*a.vy-(q.y-cur.y-Math.sin(ang)*cur.R)*a.vx)/Math.hypot(a.vx,a.vy)/q.R})(aim(ang)):9');if(h<.38)G.onDown(200,400);},
rhythm_:()=>{G.__e('t0-=1000/60');G.__e(`{const j=judgeNow();for(let l=0;l<3;l++){const h=held[l];if(h&&now>=h.t+h.hold)onUp(laneX(l));}for(const t of tiles)if(t.st===0&&t.t-j<.012)onDown(laneX(t.lane));}`);},
colors_:()=>G.__e(`{const w=walls.filter(w=>!w.passed).sort((a,b)=>b.y-a.y)[0];if(w){let n=-1,bd=9e9;for(let i=0;i<4;i++){const v=segVal(w,i);if(v===9||v>=ncol())continue;const d=Math.abs(i*SEGW+50-px);if(d<bd){bd=d;n=i;}}if(n>=0){tx=n*SEGW+50;ci=segVal(w,n);}}if(inv.length)useItem(0);}`),
gravity_:()=>{if(G.__e(`(()=>{if(dead||!grounded)return false;const dt=1/30,f=FL(),c=CE(),k=byDif(.8,1,1.2);
    const free=(y,t)=>obs.every(o=>{const b=boxOf({...o,age:o.age===undefined?o.age:o.age+t*k});if(!b)return true;const x=b.x-speed*t;return RX+9+RS-18<=x||RX+9>=x+b.w||y+9+RS-18<=b.y||y+9>=b.y+b.h;});
    const seen=new Set();let left=4000;
    const live=(y,vy,gg,t)=>{if(t>1.6)return true;if(--left<0)return false;const key=Math.round(t/dt)+':'+Math.round(y/6)+':'+gg;if(seen.has(key))return false;seen.add(key);
      const on=gg>0?y+RS>=f:y<=c;for(const flip of on?[false,true]:[false]){let g2=gg,v=vy;if(flip){g2=-gg;v*=.2;}v+=g2*GR*dt;let y2=y+v*dt;if(g2>0&&y2+RS>=f){y2=f-RS;v=0;}if(g2<0&&y2<=c){y2=c;v=0;}if(free(y2,t+dt)&&live(y2,v,g2,t+dt))return true;}return false;};
    const step=(flip)=>{let g2=g,v=vy;if(flip){g2=-g;v*=.2;}v+=g2*GR*dt;let y2=ry+v*dt;if(g2>0&&y2+RS>=f){y2=f-RS;v=0;}if(g2<0&&y2<=c){y2=c;v=0;}return free(y2,dt)&&live(y2,v,g2,dt);};
    if(step(false))return false;seen.clear();left=4000;return step(true);})()`))G.onDown(200,400);},
pairs_:()=>{const c=G.__e(`(()=>{if(endT>0||wrongT>0||peek>0||slow)return null;layout();const a=open[0],q=cards.find(c=>!c.done&&!c.up&&(!a||c.v===a.v));return q&&[q.x+cw/2,q.y+chh/2]})()`);if(c)G.onDown(...c);},
lights_:()=>{const c=G.__e(`(()=>{if(show>0||hold>0||wait>0||over)return null;const g=geo(),p=at(g,want[got.length]);return [p.x+g.c/2,p.y+g.c/2]})()`);if(c)G.onDown(...c);},
numbers_:()=>{const d=G.__e(`(()=>{if(anim||endT>0||stuck)return -1;
  const val=b=>{let e=0,m=0,s=0,max=Math.max(...b);for(let i=0;i<b.length;i++){if(!b[i])e++;}for(let r=0;r<n;r++)for(let c=0;c<n;c++){const x=b[r*n+c];if(x)s+=Math.log2(x)*Math.pow(4,(r%2?c:n-1-c)/(n-1)*2+(n-1-r)*1.6);}return e*60+s+(b[(n-1)*n]===max?0:0);};
  const go=(b,depth)=>{let best=-1e9,bd=-1;for(let d=0;d<4;d++){const m=moveBoard(b,n,d);if(!m.changed)continue;let x;const free=m.v.map((q,i)=>q?-1:i).filter(i=>i>=0);
    if(depth&&free.length){x=0;const pick=free.filter((_,k)=>k%Math.ceil(free.length/4)===0);for(const i of pick){const q=m.v.slice();q[i]=2;x+=go(q,depth-1)[0];}x/=pick.length;}else x=val(m.v);
    x+=m.gained*.5;if(x>best){best=x;bd=d;}}return bd<0?[-1e6,-1]:[best,bd];};
  return go(v,2)[1];})()`);if(d>=0)G.onKey(['arrowleft','arrowright','arrowup','arrowdown'][d]);},
words_:()=>{const k=G.__e(`(()=>{if(anim||endT>0||hold)return null;const cand=wordsOfLen(LIST,n).filter(w=>rows.every(r=>mark(r,w).join()===mark(r,word).join())&&!rows.includes(w));if(!cand.length)return null;const g=cand[Math.floor(Math.random()*cand.length)],k=kn();return [...g].filter((c,i)=>!k[i])})()`);
  if(k){for(const c of k)G.__e('press('+JSON.stringify(c)+')');G.__e("press('ok')");}},
quiz_:()=>{if(G.__e('chosen===null&&appear>.3'))G.__e('answer(list[idx].ok)');},
blocks_:()=>G.__e(`{if(!drag&&!(endT>0)){if(pay)pay();let best=null;
  const val=b=>{let e=0,edge=0,iso=0;for(let r=0;r<N;r++)for(let c=0;c<N;c++){const f=(y,x)=>y<0||x<0||y>=N||x>=N||b[y*N+x];if(!b[r*N+c]){e++;const k=!!f(r-1,c)+!!f(r+1,c)+!!f(r,c-1)+!!f(r,c+1);if(k>=3)iso+=k-2;}else edge+=!f(r-1,c)+!f(r+1,c)+!f(r,c-1)+!f(r,c+1);}return e*3-edge-iso*8;};
  for(let i=0;i<3;i++){const p=hand[i];if(!p)continue;for(let r=0;r<N;r++)for(let c=0;c<N;c++){if(!fits(board,p.s,r,c))continue;const q=board.slice(),res=place(q,p.s,r,c,p.col),v=val(q)+res.lines*30;if(!best||v>best.v)best={v,i,r,c};}}
  if(best){const sh=SHAPES[hand[best.i].s],x=X0+best.c*CS+sh.w*CS/2,y=Y0+best.r*CS+60+sh.h*CS;onDown(slotX(best.i),trayY());onMove(x,y);onUp(x,y);}else if(swaps)swap();}}`)
};
// играе най-трудното ниво за всяка цел и казва стигнати ли са целта за 1★ и за 3★
async function botRun([id,src,tries,secs]){
  const bot=eval('('+src+')'),g=GAMES.find(g=>g.id===id),out={};pick(g);
  const goals={};PATH[id].forEach((q,i)=>{goals[q[1]]=i;});
  for(const [st,i] of Object.entries(goals)){const [,,one,,three]=PATH[id][i];let best=0,err='';
    for(let a=0;a<tries&&best<three&&!err;a++){closeCard();closeModal();playLevel(i);closeCard();
      try{for(let f=0;f<secs*60&&state==='play'&&best<three;f++){bot();G.update(1/60);if(f%30===0){G.draw();}best=Math.max(best,st==='score'?Math.max(RUN.live||0,RUN.score||0,G.__e('typeof score==="number"?score:0')):RUN[st]||0);}}catch(e){err=e.message;}
      best=Math.max(best,st==='score'?RUN.score||0:RUN[st]||0);if(state==='play')gameOver(best,'');await new Promise(requestAnimationFrame);}
    out[st]={level:i+1,best,one,three,err};}
  goHub();return out;}

module.exports={R,cut,BOTS,botRun};
