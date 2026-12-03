// SPDX-License-Identifier: AGPL-3.0-only; Anabranch Core additional terms apply.
import test from 'node:test';
import assert from 'node:assert/strict';
import * as language from '../.vitepress/theme/i18n.ts';
const base='/anabranch-core/';
let values, replacements, listeners;
function environment(path='/anabranch-core/en/docs/contracts?from=menu#part', saved='zh', locale='zh-CN') {
  values=new Map(saved ? [['cbnv_user_lang',saved]] : []);
  replacements=[];listeners=[];
  const url=new URL(path,'https://docs.cbnv.me');
  globalThis.window={location:{origin:url.origin,href:url.href,pathname:url.pathname,search:url.search,hash:url.hash,replace:x=>replacements.push(x)}};
  Object.defineProperty(globalThis,'navigator',{configurable:true,value:{language:locale,languages:[locale]}});
  Object.defineProperty(globalThis,'localStorage',{configurable:true,value:{getItem:k=>values.get(k)||null,setItem:(k,v)=>values.set(k,v)}});
  globalThis.document={addEventListener:(...args)=>listeners.push(args)};
}
test.beforeEach(()=>environment());

test('explicit English deep links keep their language despite Chinese preference',()=>{
  assert.equal(language.checkAndApplyLanguageRedirect(base),false);
  assert.deepEqual(replacements,[]);assert.equal(values.get('cbnv_user_lang'),'en');
});
test('explicit Chinese deep links override a saved English preference',()=>{
  environment('/anabranch-core/docs/contracts?x=1#part','en','en-US');
  assert.equal(language.checkAndApplyLanguageRedirect(base),false);
  assert.equal(values.get('cbnv_user_lang'),'zh');
});
test('only a neutral root follows a saved preference and retains query/hash',()=>{
  environment('/anabranch-core/?x=1#part','en');
  assert.equal(language.checkAndApplyLanguageRedirect(base),true);
  assert.deepEqual(replacements,['/anabranch-core/en/?x=1#part']);
});
test('fresh neutral root uses browser preference and Chinese fallback',()=>{
  environment('/anabranch-core/',null,'en-GB');
  assert.equal(language.checkAndApplyLanguageRedirect(base),true);
  assert.equal(values.get('cbnv_user_lang'),'en');
  environment('/anabranch-core/',null,'fr-FR');
  assert.equal(language.checkAndApplyLanguageRedirect(base),false);
  assert.equal(values.get('cbnv_user_lang'),'zh');
});
test('route sync understands base and never overwrites a neutral-root preference',()=>{
  language.syncLanguageOnRoute('/anabranch-core/en/docs/contracts',base);
  assert.equal(values.get('cbnv_user_lang'),'en');
  language.syncLanguageOnRoute('/anabranch-core/',base);
  assert.equal(values.get('cbnv_user_lang'),'en');
});
test('other projects and external URLs cannot redirect or write preference',()=>{
  environment('/other/en/docs/','zh');
  assert.equal(language.checkAndApplyLanguageRedirect(base),false);
  language.syncLanguageOnRoute('/other/en/docs/',base);
  assert.equal(values.get('cbnv_user_lang'),'zh');
  assert.equal(language.getTargetRedirectUrl('en','https://foreign.invalid/docs/',base),null);
  assert.equal(language.getTargetRedirectUrl('en','/anabranch-core-other/docs/',base),null);
});
test('translation targets preserve literal query/hash and exact base',()=>{
  environment('/anabranch-core/docs/contracts?next=https%3A%2F%2Fevil.invalid%2F#one%2Ftwo');
  assert.equal(language.getTargetRedirectUrl('en',window.location.pathname,base),'/anabranch-core/en/docs/contracts?next=https%3A%2F%2Fevil.invalid%2F#one%2Ftwo');
  assert.equal(language.getTargetRedirectUrl('zh','/anabranch-core/en/?x=2#own',base),'/anabranch-core/?x=2#own');
});
test('denied storage preserves explicit routes and still permits neutral-root preference',()=>{
  Object.defineProperty(globalThis,'localStorage',{configurable:true,get(){throw Error('denied')}});
  assert.equal(language.checkAndApplyLanguageRedirect(base),false);
  assert.doesNotThrow(()=>language.syncLanguageOnRoute('/anabranch-core/docs/',base));
  window.location={origin:'https://docs.cbnv.me',href:'https://docs.cbnv.me/anabranch-core/',pathname:'/anabranch-core/',search:'',hash:'',replace:x=>replacements.push(x)};
  Object.defineProperty(globalThis,'navigator',{configurable:true,value:{language:'en-US',languages:['en-US']}});
  assert.equal(language.checkAndApplyLanguageRedirect(base),true);
});
test('menu listener derives language from the same-project target pathname',()=>{
  class Link {}
  globalThis.Element=Link;
  language.setupLanguageSwitcherListener(base);language.setupLanguageSwitcherListener(base);
  assert.equal(listeners.length,1);
  const link=new Link();
  link.closest=selector=>selector==='a'?link:{};
  link.getAttribute=name=>name==='href'?'/anabranch-core/docs/?next=/en/':'';
  listeners[0][1]({target:link});assert.equal(values.get('cbnv_user_lang'),'zh');
  link.getAttribute=name=>name==='href'?'https://foreign.invalid/en/':'';
  listeners[0][1]({target:link});assert.equal(values.get('cbnv_user_lang'),'zh');
});
function router(previous=()=>true) {
  const visits=[],calls=[];
  const result={onBeforeRouteChange:previous,async go(to){calls.push(to);if(await this.onBeforeRouteChange?.(to)===false)return;visits.push(to)}};
  language.setupLanguageRouteQuery(result,base);
  language.setupLanguageRouteQuery(result,base);
  return {result,visits,calls};
}
test('exact translated counterpart keeps query and target hash in one navigation',async()=>{
  environment('/anabranch-core/docs/contracts?from=menu&next=https%3A%2F%2Fevil.invalid%2F#old','zh');
  const previous=[];const r=router(function(to){assert.equal(this,r.result);previous.push(to);});
  await r.result.go('/anabranch-core/en/docs/contracts#target');
  assert.deepEqual(r.visits,['/anabranch-core/en/docs/contracts?from=menu&next=https%3A%2F%2Fevil.invalid%2F#target']);
  assert.deepEqual(previous,r.visits);assert.equal(r.calls.length,2);
});
test('homepage and other paths, explicit query, and external targets remain untouched',async()=>{
  environment('/anabranch-core/docs/contracts?from=menu#old');
  for(const to of ['/anabranch-core/en/','/anabranch-core/en/docs/deployment','/anabranch-core/en/docs/contracts?own=1#target','https://foreign.invalid/en/docs/contracts','/other/en/docs/contracts']){
    const r=router();await r.result.go(to);assert.deepEqual(r.calls,[to]);assert.deepEqual(r.visits,[to]);
  }
});
test('fragment-only and relative targets resolve from the current page',async()=>{
  environment('/anabranch-core/en/?x=1#old','en');
  const r=router();await r.result.go('#section');assert.deepEqual(r.calls,['#section']);
  assert.deepEqual(r.visits,['#section']);
  environment('/anabranch-core/docs/contracts?x=1#old','zh');
  assert.equal(language.getTargetRedirectUrl('en','deployment',base),'/anabranch-core/en/docs/deployment?x=1#old');
});
test('prior async veto and rejection remain effective',async()=>{
  environment('/anabranch-core/docs/contracts?x=1');
  let count=0;const veto=router(async()=>{count++;return false;});
  await veto.result.go('/anabranch-core/en/docs/contracts');
  assert.equal(count,1);assert.deepEqual(veto.visits,[]);
  const failed=router(async()=>{throw Error('prior hook rejected')});
  await assert.rejects(()=>failed.result.go('/anabranch-core/en/docs/contracts'),/prior hook rejected/);
  assert.deepEqual(failed.visits,[]);
});
test('server-side calls remain inert',()=>{
  delete globalThis.window;delete globalThis.document;delete globalThis.navigator;
  assert.equal(language.checkAndApplyLanguageRedirect(base),false);
  assert.doesNotThrow(()=>language.syncLanguageOnRoute('/anabranch-core/en/',base));
  assert.doesNotThrow(()=>language.setupLanguageSwitcherListener(base));
  assert.equal(language.detectBrowserLanguage(),'zh');
});
