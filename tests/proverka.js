// Автоматична проверка на „Топчо“: 20-те игри, двата езика, всички нива, запис, работа без интернет.
// Пускане: npm i --no-save playwright-core@1.66.1 && node tests/proverka.js        (около 8 минути; трябва Chrome)
// GitHub я пуска сам при всяко качване. Докладът се копира цял от екрана или от раздел Actions.
const fs=require('fs'),path=require('path'),http=require('http'),{chromium}=require('playwright-core'),{R,cut,BOTS,botRun}=require('./roboti.js');
const ROOT=path.join(__dirname,'..'),SHOTS=path.join(__dirname,'snimki'),read=f=>fs.readFileSync(path.join(ROOT,f),'utf8'),html=read('index.html');
let bad=0;const wait=ms=>new Promise(r=>setTimeout(r,ms));
const ok=(good,what,why='')=>{if(!good){bad++;console.log('   ✗ '+what+(why?': '+(typeof why==='string'?why:JSON.stringify(why)).slice(0,300):''));}return good;};
function files(){console.log('ФАЙЛОВЕ');
  const v=/APPVER='([\d.]+)'/.exec(html)[1];
  ok(new RegExp("const VERS=\\[\\s*\\['"+v.replace('.','\\.')+"'").test(html),'„Какво ново“ няма версия '+v);
  ok(read('friends.html').includes("VER='"+v+"'"),'друга версия в friends.html');ok(read('sw.js').includes("'topcho-"+v+"'"),'друга версия в sw.js: играчите остават на старата');
  for(const f of /FILES=\[(.*?)\]/.exec(read('sw.js'))[1].match(/[^',]+/g))if(f!=='./')ok(fs.existsSync(path.join(ROOT,f)),'липсва файл за работа без интернет',f);
  for(const en of [false,true]){const {ALL,HARDQ}=cut(html,'quiz','ALL,HARDQ',en),L=[...ALL,...HARDQ];
    const wrong=L.filter(q=>!q.q||q.a.length!==4||new Set(q.a).size!==4||q.a.some(x=>!x)||en&&/[а-я]/i.test(q.q+q.a));ok(L.length>200&&!wrong.length,'въпроси с грешка',wrong.slice(0,3));}
  console.log('   версия '+v);}

// нива, за които роботът не е достатъчно сръчен; не значи, че нивото е невъзможно
const HARD={};
function robots(){console.log('РОБОТИ: може ли да се мине всяко ниво');
  for(const id in R){const t=Date.now(),{n,bad:b}=R[id](id==='friends_'?read('friends.html'):html),skip=HARD[id]||[],fail=b.filter(x=>!skip.includes(x));
    ok(!fail.length,id+' нива, които роботът не минава',fail);console.log('   '+id+' '+(n-b.length)+' от '+n+(b.length?' (непроверени: '+b.join(', ')+')':'')+' · '+Math.round((Date.now()-t)/1000)+' сек');}}

const TYPE={'.html':'text/html; charset=utf-8','.js':'text/javascript','.webp':'image/webp','.png':'image/png','.webmanifest':'application/json','.woff2':'font/woff2'};
let broken=null; // адрес, който сървърът нарочно връща с грешка
// същата игра, но всяка от мини игрите дава __e за роботите (само в теста)
const forRobot=()=>html.replace(/return \{(?=(init|floor|tipY):)|return \{(?=init,)/g,'return {__e:s=>eval(s),');
const server=http.createServer((q,a)=>{const u=decodeURIComponent(q.url.split('?')[0]);
  if(u==='/robot.html'){a.writeHead(200,{'content-type':TYPE['.html']});return a.end(forRobot());}
  const f=path.join(ROOT,u==='/'?'index.html':u);
  if(u===broken){a.writeHead(503);return a.end('временна грешка');}
  fs.readFile(f,(e,b)=>{a.writeHead(e?404:200,{'content-type':TYPE[path.extname(f)]||'text/plain'});a.end(e?'няма':b);});});

(async()=>{const T0=Date.now();fs.mkdirSync(SHOTS,{recursive:true});files();robots();
  {const C=cut(html,'volley','newGame,fire,tick,settle'),D=Math.PI/180;let w=0,n=0;for(let i=10;i<200;i++)for(const a of [30*D,150*D]){const S=C.newGame(i);for(let k=0;!S.over&&k<25;k++){const V=C.fire(S,a);while(!C.tick(S,V));C.settle(S,V);}n++;if(S.over==='win')w++;}
    ok(w/n<.35,'„Залп“: един и същ нисък изстрел минава твърде много нива',Math.round(w/n*100)+'%');
    {const C=cut(html,'crowd','newGame,step'),z=[];for(let i=0;i<200;i++)for(const x of [null,-.5]){const S=C.newGame(i);for(let k=0;!S.over&&k<20000;k++)C.step(S,1/60,x);if(S.over==='win')z.push(i+1);}ok(!z.length,'„Тълпата“: нива, които се минават без пипане',z);}
    {const C=cut(html,'sand','newGame,step'),z=[];for(let i=80;i<120;i++){const S=C.newGame(i);for(let k=0;k<400;k++)C.step(S);if(S.ev.some(e=>e.k==='sneeze'))z.push(i+1);}ok(!z.length,'„Пясъчко“: проходът се отваря сам',z);}
    const f=read('friends.html'),L=new Function('return '+/const DATA=(\{.*\});?\n/.exec(f)[1])().levels,E=new Function(f.split('/*ENGINE*/')[1].split('/*END*/')[0]+';return Eng')();
    const h=L.map(q=>{const [g,s]=q.split('|'),k=s.length;return E({n:k,k:1,g:[...g].map(Number)}).solve(Array(k*k).fill(0)).hard;}),av=[];for(let i=20;i<L.length;i+=40)av.push(h.slice(i,i+40).reduce((a,b)=>a+b)/40);
    ok(av.every((v,i)=>!i||v>=av[i-1]),'„Приятели“: трудността пада по средата',av);}
  await new Promise(r=>server.listen(0,'127.0.0.1',r));const url='http://127.0.0.1:'+server.address().port+'/index.html';
  const browser=await chromium.launch({channel:'chrome',args:['--no-sandbox','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required']});
  // нов чист телефон със запис save (null = нов играч)
  const phone=async(save,{sw='block',more={}}={})=>{const c=await browser.newContext({viewport:{width:390,height:780},hasTouch:true,locale:'bg-BG',serviceWorkers:sw}),p=await c.newPage();p.errs=[];p.on('pageerror',e=>p.errs.push(e.message));
    await p.addInitScript(([s,m])=>{if(localStorage.getItem('test'))return;localStorage.setItem('test','1');const d=new Date();if(s)localStorage.setItem('mg_save',JSON.stringify({intro:1,ward:1,plv:99,lastDay:d.getFullYear()+'-'+(d.getMonth()+1)+'-'+d.getDate(),...s}));for(const k in m)localStorage.setItem(k,JSON.stringify(m[k]));},[save,more]);
    await p.goto(url);await p.waitForFunction(()=>document.querySelectorAll('.card').length>0);await p.waitForFunction(()=>!document.getElementById('splash'),null,{timeout:9000});return p;};
  const clean=async(p,what)=>{const l=await p.evaluate(()=>LOG.filter(x=>/ГРЕШКА|липсва/.test(x)));ok(!p.errs.length&&!l.length,what,[...p.errs,...l]);p.errs.length=0;await p.evaluate(()=>{LOG.length=0;$('errbtn').style.display='none';});};
  const play=async(p,ms)=>{for(let t=0;t<ms;t+=260){if(await p.isVisible('#wok'))await p.click('#wok');const x=30+Math.random()*330,y=170+Math.random()*540;await p.mouse.move(x,y);await p.mouse.down();await p.mouse.move(x+Math.random()*120-60,y+Math.random()*120-60,{steps:3});await p.mouse.up();await wait(200);}};

  for(const lang of ['bg','en']){console.log('ИГРИ · '+lang.toUpperCase());
    const p=await phone({set:{lang},st:{games:5},coins:500}),games=await p.evaluate(()=>GAMES.map(g=>({id:g.id,name:g.name,ext:!!g.ext})));
    ok(games.length===20&&await p.locator('.card').count()===20,'игрите не са 20',games.length);
    for(const g of games){const b0=bad;await p.click(`.card[data-id=${g.id}]`);await wait(700);
      if(g.ext){const f=p.frames().find(f=>f!==p.mainFrame());ok(f&&await f.evaluate(()=>document.body.innerText.length>40),g.id+' не се отвори');
        if(lang==='en'&&f)ok(!/[а-я]/i.test((await f.evaluate(()=>document.body.innerText))),g.id+' има български текст');
        await p.screenshot({path:path.join(SHOTS,lang+'-'+g.id+'.png')});
        ok(await p.isVisible('#gname')&&await p.isVisible('#pz'),g.id+' няма общата горна лента');
        await p.click('#back');ok(await p.isVisible('#pause'),g.id+' „← Игри“ не пита с пауза');await p.click('#pout');}
      else{ok(await p.evaluate(()=>state)==='play',g.id+' не тръгва');
        ok(await p.evaluate(()=>{const d=ctx.getImageData(0,0,cv.width,cv.height).data,s=new Set();for(let i=0;i<d.length;i+=4004)s.add(d[i]>>4<<8|d[i+1]>>4<<4|d[i+2]>>4);return s.size;})>12,g.id+' празен екран');
        await play(p,2600);await p.screenshot({path:path.join(SHOTS,lang+'-'+g.id+'.png')});
        if(await p.evaluate(()=>state)==='play'){if(await p.isVisible('#wok'))await p.click('#wok');await p.click('#pz');ok(await p.isVisible('#pause'),g.id+' няма пауза');
          const shot=()=>p.evaluate(()=>cv.toDataURL());await wait(900);const a=await shot();await wait(350);ok(a===await shot(),g.id+' не спира на пауза');
          await p.click('#pgo');await p.waitForFunction(()=>!paused,null,{timeout:5000}).catch(()=>ok(false,g.id+' не продължава след пауза'));}
        if(lang==='en'){const cy=await p.evaluate(()=>document.body.innerText.split('\n').filter(x=>CYR.test(x)));ok(!cy.length,g.id+' има български текст',cy);}
        await p.evaluate(()=>leave());}
      await wait(250);ok(await p.isVisible('#hub'),g.id+' не се връща в менюто');await clean(p,g.id+' грешка в играта');if(bad===b0)console.log('   ✓ '+g.name);}
    if(lang==='en'){const m=await p.evaluate(()=>[...MISS]);ok(!m.length,'непреведени надписи',m);}
    for(const s of ['#bShop','#bAch','#bDay','#bSet','#bMe']){await p.click(s);await wait(150);ok(await p.isVisible('#modal'),'не се отваря '+s);await p.evaluate(()=>closeModal());}
    await clean(p,'грешка в екраните');await p.context().close();}

  console.log('НИВА: всяко се отваря и победата се записва');{const p=await phone({set:{lang:'bg',snd:false,gfx:'lite'},st:{games:5}});
    for(const id of await p.evaluate(()=>GAMES.filter(g=>!g.ext).map(g=>g.id))){const r=await p.evaluate(async id=>{const g=GAMES.find(g=>g.id===id),n=PATH[id].length,o=[];pick(g);
        for(let i=0;i<n;i++){closeCard();playLevel(i);closeCard();if(state!=='play'||PLV!==i)o.push(i+1);try{G.update(.016);G.draw();}catch(e){o.push(i+1+' '+e.message);}if(i%20===0)await new Promise(requestAnimationFrame);}
        playLevel(0);const [,st,a]=PATH[id][0];RUN[st]=a;gameOver(st==='score'?a:1,'',1,true);const star=SAVE.path[id][0],next=PLV;goHub();return {n,o,star,next};},id);
      ok(!r.o.length,id+' нива с грешка',r.o);ok(r.star>=1&&r.next===1,id+' победата не дава звезда и следващо ниво',r);}
    await clean(p,'грешка при нивата');
    // „Пътека 10“: пътят от всяко ниво се минава по истинските правила
    await p.evaluate(()=>playGame('path10_'));await wait(900);const f=p.frames().find(f=>f!==p.mainFrame());
    const b=await f.evaluate(()=>{const o=[];LEVELS.forEach((l,i)=>{load(i);$('wintro').hidden=true;for(const c of l.s.slice(1)){go(c,true);if(!$('pick').hidden)$('nums').children[l.q[c]-1].click();}if(!solved())o.push(i+1);});return {n:LEVELS.length,o,errors};});
    ok(b.n===100&&!b.o.length&&!b.errors.length,'Пътека 10: нива без решение',b);await p.context().close();}

  console.log('ОБЩА ЛЕНТА И ПАУЗА: „Пътека 10“ и „Приятели“');{const p=await phone({set:{lang:'bg',snd:true},st:{games:5}},{more:{p10:{li:4,stars:{0:3},sw:{0:1}},mg_friends:{done:{0:3},own:[0],seen:true}}});
    const fr=()=>p.frames().find(f=>f!==p.mainFrame()),hud=()=>p.textContent('#hud');
    await p.evaluate(()=>playGame('path10_'));await wait(900);ok(/Ниво 5/.test(await hud()),'Пътека 10: лентата не показва нивото',await hud());
    await fr().evaluate(()=>go(L().s[1],true));await p.click('#pz');ok(await p.isVisible('#pause'),'Пътека 10 няма пауза');
    ok(/се пази/.test(await p.textContent('#pinfo')),'Пътека 10: паузата не казва, че нивото се пази');await p.click('#pout');await wait(400);await p.evaluate(()=>playGame('path10_'));await wait(900);ok(await fr().evaluate(()=>li===4&&path.length===2),'Пътека 10: започнатото ниво не се пази');await p.click('#pz');
    await p.click('#snd');ok(await fr().evaluate(()=>snd)===false,'звукът от паузата не стига до Пътека 10');await p.click('#snd');
    await p.click('#prst');ok(await fr().evaluate(()=>path.length)===1&&!await p.isVisible('#pause'),'Пътека 10: „Отначало“ не връща нивото');
    await fr().evaluate(()=>{for(const c of L().s.slice(1)){go(c,true);if(!$('pick').hidden)$('nums').children[L().q[c]-1].click();}});await fr().waitForFunction(()=>!$('winp').hidden);
    await p.click('#pz');await wait(4500);ok(await fr().evaluate(()=>li)===4,'Пътека 10: на пауза минава само на следващото ниво');
    await p.click('#pgo');await fr().waitForFunction(()=>li===5,null,{timeout:6000}).catch(()=>ok(false,'Пътека 10: след пауза не продължава нататък'));ok(/Ниво 6/.test(await hud()),'Пътека 10: лентата не се обновява',await hud());
    await p.click('#pz');await p.click('#pmenu');ok(await fr().isVisible('#map'),'Пътека 10: „Нива и режими“ не отваря нивата');
    await p.goBack();ok(await p.isVisible('#pause'),'Пътека 10: „назад“ на телефона не прави пауза');await p.click('#pout');ok(await p.isVisible('#hub'),'Пътека 10: не излиза от паузата');await wait(400);
    await p.evaluate(()=>playGame('friends_'));await wait(900);await p.click('#pz');ok(await p.isVisible('#pause')&&!await p.isVisible('#prst')&&!await p.isVisible('#pmenu'),'Приятели: паузата в менюто не е наред');await p.click('#pgo');ok(!await p.isVisible('#pause')&&await fr().evaluate(()=>!!document.querySelector('#hero .hero')),'Приятели: в менюто не е истинският Топчо');
    await fr().click('#play');await wait(300);ok(/Ниво 2/.test(await hud())&&await p.isVisible('#pz'),'Приятели: лентата не показва нивото',await hud());
    await fr().evaluate(()=>set(G.sol[0],2));const sec=()=>fr().evaluate(()=>Date.now()-G.t0),t0=await sec();await p.click('#pz');await wait(2500);await p.click('#pgo');ok(await sec()-t0<1500,'Приятели: времето тече на пауза');
    await p.click('#pz');await p.click('#pout');await wait(400);await p.evaluate(()=>playGame('friends_'));await wait(900);await fr().click('#play');ok(await fr().evaluate(()=>G.m[G.sol[0]])===2,'Приятели: нивото не се пази след излизане от паузата');
    await p.click('#pz');await p.click('#prst');ok(await fr().evaluate(()=>foxes().length)===0,'Приятели: „Отначало“ не чисти дъската');
    ok(await p.evaluate(()=>$('hud').getBoundingClientRect().bottom<=EXT.getBoundingClientRect().top),'долният ред на лентата се крие зад играта');
    await p.click('#pz');await p.click('#pmenu');await wait(200);ok(await fr().isVisible('#home')&&!(await hud()).trim(),'Приятели: „Нива и режими“ не връща в менюто');
    await clean(p,'грешка в общата лента');await p.context().close();}

  console.log('ПЪРВИТЕ 30 СЕКУНДИ');{const p=await phone({set:{lang:'bg',snd:false}}),E=q=>p.evaluate(q=>G.__e(q),q),fr=()=>p.frames().find(f=>f!==p.mainFrame());await p.goto(url.replace('index.html','robot.html'));await p.waitForSelector('.card');
    await p.evaluate(()=>playGame('rhythm_'));await wait(7000);ok(await E('lives')===10&&await E('!!ask'),'Пулс: не чака първото докосване');await E('onDown(laneX(ask.lane))');await wait(300);ok(await E('hits')===1&&!await E('!!ask'),'Пулс: не тръгва след докосване');await p.evaluate(()=>leave());await wait(300);
    await p.evaluate(()=>playGame('gravity_'));await wait(6000);ok(await E('hearts')===2&&await E('held'),'Наопаки: не чака първото докосване');await E('onDown()');await wait(500);ok(await E('hearts')===2&&!await E('held'),'Наопаки: не тръгва след докосване');await p.evaluate(()=>leave());await wait(300);
    await p.evaluate(()=>playGame('colors_'));const w=await E('(()=>{const o=[];for(let i=0;i<3;i++){addWall();o.push(walls[walls.length-1].seg.filter(v=>v!==9)[0]);}return o})()');ok(w.length===3&&await E('walls.slice(0,2).every(w=>w.seg.includes(0))&&walls[2].seg.includes(1)'),'Хамелеон: първите врати не са с твоя цвят',w);await E('walls[0].passed=walls[1].passed=true');await wait(200);ok(await E('cue')&&await p.evaluate(()=>!!TIP),'Хамелеон: няма съвет при първата смяна на цвят');await p.evaluate(()=>leave());await wait(300);
    await p.evaluate(()=>playGame('lights_'));await E('lvl=3,next()');ok(await E('ord&&want.length===3'),'Искри: трети кръг не е по ред');await E('show=0');await E('judge(want[1])');ok(await E('lives===2&&got.length===0&&!wrong.length'),'Искри: сбъркан ред не се брои правилно');await E('judge(want[0]),judge(want[1]),judge(want[2])');ok(await E('lvl')===4,'Искри: верният ред не минава кръга');await p.evaluate(()=>leave());await wait(300);
    await p.evaluate(()=>playGame('path10_'));await wait(900);ok(await fr().evaluate(()=>$('wintro').hidden&&document.querySelectorAll('.c.next').length===1&&+document.querySelector('.c.next').dataset.i===L().s[1]),'Пътека 10: ниво 1 не води');await p.evaluate(()=>leave());await wait(300);
    await p.evaluate(()=>playGame('friends_'));await wait(900);ok(await fr().evaluate(()=>!!G&&G.tut),'Приятели: новият играч не влиза в урока');await p.evaluate(()=>leave());await wait(400);
    await p.click('#bSet');await p.evaluate(()=>closeModal());await wait(400);ok(await p.evaluate(()=>!(history.state&&history.state.mg)),'след затворен прозорец „назад“ не прави нищо първия път');
    await p.click('#bSet');await p.evaluate(()=>{closeModal();playGame('sheep_');});await wait(500);await p.goBack();ok(await p.isVisible('#pause'),'„назад“ в игра не прави пауза');
    await clean(p,'грешка в първите 30 секунди');await p.context().close();}

  {const p=await phone({set:{lang:'bg'},st:{games:7}});const U={'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Version/18.0 Mobile/15E148 Safari/604.1':'ios','Mozilla/5.0 (Linux; Android 15; wv) AppleWebKit/537.36 Chrome/143.0 Mobile Safari/537.36 [FB_IAB/Orca-Android;FBAV/500.0]':'app','Mozilla/5.0 (Linux; Android 15) AppleWebKit/537.36 Chrome/143.0 Mobile Safari/537.36':'any'};
    for(const u in U)ok(await p.evaluate(u=>whereAmI(u,false),u)===U[u],'не разпознава браузъра',u);ok(await p.evaluate(()=>whereAmI('iPhone',true))==='any','iPhone от началния екран получава излишно предупреждение');
    await wait(1500);ok(await p.evaluate(()=>LOG.some(x=>/защитен запис/.test(x))&&SAVE.bkAsked==='any'),'играта не моли браузъра да пази записа');await p.context().close();}

  console.log('ЕКРАНИ: всеки прозорец се отваря и има съдържание');
  for(const lang of ['bg','en']){const p=await phone({coins:5000,set:{lang,snd:false},st:{games:30},path:{sand_:Array(12).fill(3),flow_:Array(12).fill(3)}});
    const r=await p.evaluate(async lang=>{const o=[],z=ms=>new Promise(r=>setTimeout(r,ms)),see=async(n,f)=>{try{f();await z(40);const t=$('mbox').innerText.trim();if($('modal').style.display!=='flex'||t.length<15)o.push(n+': празен');if(lang==='en'&&/[а-я]{4}/i.test(t.replace(/БГ|български/g,'')))o.push(n+': български текст '+t.match(/[а-яА-Я ]{4,40}/)[0]);}catch(e){o.push(n+': '+e.message);}};
      for(const [n,f] of [['награда',showDaily],['постижения',()=>$('bAch').onclick()],['настройки',settings],['поверителност',privOpen],['копие',backupOpen],['какво ново',newsOpen],['стари версии',()=>$('oldV')&&$('oldV').onclick()],['създатели',creditsOpen],['дом',()=>openHome()],['рафт',()=>openShelf()],['нулиране',()=>{settings();$('sRst').onclick();}]])await see(n,f);
      for(const g of GAMES)if(!g.ext)await see('как се играе '+g.id,()=>showHow(g));
      $('bShop').onclick();await z(50);const seen=new Set();for(let k=0;k<60;k++){const b=[...$('mbox').querySelectorAll('button')].find(b=>!seen.has(b.textContent+[...b.attributes].map(a=>a.value))&&b.id!=='mclose'&&!/Сподели|Share|снимка|photo/i.test(b.textContent+b.id));if(!b)break;seen.add(b.textContent+[...b.attributes].map(a=>a.value));try{b.click();}catch(e){o.push('гардероб: '+e.message);}if($('modal').style.display!=='flex')$('bShop').onclick();}
      closeModal();$('errbtn').onclick();if($('errtxt').innerText.length<50)o.push('доклад празен');$('errclose').onclick();return o;},lang);
    ok(!r.length,'екрани '+lang,r);await clean(p,'грешка в екраните '+lang);
    /* втори шанс в игрите, които го имат */
    const c=await p.evaluate(async()=>{const o=[];for(const id of ['meadow_','crowd_','guard_','volley_']){goHub();pick(GAMES.find(g=>g.id===id));playLevel(3);closeCard();await new Promise(r=>setTimeout(r,300));const S=G.peek().S;S.moved=1;S.hp=0;S.n=0;S.d=S.end;S.over=id==='volley_'?'wall':'lose';await new Promise(r=>setTimeout(r,2600));o.push(id+state);}goHub();return o;});await clean(p,'грешка при загуба '+c);await p.context().close();}
  console.log('РОБОТИ В ИГРАТА: стигат ли се целите на най-трудните нива');
  for(const id in BOTS){const p=await phone({set:{lang:'bg',snd:false,gfx:'lite'},st:{games:5}});await p.goto(url.replace('index.html','robot.html'));await p.waitForSelector('.card');
    const r=await p.evaluate(botRun,[id,BOTS[id].toString(),id==='blocks_'||id==='numbers_'?8:3,90]),fail=[],hard=[];
    for(const [st,x] of Object.entries(r)){if(x.err||x.best<x.one)fail.push(st+' ниво '+x.level+': '+(x.err||x.best+' от '+x.one));else if(x.best<x.three)hard.push(st+' '+x.best+' от '+x.three);}
    ok(!fail.length,id+' цел за ★, която роботът не стига',fail);console.log('   '+id+' цели: '+Object.keys(r).length+(hard.length?' (за ★★★ непроверени: '+hard.join(', ')+')':''));
    await clean(p,id+' грешка при робота');await p.context().close();}

  console.log('ЗАПИС');{const p=await phone({coins:777,set:{lang:'bg'},st:{games:5},path:{orbit_:[3,2,1]},top:{hat:1}},{more:{p10:{li:4,stars:{0:3,1:2}},mg_friends:{done:{0:3},own:[0]}}});
    const st=()=>p.evaluate(()=>[SAVE.coins,SAVE.path.orbit_,JSON.parse(localStorage.getItem('p10')).stars[1],JSON.parse(localStorage.getItem('mg_friends')).done[0]]),want=JSON.stringify([777,[3,2,1],2,3]);
    await p.reload();await p.waitForSelector('.card');ok(JSON.stringify(await st())===want,'старият напредък се губи',await st());
    const code=await p.evaluate(()=>bkEnc());await p.evaluate(()=>{for(const k of bkKeys())localStorage.removeItem(k);localStorage.setItem('mg_save','{"coins":1,"set":{"lang":"bg"},"ward":1}');location.reload();});await wait(400);await p.waitForSelector('.card');
    await p.evaluate(()=>backupOpen());await p.fill('#bkIn',code);await p.evaluate(()=>{$('bkGo').onclick();$('bkGo').onclick();});await wait(400);await p.waitForSelector('.card');
    ok(JSON.stringify(await st())===want,'„Копие на прогреса“ не връща всичко',await st());await clean(p,'грешка при записа');await p.context().close();
    const n=await phone(null);await n.click('#bCont');await wait(500);ok(await n.evaluate(()=>GM.id==='sand_'&&PLV===0&&state==='play'),'новият играч не влиза в ниво 1 на Пясъчко');await clean(n,'грешка при нов играч');await n.context().close();}

  console.log('БЕЗ ИНТЕРНЕТ');{const p=await phone({set:{lang:'bg'}},{sw:'allow'});await p.waitForFunction(()=>navigator.serviceWorker.controller,null,{timeout:20000});await p.context().setOffline(true);await p.reload();await p.waitForSelector('.card');
    ok(await p.locator('.card').count()===20,'менюто не се отваря');for(const id of ['sand_','path10_','friends_']){await p.evaluate(id=>playGame(id),id);await wait(900);const f=p.frames().find(f=>f!==p.mainFrame());ok(id==='sand_'?await p.evaluate(()=>state)==='play':f&&await f.evaluate(()=>typeof DATA==='object'||typeof LEVELS==='object'),id+' не тръгва');await p.evaluate(()=>leave());await wait(200);}
    await p.context().close();}

  console.log('ПОПРАВЕНИ ГРЕШКИ (да не се върнат)');{
    {const c=await phone({set:{lang:'en',snd:false},st:{games:5,days:6},cup:[],dayIdx:6,lastDay:'2020-1-1',coins:9000}),E=(f,a)=>c.evaluate(f,a),vis=s=>c.isVisible(s);
    await E(()=>settings());await c.click('#sRep');ok(await c.textContent('#errcopy')==='Copy','докладът на английски е с български бутони');await c.goBack();await wait(200);ok(c.url()===url&&!await vis('#errpanel')&&await vis('#sRep'),'„назад“ от доклада не връща в настройките');
    await E(()=>sub(creditsOpen));await c.goBack();await wait(200);ok(await vis('#sRep'),'„назад“ от подекран не връща в настройките');await c.goBack();await wait(700);ok(!await vis('#modal')&&c.url()===url,'„назад“ от настройките не връща в лобито');
    await E(()=>showDaily());await c.click('#claim');ok(await E(()=>document.querySelectorAll('.week .done').length)===7&&await vis('#seeCup'),'7-ият подарък: дните или специалната награда не личат');await c.click('#seeCup');ok(await E(()=>CAT_)==='hat','наградата не се отваря в гардероба');
    await E(()=>{document.querySelector('.reel').scrollLeft=9999;});await c.locator('[data-my]').last().click();ok(await E(()=>document.querySelector('.reel').scrollLeft)>300&&!/[а-я]/i.test(await c.textContent('.say')),'гардероб: лентата се връща или Топчо говори на български');
    await E(()=>closeModal());ok(await E(()=>{const k=bkEnc();return !!bkDec(k.slice(0,40)+'\n '+k.slice(40));}),'код за копие на два реда не се приема');
    ok(await E(()=>{const D=Date;HUBDAY='вчера';newDay();return HUBDAY===today();}),'лобито не се сменя с новия ден');
    ok(await E(()=>{pick(GAMES.find(g=>g.id==='rhythm_'));PLV=2;RUN={coins:0,bonus:0};statMax('combo',9);pathFlow();statMax('combo',10);const a=RUN[PATH.rhythm_[PLV][1]]||0;statMax('combo',1);statMax('combo',2);return a<=1&&(RUN.combo||0)<=2;}),'поредицата се пренася в новото ниво');
    /* започнатото ниво се пази */
    await E(()=>leave());await wait(300);{const r=await E(()=>{pick(GAMES.find(g=>g.id==='flow_'));playLevel(11);const q=()=>JSON.stringify(G.snap().s);G.load({...{lv:0}});const S=G.peek?G.peek():0;for(let x=30;x<380&&!G.snap();x+=40)G.onDown(x,V.H*.62);const a=q();leave();pick(GAMES.find(g=>g.id==='flow_'));playLevel(11);return [!!a,a===q()];});ok(r[0]&&r[1],'„Подреди“: започнатото ниво не се пази',r);}
    await E(()=>leave());await wait(300);await E(()=>{pick(GAMES.find(g=>g.id==='pairs_'));playLevel(0);RUN.pstreak=6;statMax('pstars',3);pathCheck(false);});ok(await E(()=>PLV)===0,'„Близнаци“: една дъска минава няколко нива');await E(()=>gameOver(100,'',3,true));ok(await E(()=>PLV===1&&state==='play'),'„Близнаци“: след победа не идва следващото ниво');
    await E(()=>{leave();pick(GAMES.find(g=>g.id==='quiz_'));playLevel(2);gameOver(0,'',undefined,true);});ok(await E(()=>OVER_OK)===false,'„Мозъчна атака“: радост при 0 верни');await clean(c,'грешка в поправките от 8.8');await c.context().close();}
    {const c=await phone({set:{lang:'bg',snd:false},st:{games:5}});// видеокарта, която прескача multiply
    const v=await c.evaluate(()=>{const G=HTMLCanvasElement.prototype.getContext,F=CanvasRenderingContext2D.prototype.fill;HTMLCanvasElement.prototype.getContext=function(t,o){const x=G.call(this,t,o);x.cpu=!!(o&&o.willReadFrequently);return x;};
      CanvasRenderingContext2D.prototype.fill=function(...a){if(!this.cpu&&this.globalCompositeOperation==='multiply')return;F.apply(this,a);};
      SPR.clear();return ['#ff6a4d','#ffcf33'].map(q=>{small(100,100,16,q);const k=[...SPR.keys()].find(k=>k.startsWith('sm'+q)),s=SPR.get(k),d=G.call(s,'2d').getImageData(s.width*.68|0,s.height*.62|0,1,1).data;return d[0]-d[2];});});
    ok(v.every(x=>x>50),'„Подреди“: жълтите и червените топчета са сиви на някои телефони',v);await c.context().close();}
    let p=await phone({set:{lang:'bg'},st:{games:5},path:{rhythm_:Array(34).fill(1)}});await p.evaluate(()=>playGame('rhythm_'));await wait(12000);await p.click('#wok');await wait(1500);
    ok(await p.evaluate(()=>state)==='play','„Пулс“, нов свят: песента тече зад картичката и нивото се губи');await p.context().close();
    broken='/friends.html';p=await phone({set:{lang:'bg'}},{sw:'allow'});await p.waitForFunction(()=>navigator.serviceWorker.controller,null,{timeout:20000}).catch(()=>{});broken=null;await p.goto(url.replace('index','friends'));
    ok(await p.evaluate(()=>typeof DATA==='object'),'временна грешка при качване остава запомнена на телефона до следващата версия');await p.context().close();
    p=await phone({set:{lang:'bg'},st:{games:5}});await p.evaluate(()=>{playGame('sheep_');toast('едно');toast('две');leave();window.seen=new Set();setInterval(()=>seen.add($('toast').textContent),20);});await wait(5500);
    ok(await p.evaluate(()=>seen.has('едно')&&seen.has('две')),'две съобщения след игра: вижда се само последното');
    await p.evaluate(()=>{SAVE.coins=100;SAVE.ach=Object.fromEntries(ACH.map(a=>[a.id,1]));persist();localStorage.setItem('mg_friends',JSON.stringify({done:Object.fromEntries(Array.from({length:50},(_,i)=>[i,3])),own:[0]}));playGame('friends_');});await wait(1200);
    await p.frames().find(f=>f!==p.mainFrame()).evaluate(()=>pay(250));await wait(300);await p.evaluate(()=>leave());ok(await p.evaluate(()=>SAVE.coins===150&&JSON.parse(localStorage.getItem('mg_save')).coins===150),'покупка в „Приятели“ с още неполучени монети излиза по-евтино');
    const q=await p.context().newPage();await q.goto(url);await q.waitForSelector('.card');await p.evaluate(()=>{SAVE.coins=900;persist();});await wait(300);await q.evaluate(()=>persist());await p.reload();await p.waitForSelector('.card');
    ok(await p.evaluate(()=>SAVE.coins)===900,'играта, отворена на две места: старият екран изтрива новия напредък');await p.context().close();
    for(const [kind,init,want] of [['blocked',()=>{Storage.prototype.setItem=()=>{throw new Error('забранено')}},/не позволява запис/],['bad',()=>{if(!sessionStorage.getItem('t')){sessionStorage.setItem('t','1');localStorage.setItem('mg_save','{счупен')}},/не се чете/]]){
      const c=await browser.newContext({serviceWorkers:'block',locale:'bg-BG'}),w=await c.newPage();await w.addInitScript(init);await w.goto(url);
      ok(await w.waitForFunction(r=>new RegExp(r).test(document.getElementById('toast').textContent),want.source,{timeout:12000}).then(()=>true,()=>false),'няма предупреждение за запис: '+kind);
      if(kind==='bad')ok(await w.evaluate(()=>localStorage.getItem('topcho_bad'))==='{счупен','повреденият запис не е запазен настрана');await c.close();}}

  {const p=await phone({set:{lang:'bg',snd:false},st:{games:5}});
    for(const id of ['numbers_','words_','blocks_']){const snap=()=>p.evaluate(()=>{const {run,...s}=store.get('psave',{});return PLV+JSON.stringify(s);});
      await p.evaluate(id=>playGame(id),id);await wait(600);if(id==='numbers_')for(const k of ['ArrowLeft','ArrowDown','ArrowRight','ArrowUp']){await p.keyboard.press(k);await wait(300);}
      if(id==='blocks_')await p.evaluate(()=>{G.onDown(0,V.H-30);});
      const a=await snap();await p.evaluate(()=>leave());await p.reload();await p.waitForSelector('.card');await p.evaluate(id=>playGame(id),id);await wait(600);
      ok(a.length>5&&a===await snap(),id+' нивото не се пази след излизане',a.slice(0,80));await p.evaluate(()=>{gameOver(0,'');});ok(await p.evaluate(()=>!store.get('psave',null)),id+' свършено ниво остава запазено');await p.evaluate(()=>leave());await wait(400);}
    await clean(p,'грешка при записа на ниво');await p.context().close();}

  await browser.close();server.close();
  console.log('\n'+(bad?'ИМА ПРОБЛЕМИ: '+bad:'ВСИЧКО Е НАРЕД')+' · '+Math.round((Date.now()-T0)/1000)+' сек');process.exit(bad?1:0);
})().catch(e=>{console.log('ПРОВЕРКАТА СПРЯ: '+e.stack);process.exit(1);});
