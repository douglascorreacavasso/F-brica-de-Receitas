const assert=require('node:assert/strict');const {detect,packages}=require('../index.js');
for(const [n,want] of [[{platform:'Win32',userAgent:'Windows NT 10.0'},'windows'],[{platform:'Linux x86_64',userAgent:'X11'},'linux'],[{platform:'MacIntel',userAgent:'Macintosh',maxTouchPoints:0},'macos'],[{userAgentData:{platform:'Windows'}},'windows'],[{userAgentData:{platform:'macOS'}},'macos'],[{userAgent:'Android; Linux'},'unsupported'],[{platform:'MacIntel',maxTouchPoints:5},'unsupported'],[{userAgent:'CrOS Linux'},'unsupported'],[{userAgent:'iPhone'},'unsupported'],[{},'unknown']]) assert.equal(detect(n),want);
for(const p of Object.values(packages))assert(require('node:fs').existsSync(require('node:path').join(__dirname,'..',p.file)));
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
for(const page of ['index.html','index.en.html']) {
 const html=fs.readFileSync(path.join(__dirname,'..',page),'utf8');
 assert(!/href="FabricaReceitas-Setup-[^"]+"/.test(html));
}
for (const lang of ['pt-BR','en']) for (const platform of ['Win32','Linux x86_64','MacIntel']) {
  const element=()=>({href:'',textContent:'',append(){},setAttribute(k,v){this[k]=v},removeAttribute(k){delete this[k]}});
  const nodes={'download-main':element(),detected:element(),cards:element()};
  vm.runInNewContext(fs.readFileSync(path.join(__dirname,'..','index.js'),'utf8'),{
    navigator:{platform,maxTouchPoints:0},document:{documentElement:{lang},getElementById:k=>nodes[k],createElement:element}
  });
  assert.equal(nodes['download-main'].href,'#instalacao');
  assert.equal(nodes['download-main'].download,undefined);
  assert(nodes.detected.textContent.includes(lang==='en'?'Downloads blocked':'Download bloqueado'));
}
console.log('10 detecções, 3 arquivos históricos e 6 bloqueios de download (PT/EN) verificados');
