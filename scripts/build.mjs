import {readFileSync,writeFileSync,mkdirSync,cpSync,copyFileSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {createRequire} from 'node:module';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
import {formations,previewTraits} from '../apps/simcity/docs/js/mobility.mjs';
import {header} from './header.mjs';
import {mapPreview} from './preview.mjs';

process.chdir(fileURLToPath(new URL('..',import.meta.url)));
const output='_site/';
const write=(path,value)=>writeFileSync(output+path,value);
const read=path=>readFileSync(path,'utf8');
const require=createRequire(import.meta.url);
globalThis.window=globalThis;
for(const name of ['data','model','field-model','catalog-model']) require('../apps/affinity/dist/'+name+'.js');
const {SAN14:api,SAN14_DATA:payload}=globalThis;
const scenes=['01','06'];
const formId=new Map(formations.map(([i,name])=>[name,i]));
for(const [id,name] of previewTraits) assert.equal(payload.ceTraits.traits[name]?.id,id,name);
const index={};
const labels=[];
for(const scene of scenes){
  const {people}=api.makeCatalog(payload,scene);
  assert.equal(people.size,1000);
  for(const [id,p] of people){
    const forms=p.forms.map(name=>formId.get(name));
    assert(forms.length && forms.every(Boolean),'Missing formation for '+p.name);
    const traits=previewTraits.filter(([,name])=>p.traits.includes(name)).map(([i])=>i);
    index[id]??={name:p.name};
    index[id][scene]={forms,traits};
    if(scene==='01'){
      const {leadership,war,intelligence,politics,charm}=p.stats;
      labels.push([id,p.name,Array.from(payload.officers[id].jpName||p.name)[0],leadership,war,intelligence,politics,charm]);
    }
  }
}
mkdirSync(output+'affinity',{recursive:true});
cpSync('apps/simcity/docs',output+'simcity',{recursive:true});
cpSync('portal',output,{recursive:true});
copyFileSync('apps/affinity/dist/crest.svg',output+'crest.svg');
write('officers.json',JSON.stringify(index));
write('directory.json',JSON.stringify(labels));
write('preview.svg',mapPreview());
execFileSync(process.execPath,['apps/affinity/scripts/standalone.cjs',output+'affinity/index.html']);
for(const section of ['home','affinity','simcity']){
  const prefix=section==='home'?'./':'../';
  const path=(section==='home'?'':section+'/')+'index.html';
  let html=read(output+path);
  const head=/<header\b[^>]*>[\s\S]*?<\/header>/;
  assert(head.test(html),'Missing header '+section);
  html=html.replace(head,()=>header(section)).replace('</head>',()=>
    '<link rel="stylesheet" href="'+prefix+'suite.css"><script defer src="'+prefix+'suite.js"></script></head>');
  if(section==='simcity'){
    html=html.replace('https://github.com/seraveist/SAN14-Simcity','https://github.com/seraveist/San14Tool/tree/main/apps/simcity')
      .replace('./seal.svg','../crest.svg').replace('#203c36','#152e49')
      .replace('<main>', '<main id="content" tabindex="-1"><h1 class="suite-sr">건설 지도</h1>');
  }
  if(section==='affinity')html=html.replace('<main class="wrap">','<main class="wrap" id="content" tabindex="-1">');
  write(path,html);
}
console.log('San14Tool ·',labels.length,'officers,',scenes.length,'scenarios');
