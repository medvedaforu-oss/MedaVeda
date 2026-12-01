// Actual React 19 + DOM integration; navigation/Auth/native controls are test ports.
// All HTTP is loopback HTTPS with synthetic PDFs. Never serves the repository.
const fs=require('node:fs'),path=require('node:path'),https=require('node:https'),os=require('node:os');
const {execFileSync}=require('node:child_process');
const assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../../../..'),out=path.join(__dirname,process.argv[2]);
fs.mkdirSync(out);
const tmp=fs.mkdtempSync('/tmp/medveda-phase7-browser-');
const chrome=path.join(root,'build/website-session-navigation/chrome-headless-shell-linux64/chrome-headless-shell');
const playwright='/home/ganeshp8545/.vscode/extensions/vscjava.migrate-java-to-azure-1.24.0-linux-x64/node_modules/playwright/index.mjs';
const ts=require(path.join(root,'mobile-app/node_modules/typescript'));
const modules={};
for(const [name,rel] of Object.entries({'react':'react/cjs/react.production.js','react/jsx-runtime':'react/cjs/react-jsx-runtime.production.js','react-dom':'react-dom/cjs/react-dom.production.js','react-dom/client':'react-dom/cjs/react-dom-client.production.js','scheduler':'scheduler/cjs/scheduler.production.js'}))modules[name]=fs.readFileSync(path.join(root,'mobile-app/node_modules',rel),'utf8');
modules.viewer=ts.transpileModule(fs.readFileSync(path.join(root,'mobile-app/src/screens/pdf/PdfViewerScreen.web.tsx'),'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022,jsx:ts.JsxEmit.ReactJSX}}).outputText;
function pdf(label){
 const stream=`BT /F1 32 Tf 40 120 Td (PHASE 7 NOTE ${label}) Tj ET`;
 const objects=['<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Kids [3 0 R] /Count 1 >>','<< /Type /Page /Parent 2 0 R /MediaBox [0 0 400 200] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>','<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',`<< /Length ${Buffer.byteLength(stream)} >>\nstream\n${stream}\nendstream`];
 let s='%PDF-1.4\n',offsets=[0];objects.forEach((o,i)=>{offsets.push(Buffer.byteLength(s));s+=`${i+1} 0 obj\n${o}\nendobj\n`});const start=Buffer.byteLength(s);s+='xref\n0 6\n0000000000 65535 f \n'+offsets.slice(1).map(n=>String(n).padStart(10,'0')+' 00000 n \n').join('')+`trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n${start}\n%%EOF\n`;return s;
}
const app=`
const definitions=${JSON.stringify(modules)},cache={};
const audit=window.audit={params:{noteId:'A',pdfUrl:location.origin+'/A.pdf',title:'Title A'},owner:'alice',epoch:1,requests:[],listeners:new Set()};
function req(name){if(cache[name])return cache[name].exports;if(!(name in definitions))throw Error('Unexpected module '+name);const module={exports:{}};cache[name]=module;new Function('require','module','exports',definitions[name])(req,module,module.exports);return module.exports;}
const React=req('react'),ReactDOM=req('react-dom'),Client=req('react-dom/client');
const wrap=(tag,transform=p=>p)=>function(props){return React.createElement(tag,transform(props),props.children)};
const button=p=>({onClick:p.onPress,disabled:p.disabled,'aria-label':p.accessibilityLabel,style:p.style});
cache['react-native']={exports:{View:wrap('div',p=>({style:p.style})),Text:wrap('span'),TouchableOpacity:wrap('button',button),StyleSheet:{create:x=>x}}};
cache['@react-navigation/native']={exports:{useRoute:()=>({params:audit.params}),useNavigation:()=>({goBack:()=>history.back()})}};
cache['../../features/sharing/ContentShareButton']={exports:{__esModule:true,default:p=>React.createElement('div',{'data-share-id':p.id,'data-share-title':p.title},'Share '+p.id)}};
cache['../../components/ErrorState']={exports:{__esModule:true,default:p=>React.createElement('div',{'data-error':true},p.message,React.createElement('button',{onClick:p.onRetry,disabled:p.busy},'Retry'))}};
cache['../../services/authState']={exports:{getCurrentUser:()=>audit.owner?{id:audit.owner}:null,getAuthEpoch:()=>audit.epoch}};
cache['../../services/secureNotesService']={exports:{getSecureNoteUrl:id=>new Promise((resolve,reject)=>audit.requests.push({id,resolve,reject}))}};
cache['../../config/supabase']={exports:{supabase:{auth:{onAuthStateChange(fn){audit.listeners.add(fn);return {data:{subscription:{unsubscribe(){audit.listeners.delete(fn)}}}}}}}}};
const Screen=req('viewer').default,root=Client.createRoot(document.getElementById('root'));
audit.render=()=>ReactDOM.flushSync(()=>root.render(React.createElement(Screen)));
audit.navigate=(id,url=location.origin+'/'+id+'.pdf')=>{audit.params={noteId:id,pdfUrl:url,title:'Title '+id};history.pushState(audit.params,'','?doc='+id);audit.render()};
window.onpopstate=e=>{if(e.state){audit.params=e.state;audit.render()}};
audit.auth=owner=>{audit.owner=owner;audit.epoch++;ReactDOM.flushSync(()=>{for(const fn of audit.listeners)fn('SIGNED_IN',owner?{user:{id:owner}}:null)})};
audit.unmount=()=>ReactDOM.flushSync(()=>root.unmount());
history.replaceState(audit.params,'','?doc=A');audit.render();
`;
let server,browser;const results=[],requests=[],errors=[],external=[];
(async()=>{
 try{
  execFileSync('openssl',['req','-x509','-newkey','rsa:2048','-nodes','-keyout',path.join(tmp,'key.pem'),'-out',path.join(tmp,'cert.pem'),'-days','1','-subj','/CN=localhost'],{stdio:'ignore'});
  server=https.createServer({key:fs.readFileSync(path.join(tmp,'key.pem')),cert:fs.readFileSync(path.join(tmp,'cert.pem'))},(req,res)=>{
   const p=new URL(req.url,'https://localhost').pathname;requests.push(p);
   if(p==='/'){res.setHeader('Content-Type','text/html');res.end('<!doctype html><style>html,body,#root{height:100%;margin:0} #root>div{height:100%;display:flex;flex-direction:column}iframe{min-height:300px}</style><div id="root"></div><script src="/test.js"></script>');}
   else if(p==='/test.js'){res.setHeader('Content-Type','text/javascript');res.end(app)}
   else if(/^\/(A|B|C|fresh|late|A2)\.pdf$/.test(p)){res.setHeader('Content-Type','application/pdf');res.setHeader('Content-Disposition','inline');res.end(pdf(p.slice(1,-4)))}else {res.statusCode=404;res.end('Synthetic expired/denied')}
  });
  await new Promise((resolve,reject)=>{server.once('error',reject);server.listen(0,'127.0.0.1',resolve)});
  const origin='https://127.0.0.1:'+server.address().port;
  const {chromium}=await import(playwright);
  browser=await chromium.launch({executablePath:chrome,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'],env:{PATH:process.env.PATH,HOME:tmp},chromiumSandbox:false});
  const context=await browser.newContext({ignoreHTTPSErrors:true,viewport:{width:900,height:700}});
  await context.route('**/*',async route=>{if(new URL(route.request().url()).origin===origin)return route.continue();external.push(route.request().url());await route.abort()});
  const page=await context.newPage();page.on('pageerror',e=>errors.push(e.message));
  async function state(id,suffix){await page.waitForSelector('iframe');const actual=await page.locator('iframe').evaluate(el=>({src:el.getAttribute('src'),title:el.title}));assert.equal(actual.src,origin+'/'+suffix+'.pdf');assert.equal(actual.title,'Title '+id);assert.equal(await page.locator('[data-share-id]').getAttribute('data-share-id'),id);assert.equal(await page.locator('[data-share-id]').getAttribute('data-share-title'),'Title '+id);}
  async function check(name,fn){await fn();results.push({name,status:'PASS'});console.log('PASS '+name)}
  await page.goto(origin);
  await check('initial A DOM/source/title/sharing',()=>state('A','A'));
  await page.screenshot({path:path.join(out,'initial-A.png'),fullPage:true});
  const renderer=await page.evaluate(()=>({plugins:[...navigator.plugins].map(p=>p.name),iframes:[...document.querySelectorAll('iframe')].map(f=>({source:f.src,body:f.contentDocument?.body?.innerHTML??null})),frames:window.frames.length}));
  fs.writeFileSync(path.join(out,'pdf-renderer.json'),JSON.stringify(renderer,null,2));
  await check('browser history A to B to A',async()=>{await page.evaluate(()=>audit.navigate('B'));await state('B','B');await page.goBack();await state('A','A')});
  await check('same note different URL',async()=>{await page.evaluate(()=>audit.navigate('A',location.origin+'/A2.pdf'));await state('A','A2')});
  for(const reject of [false,true])await check('late retired authorization '+(reject?'failure':'success'),async()=>{
   await page.getByRole('button',{name:'Reload PDF with a fresh link'}).click();assert.equal(await page.locator('iframe').count(),0);
   const n=await page.evaluate(()=>audit.requests.length-1),target=reject?'C':'B';await page.evaluate(target=>audit.navigate(target),target);
   await page.evaluate(({n,reject})=>{reject?audit.requests[n].reject(Error('retired')):audit.requests[n].resolve(location.origin+'/late.pdf')},{n,reject});await state(target,target);
  });
  await check('invalid replacement hides old PDF and share identity',async()=>{await page.evaluate(()=>audit.navigate('C','file:///forbidden.pdf'));assert.equal(await page.locator('iframe').count(),0);assert.equal(await page.locator('[data-share-id]').count(),0)});
  await check('manual recovery of expired synthetic source authorizes current note',async()=>{
   await page.evaluate(()=>audit.navigate('C',location.origin+'/expired.pdf'));await page.getByRole('button',{name:'Reload PDF with a fresh link'}).click();assert.equal(await page.locator('iframe').count(),0);
   assert.equal(await page.evaluate(()=>audit.requests.at(-1).id),'C');await page.evaluate(()=>audit.requests.at(-1).resolve(location.origin+'/fresh.pdf'));await state('C','fresh');
  });
  await check('entitlement denial cannot restore expired or previous document',async()=>{await page.getByRole('button',{name:'Reload PDF with a fresh link'}).click();await page.evaluate(()=>audit.requests.at(-1).reject(Error('403')));await page.waitForSelector('[data-error]');assert.equal(await page.locator('iframe').count(),0)});
  await check('account A-B-A blocks late authorization',async()=>{await page.evaluate(()=>audit.navigate('A'));await page.getByRole('button',{name:'Reload PDF with a fresh link'}).click();await page.evaluate(()=>{audit.auth('bob');audit.auth('alice');audit.requests.at(-1).resolve(location.origin+'/late.pdf')});await page.waitForSelector('[data-error]');assert.equal(await page.locator('iframe').count(),0)});
  await check('unmount during loading cleans listeners and ignores late response',async()=>{await page.evaluate(()=>audit.navigate('B'));await page.getByRole('button',{name:'Reload PDF with a fresh link'}).click();await page.evaluate(()=>{audit.unmount();audit.requests.at(-1).resolve(location.origin+'/late.pdf')});assert.equal(await page.locator('iframe').count(),0);assert.equal(await page.evaluate(()=>audit.listeners.size),0)});
  assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
  fs.writeFileSync(path.join(out,'results.json'),JSON.stringify({browser:await browser.version(),tests:results,pdfRenderAcceptance:{status:'NOT VERIFIED',reason:'Retained headless shell has no PDF plugins; initial iframe body empty and screenshot contains no rendered PDF page.'},requests,externalRequestsBlocked:external.length,pageErrors:errors,scope:'Actual component in ReactDOM, synthetic navigation/Auth/signing/share controls. PDF render acceptance must be assessed separately from DOM/source.'},null,2));
 }finally{
  await browser?.close();if(server?.listening)await new Promise(resolve=>server.close(resolve));
  assert(tmp.startsWith('/tmp/medveda-phase7-browser-'));fs.rmSync(tmp,{recursive:true});fs.writeFileSync(path.join(out,'cleanup.json'),JSON.stringify({serverStopped:!server?.listening,browserClosed:true,temporaryTLSCredentialsRemoved:!fs.existsSync(tmp),sourceMutated:false},null,2));
 }
})().catch(error=>{console.error(error);process.exitCode=1});
