const fs=require('node:fs'),assert=require('node:assert/strict');
const els={},document={documentElement:{},querySelectorAll:()=>[],querySelector:k=>els[k]??={
  value:'',replaceChildren(){},showModal(){this.open=true},close(){this.open=false}
}},localStorage={getItem(){},setItem(){}},window={},Option=class{};
const html=fs.readFileSync('Paper-Dish.html','utf8');
assert.equal(html,fs.readFileSync('docs/index.html','utf8'));
assert(!/https?:\/\//.test(html));
const code=html.split('<script>')[1].split('</script>')[0];
eval(code+`
;(async()=>{
  assert.deepEqual([0,2,3,13,14,89,90].map(level),[0,0,1,1,2,2,3]);
  let cache;
  store=async()=>cache=roots.map(({label,h,paths,id})=>({label,h,paths,id}));
  const file=name=>({name,getFile:()=>({name,lastModified:100,size:3})});
  let data=Array.from({length:650},(_,i)=>file(i+'.PDF'));
  roots=['a','b','c'].map(label=>({id:label,label,h:{queryPermission:()=>label==='c'?'prompt':'granted',requestPermission:()=> 'granted',values:()=>label==='a'?data:[file('0.PDF')]}}));
  await refresh();
  assert.equal(library.length,651);
  roots=cache;data.push(file('new.pdf'),file('ignore.txt'));
  await refresh();
  assert.equal(library.length,652);assert.equal(library[0].fresh,true);
  assert.equal(roots[2].ask,true);
  roots[2].h.queryPermission=()=> 'granted';
  await refresh([roots[2]]);
  assert.equal(library.length,653);
  assert.equal(new Set(library.map(r=>r.key)).size,653);
  $('#scope').value='b';paint();assert.equal(shown.length,1);
  inspect(shown[0]);$('#mark').onclick();await refresh();
  assert.equal(library.filter(p=>p.done).length,1);
  data.shift();data[0]=file('renamed.pdf');await refresh();
  assert.equal(library.length,652);assert.equal(library[0].file.name,'renamed.pdf');
  $('#more').onclick();assert.equal(page,1);
  console.log('Passed: stages, 650+ papers, grants, rescan, rename, removal, same names, reading state and paging.');
})()`);
