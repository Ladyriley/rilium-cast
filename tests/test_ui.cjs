// State and form behavior tests; no browser or external packages required.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync('rilium_cast/ui.html','utf8'),script=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const sample=JSON.parse(fs.readFileSync('rilium_cast/examples/actors.json','utf8'));
function context(saved){
 const nodes={};
 class Element{get value(){return this._value||''}set value(v){this._value=String(v)}constructor(){this.value='';this.textContent='';this.children=[];this.disabled=false;this.handlers={}}append(o){this.children.push(o);if(!this.value)this.value=o.value}replaceChildren(){this.children=[];this.value=''}addEventListener(k,f){this.handlers[k]=f}click(){}}
 for(const id of [...html.matchAll(/id="([^"]+)"/g)].map(m=>m[1]))nodes[id]=new Element();
 let data=saved||null;
 const c=vm.createContext({document:{getElementById:id=>nodes[id],createElement:()=>new Element()},localStorage:{getItem:()=>data,setItem:(k,v)=>{data=v}},fetch:async url=>({ok:true,json:async()=>url.endsWith('/examples')?{actors:structuredClone(sample),script:'林舟：你好。'}:{valid:true}}),confirm:()=>true,Blob,URL,setTimeout,console});
 vm.runInContext(script,c);return {c,nodes,saved:()=>data};
}
const tick=()=>new Promise(r=>setImmediate(r));
(async()=>{
 const a=context();await tick();await tick();
 assert.equal(a.nodes.editActor.children.length,2,'example cast fills editor');
 assert.equal(a.nodes.f_name.value,sample[0].name);
 a.nodes.f_hair.value='changed hair';await a.nodes.saveActor.onclick();
 assert.equal(JSON.parse(a.nodes.actors.value)[0].identity.hair,'changed hair','form updates actor');
 assert.equal(JSON.parse(a.saved()).baseline[0].identity.hair,sample[0].identity.hair,'baseline preserved');
 await a.nodes.newActor.onclick();
 const values={name:'原创测试',id:'test-cast',age:'28',face:'oval',hair:'black',eyes:'brown',build:'tall',distinctive_features:'scar',wardrobe:'coat\nshirt',personality:'calm',voice:'low',movement:'slow',background:'archivist',negative_constraints:'keep scar',provenance:'original fictional adult'};
 for(const [key,value]of Object.entries(values))a.nodes['f_'+key].value=value;
 await a.nodes.saveActor.onclick();
 assert.equal(JSON.parse(a.nodes.actors.value).length,3,'new actor added');
 assert.equal(JSON.parse(a.nodes.actors.value)[2].wardrobe.length,2,'multiline wardrobe split');
 a.nodes.f_name.value='unfinished edit';a.nodes.f_name.handlers.input();
 const b=context(a.saved());await tick();await tick();
 assert.equal(JSON.parse(b.nodes.actors.value).length,3,'refresh restores actors');
 assert.equal(b.nodes.f_name.value,'unfinished edit','refresh restores unfinished form');
 assert.equal(vm.runInContext('editingId',b.c),'test-cast','refresh preserves edit target');
 const backup=JSON.parse(vm.runInContext('JSON.stringify(snapshot())',b.c));
 assert.equal(backup.baseline.length,2);assert.equal(backup.actors.length,3);
 console.log('PASS: form editing, actor creation, wardrobe lines, baseline retention, autosave and refresh recovery');
})().catch(e=>{console.error(e);process.exitCode=1});
