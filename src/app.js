'use strict';
const $ = s => document.querySelector(s), modal = $('dialog');
const esc = x => String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
let en = false, storageOK = true;
const T = (zh,english) => en ? english : zh;
const text = (id,value) => $('#'+id).textContent = value;
const memory = new Map();
function get(key) {
  if(memory.has(key)) return memory.get(key);
  try { return JSON.parse(localStorage.getItem(key)); }
  catch { storageOK=false; return null; }
}
function put(key,value) {
  memory.set(key,value);
  try { localStorage.setItem(key,JSON.stringify(value)); }
  catch { storageOK=false; }
}
en = get('dish-en')===true;
let roots=[], db, busy=false, failed=false, demo=true, temporary=false;
let samples=[], library=[], shown=[], page=0, time=0;
const colors=['#97f5cf','#ffdb80','#b9ef8c','#ecb8ff'], pos=[2.7,33.8,65.8,97.7];
const age = p => p.days ?? Math.max(0,Math.floor((Date.now()-(p.opened||p.file.lastModified||Date.now()))/86400000));
const level = n => n>=90?3:n>=14?2:n>=3?1:0;
const stage = n => T(['干净','霉斑','发霉','新文明'],['Clear','Spots','Mold','Civilization'])[n];
const joke = n => T(['无菌操作很成功。','明天一定读。','菌群比我的实验结果稳定。','它们已经发表了自己的论文。'],
 ['Spotless. For now.','Tomorrow. Definitely.','More stable than my results.','They published their own paper.'])[n];
