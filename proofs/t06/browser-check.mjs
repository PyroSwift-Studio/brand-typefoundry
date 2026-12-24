// Node 22+; Chromium debugging pipe with a disposable profile, no TCP socket.
// Usage: node browser-check.mjs /path/to/chrome public.html private.html
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
import {spawn} from 'node:child_process';
import {mkdtemp, rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
const [chrome,...files]=process.argv.slice(2);
assert.equal(files.length,2);
const profile=await mkdtemp(join(tmpdir(),'typefoundry-browser-'));
const proc=spawn(chrome,['--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--remote-debugging-pipe','--user-data-dir='+profile,'about:blank'],{stdio:['ignore','ignore','inherit','pipe','pipe']});
let serial=0; const pending=new Map(); let requests=[], buffer='';
proc.stdio[4].setEncoding('utf8');
proc.stdio[4].on('data',chunk=>{
  buffer+=chunk;
  let split;
  while((split=buffer.indexOf('\0'))>=0){
    const m=JSON.parse(buffer.slice(0,split));buffer=buffer.slice(split+1);
    if(m.id){const cb=pending.get(m.id);pending.delete(m.id);if(m.error)cb.reject(m.error);else cb.resolve(m.result);}
    if(m.method==='Network.requestWillBeSent')requests.push(m.params.request.url);
  }
});
proc.on('exit',code=>{for(const cb of pending.values())cb.reject(new Error('Chrome exit '+code));});
let sessionId;
const send=(method,params={},browser=false)=>new Promise((resolve,reject)=>{
  const id=++serial;pending.set(id,{resolve,reject});proc.stdio[3].write(JSON.stringify({id,method,params,...(!browser&&sessionId?{sessionId}:{})})+'\0');
});
const list=await send('Target.getTargets',{},true);
const target=list.targetInfos.find(p=>p.type==='page');
sessionId=(await send('Target.attachToTarget',{targetId:target.targetId,flatten:true},true)).sessionId;
async function evaluate(expression){
  const r=await send('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});
  assert(!r.exceptionDetails,JSON.stringify(r.exceptionDetails)); return r.result.value;
}
const coverage=Array.from({length:95},(_,i)=>String.fromCharCode(32+i)).join('')+'\u00a0£¥°·×÷–—‘’“”•…€−→';
await send('Page.enable');
await send('Network.enable');
await send('Network.emulateNetworkConditions',{offline:true,latency:0,downloadThroughput:0,uploadThroughput:0});
for (let i=0;i<files.length;i++){
  requests=[];
  await send('Page.navigate',{url:pathToFileURL(files[i]).href});
  for(let attempt=0;attempt<100;attempt++){
    if(await evaluate('document.readyState==="complete"&&document.title.includes("Working specimen")'))break;
    await new Promise(r=>setTimeout(r,100));
  }
  const fonts=await evaluate(`(async()=>{
    const text=${JSON.stringify(coverage)};
    const expected=['Fold','Field'];
    const loaded=[];
    for(const f of expected){
      const faces=await document.fonts.load('400 24px '+f,text);
      loaded.push({family:f, count:faces.length, statuses:faces.map(a=>a.status), check:document.fonts.check('400 24px '+f,text)});
    }
    await document.fonts.ready;
    const c=document.createElement('canvas').getContext('2d');
    const widths={};
    for(const f of [...expected,'monospace']){
      c.font='24px '+f; widths[f]=c.measureText(text).width;
    }
    return {loaded,widths,faceCount:document.fonts.size,images:[...document.images].every(x=>x.complete&&x.naturalWidth>0),count:document.images.length};
  })()`);
  if(i===0)assert.equal(fonts.faceCount,0);
  else{
    assert.equal(fonts.faceCount,2);
    for(const face of fonts.loaded){assert.equal(face.count,1);assert.deepEqual(face.statuses,['loaded']);assert.equal(face.check,true);}
    assert.notEqual(fonts.widths.Fold,fonts.widths.Field);
    assert.notEqual(fonts.widths.Field,fonts.widths.monospace);
  }
  assert(fonts.images);
  await evaluate('document.querySelectorAll("details").forEach(x=>x.open=true)');
  const layouts=[];
  for(const width of [375,1280]){
    await send('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:false});
    const layout=await evaluate('({viewport:innerWidth,scroll:document.documentElement.scrollWidth,body:document.body.scrollWidth})');
    assert.equal(layout.viewport,width);
    assert(layout.scroll<=width && layout.body<=width,JSON.stringify(layout));
    layouts.push(layout);
  }
  const external=requests.filter(u=>/^https?:/i.test(u));
  assert.equal(external.length,0);
  console.log(JSON.stringify({lane:i===0?'public':'owner private',fonts,layouts,externalRequests:external.length,offline:true}));
}
const exited=new Promise(r=>proc.once('exit',r));
await send('Browser.close',{},true);
await exited;
await rm(profile,{recursive:true,force:true});