const plate = n => '<span class="sprite plate" style="--x:'+pos[n]+'%"></span>';
function resetDemo(){
  time=0;
  samples=['Cohort.pdf','Sleep.pdf','Review.pdf','Final_v8.pdf'].map((path,id)=>({path,id,days:[0,3,14,90][id]}));
}
function record(file,path,root){
  const key='dish-v1:'+JSON.stringify([path,file.size,file.lastModified]);
  const rec=get(key)||{};
  return {file,path,root,key,opened:Number(rec.opened)||0,done:!!rec.done};
}
function save(p){
  if(p.key) put(p.key,{opened:p.opened,done:p.done});
}
function labels(){
  document.documentElement.lang=en?'en':'zh-CN';
  for(const [id,zh,english] of [
    ['title','论文培养皿','Petri Dish'],['lang','English','中文'],['report','实验报告','Report'],
    ['random','⚄ 随机抢救一篇','⚄ Rescue one'],['folder','＋ 添加文件夹','＋ Remember folder'],
    ['temp','临时选文件夹','Open folder once'],['files','选择 PDF','Select PDFs'],
    ['sync','扫描全部','Scan all'],['reset','↺ 重置','↺ Reset'],['closeBtn','返回实验室','Back to lab'],
    ['notice','包含子目录。文件仅在本机处理。首次以修改时间估算，打开重新计时，读完需手动标记。临时选择不记住目录。','Includes subfolders. Local processing only. Age starts at modification time and resets on open. Mark finished separately. Temporary selections are not remembered.']
  ]) text(id,T(zh,english));
  $('#folder').hidden=!window.showDirectoryPicker;
  $('#q').placeholder=T('搜索文件名或目录','Search files or folders');
  $('#scope').ariaLabel=T('论文目录','Folder');
  $('#filter').ariaLabel=T('阅读状态','Reading status');
  const filter=$('#filter'), previous=filter.value;
  filter.replaceChildren(...[T('全部','All'),T('未读','Unread'),T('已读','Finished')].map((s,i)=>new Option(s,String(i))));
  filter.value=previous||'0';
  document.querySelectorAll('[data-n]').forEach(b=>b.textContent='＋'+b.dataset.n+T(' 天','d'));
  directories();
}
function directories(){
  text('summary',T('目录管理与说明','Folders & help')+' · '+roots.length);
  $('#sync').hidden=!roots.length;
  $('#dirs').innerHTML=roots.map((r,i)=>{
    let status=r.ask?T('需要授权或检查目录','Check access'):r.files?.length??'…';
    if(r.skips) status+=' · '+T('跳过 ','Skipped ')+r.skips;
    return '<div class="directory"><span>▣ '+esc(r.label)+' · '+status+'</span><button data-scan="'+i+'">'+(r.ask?T('恢复访问','Allow'):T('扫描','Scan'))+'</button><button data-remove="'+i+'">'+T('移除','Remove')+'</button></div>';
  }).join('');
  $('#dirs').inert=busy;
  let scope=$('#scope'), previous=scope.value;
  scope.replaceChildren(new Option(T('全部目录','All folders'),''),...roots.map(r=>new Option(r.label,r.id)));
  scope.value=roots.some(r=>r.id===previous)?previous:'';
}
function paint(message){
  const all=demo?samples:library, filter=$('#filter').value, scope=$('#scope').value;
  const term=$('#q').value.trim().toLowerCase();
  shown=demo?all:all.filter(p=>(temporary||!scope||p.root===scope)&&p.path.toLowerCase().includes(term)&&(filter==='0'||p.done===(filter==='2')));
  const pages=Math.max(1,Math.ceil(shown.length/12));
  page=Math.min(pages-1,Math.max(0,page));
  $('#filters').hidden=demo;
  $('#scope').hidden=temporary;
  $('#clock').hidden=!demo;
  $('#mode').hidden=demo&&!library.length&&!roots.length;
  text('mode',demo?T('返回文献库','Library'):T('模拟体验','Demo'));
  $('.scene b').textContent='● LAB 01　'+(demo?T('模拟体验','Demo'):temporary?T('临时选择','Temporary'):T('本地文献库','Library'));
  $('section').innerHTML=shown.slice(page*12,page*12+12).map((p,i)=>{
    const d=age(p),l=level(d);
    return '<button class="dish" data-i="'+(page*12+i)+'" title="'+esc(p.path)+'">'+plate(l)+'<strong>'+(p.fresh?'🆕 ':'')+esc(p.file?.name||p.path)+'</strong><span class="chip" style="--c:'+colors[l]+'">'+(p.done?'✓ ':'')+d+T(' 天 · ','d · ')+stage(l)+'</span></button>';
  }).join('')||'<p style="grid-column:1/-1;text-align:center">'+T('暂无匹配论文，请检查筛选条件或文件夹授权。','No papers. Check your filters or folder access.')+'</p>';
  $('#nav').hidden=pages<2;
  text('num',(page+1)+' / '+pages);
  $('#prev').disabled=page===0;
  $('#more').disabled=page===pages-1;
  $('#random').disabled=!shown.length;
  text('day',T('实验第 ','Day ')+(time+1)+T(' 天',''));
  text('count',T('总数 ','Total ')+all.length+T(' · 已读 ',' · Finished ')+all.filter(p=>p.done).length+T(' · 当前筛选 ',' · Filtered ')+shown.length);
  text('foot',demo?T('模拟数据 · 刷新后重置','Sample data · resets on reload'):T('本地处理 · 不上传 PDF','Local only · no PDF uploads'));
  $('#say').innerHTML='<small>'+T('猫博士 / DR. MEOW','DR. MEOW')+'</small>'+esc(message||(demo?joke(3):T('点一只培养皿，看看里面有什么。','Pick a dish to open a paper.')));
  if(!busy) text('status',[
    failed?T('目录记忆不可用，重新打开后请核对目录。','Folder storage unavailable. Check folders on restart.'):'',
    !storageOK?T('阅读记录可能仅本次有效。','Reading history may only last this session.'):'',
    !demo&&!temporary?T('新增 ','New ')+all.filter(p=>p.fresh).length+T(' 篇',''):'',
    roots.some(r=>r.ask)?T('部分目录需要恢复访问。','Some folders need permission.'):''
  ].filter(Boolean).join(' · '));
}
function show(html){
  $('#detail').innerHTML=html;
  if(!modal.open)modal.showModal();
  modal.scrollTop=0;
}
function inspect(p){
  const d=age(p),l=level(d);
  show(plate(l)+'<h2>'+esc(p.path)+'</h2><p>'+d+T(' 天 · ','d · ')+stage(l)+' · '+(p.done?T('已读','Finished'):p.opened?T('已打开','Opened'):T('未打开','Unopened'))+'</p><p>'+joke(l)+'</p><button class="mint" id="open">'+(demo?T('打开模拟论文','Read sample'):T('打开 PDF ↗','Open PDF ↗'))+'</button><button id="mark">'+(p.done?T('改为未读','Mark unread'):T('✓ 标记读完','✓ Mark finished'))+'</button><p id="error"></p>');
  const mark=()=>{
    p.done=!p.done;
    save(p);modal.close();
    paint(p.done?T('奖励你五分钟理直气壮的发呆。','Enjoy five minutes of guilt-free daydreaming.'):T('已放回未读清单。','Back on the reading list.'));
  };
  $('#mark').onclick=mark;
  $('#open').onclick=()=>{
    if(!demo){
      const tab=window.open('about:blank','_blank');
      if(!tab){text('error',T('请允许新窗口后重试。','Allow pop-ups and try again.'));return}
      try{
        tab.opener=null;
        const url=URL.createObjectURL(p.file.slice(0,p.file.size,'application/pdf'));
        tab.location.replace(url);
        setTimeout(()=>URL.revokeObjectURL(url),300000);
      }catch{tab.close();text('error',T('请重新扫描。','Scan again.'));return}
    }else p.days=0;
    p.opened=Date.now();save(p);paint(T('培养皿清理完成！','Dish cleared!'));
    if(!demo){inspect(p);return}
    show('<h2>'+T(demoTitles[p.id],['Lost research questions','Five more minutes','Does saving papers help?','The final draft'][p.id])+'</h2><p>'+T(abstracts[p.id],['Most graduates still remembered the preferred font.','Both groups woke up when their advisor called.','All 1,024 papers were saved. None were opened.','Final is a wish, not a version number.'][p.id])+'</p><button id="finish">'+T('标记读完','Mark finished')+'</button>');
    $('#finish').onclick=mark;
  };
}
$('#closeBtn').onclick=()=>modal.close();
$('section').onclick=e=>{const b=e.target.closest('button');if(b)inspect(shown[b.dataset.i])};
$('#report').onclick=()=>{
  const all=demo?samples:library;
  show('<h2>'+T('科研微生物报告','Lab report')+'</h2><p>'+esc($('#count').textContent)+' · '+T('打开过 ','Opened ')+all.filter(p=>p.opened).length+'</p>'+colors.map((c,i)=>'<p style="color:'+c+'">'+stage(i)+'　'+all.filter(p=>level(age(p))===i).length+'</p>').join('')+'<p>'+T('满 3 天长霉斑，14 天发霉，90 天诞生文明。仅供娱乐。','Spots at day 3, mold at day 14, civilization at day 90. Just for fun.')+'</p>');
};
$('#random').onclick=()=>{
  let pool=shown.filter(p=>!p.done&&age(p)>=3);
  if(!pool.length)pool=shown.filter(p=>!p.done);
  if(!pool.length)pool=shown;
  if(pool.length)inspect(pool[Math.floor(Math.random()*pool.length)]);
};
$('#lang').onclick=()=>{en=!en;put('dish-en',en);labels();paint()};
$('#mode').onclick=()=>{demo=!demo;page=0;paint()};
$('#clock').onclick=e=>{
  const n=Number(e.target.dataset.n);
  if(n&&demo){time+=n;samples.forEach(p=>p.days+=n);paint(joke(level(samples[3].days)))}
};
$('#reset').onclick=()=>{resetDemo();paint()};
$('#prev').onclick=()=>{page--;paint()};
$('#more').onclick=()=>{page++;paint()};
$('#q').oninput=$('#scope').onchange=$('#filter').onchange=()=>{page=0;paint()};
// Store directory handles and path snapshots, never PDF content.
function store(write=false){
  return new Promise((ok,no)=>{
    const tx=db.transaction('folders',write?'readwrite':'readonly'),s=tx.objectStore('folders');
    const req=write?s.put(roots.map(({id,label,h,paths})=>({id,label,h,paths})),'last'):s.get('last');
    tx.oncomplete=()=>ok(req.result);
    tx.onabort=()=>no(tx.error);
  });
}
function lock(value){
  busy=value;
  for(const id of ['folder','files','temp','sync','mode','lang'])$('#'+id).disabled=value;
  $('#dirs').inert=value;
  if(value)text('status',T('正在检查文件夹…','Checking folders…'));
}
async function read(r,manual){
  r.files=[];r.skips=0;r.ask=false;
  try{
    const perm=await r.h[manual?'requestPermission':'queryPermission']({mode:'read'});
    if(perm!=='granted'){r.ask=true;return}
    const before=r.paths?new Set(r.paths):null, paths=[];
    async function walk(dir,prefix){
      for await(const e of dir.values()){
        const path=prefix+'/'+e.name;
        try{
          if(e.kind==='directory')await walk(e,path);
          else if(/\.pdf$/i.test(e.name)){
            const file=await e.getFile();
            const paper=record(file,path,r.id);
            paper.fresh=!!before&&!before.has(path);
            paths.push(path);r.files.push(paper);
          }
        }catch(err){if(err.name==='NotAllowedError')throw err;r.skips++}
      }
    }
    await walk(r.h,r.label);
    r.paths=r.skips&&before?[...new Set([...before,...paths])]:paths;
  }catch{r.files=[];r.ask=true}
}
function load(items,temp){
  modal.close();
  temporary=temp;demo=false;page=0;
  library=items.sort((a,b)=>Number(b.fresh)-Number(a.fresh)||age(b)-age(a)||a.path.localeCompare(b.path));
  $('#filter').value='0';$('#scope').value='';$('#q').value='';
  directories();paint(T('找到 ','Found ')+library.length+T(' 篇论文。',' papers.'));
}
async function refresh(target=null){
  lock(true);
  try{
    await Promise.all((target??roots).map(r=>read(r,target!==null)));
    try{await store(true);failed=false}catch{failed=true}
    if(roots.some(r=>r.ask||r.skips))$('#opts').open=true;
  }finally{lock(false)}
  load(roots.flatMap(r=>r.files||[]),false);
}
$('#dirs').onclick=e=>{
  const d=e.target.dataset;
  if(busy)return;
  if(d.scan!=null)return refresh([roots[d.scan]]);
  if(d.remove!=null&&confirm(T('移除目录？不会删除 PDF。','Forget folder? PDFs stay on disk.'))){
    roots.splice(+d.remove,1);return refresh([]);
  }
};
$('#sync').onclick=()=>refresh();
$('#folder').onclick=async()=>{
  lock(true);
  try{
    const h=await window.showDirectoryPicker({mode:'read'});
    for(const r of roots){
      try{
        if(await r.h.isSameEntry(h)){r.h=h;return await refresh([r])}
        if(await r.h.resolve(h)!==null||await h.resolve(r.h)!==null){
          text('status',T('目录有重叠，请只添加上层目录。','Overlapping folders. Keep the parent only.'));return;
        }
      }catch{}
    }
    let label=h.name,i=1;
    while(roots.some(r=>r.label===label))label=h.name+' ('+(++i)+')';
    roots.push({label,h,paths:null,id:crypto.randomUUID()});
    await refresh([roots.at(-1)]);
  }catch(e){text('status',e.name==='AbortError'?'':T('无法添加，请尝试临时选择。','Try opening a folder once.'))}
  finally{lock(false)}
};
for(const [button,id] of [['temp','dir'],['files','pdf']]){
  $('#'+button).onclick=()=>$('#'+id).click();
  $('#'+id).onchange=e=>{
    const files=Array.from(e.target.files).filter(f=>/\.pdf$/i.test(f.name));
    e.target.value='';
    if(!files.length){text('status',T('没有找到 PDF。','No PDFs found.'));return}
    load(files.map(file=>record(file,file.webkitRelativePath||file.name,'')),true);
  };
}
async function boot(){
  resetDemo();labels();paint();
  if(!window.showDirectoryPicker)return;
  lock(true);
  try{
    db=await new Promise((ok,no)=>{
      const r=indexedDB.open('paper-dish-folder-v1',1);
      r.onupgradeneeded=()=>r.result.createObjectStore('folders');
      r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error);
    });
    const last=await store();
    roots=Array.isArray(last)?last:last?.h?[{...last,label:last.h.name,id:'old'}]:[];
    if(roots.length&&location.hash!=='#demo')return await refresh();
  }catch{failed=true}
  finally{lock(false);directories();paint()}
}
boot();
