/* Paper-guide runtime. Sections: core behaviours, variable tooltip, floating reading map.
   Everything is driven by markup (see reference/components.md); no per-paper edits needed here. */
(()=>{
'use strict';
const $=s=>document.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const store=(document.documentElement.dataset.guide||'paper-guide')+'-theme';

/* theme */
const themeButtons=$$('.theme-option[data-theme]');
function setTheme(t,save=true){document.documentElement.dataset.theme=t;themeButtons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.theme===t)));if(save)try{localStorage.setItem(store,t)}catch{}}
setTheme(document.documentElement.dataset.theme||'light',false);themeButtons.forEach(b=>b.addEventListener('click',()=>setTheme(b.dataset.theme)));

/* print: light theme, every <details> open */
let printState=null;
addEventListener('beforeprint',()=>{if(printState)return;printState={theme:document.documentElement.dataset.theme,details:$$('details').map(d=>[d,d.open])};setTheme('light',false);$$('details').forEach(d=>d.open=true)});
addEventListener('afterprint',()=>{if(!printState)return;setTheme(printState.theme,false);printState.details.forEach(([d,o])=>d.open=o);printState=null});
$('#print')?.addEventListener('click',()=>print());

/* reading map: built from chapters (.section-no + h2) and their h3.block-title[id] */
const chapters=$$('main>.section[id]'),links=$('.reading-panel-links'),targets=[];
if(links&&!links.children.length)for(const c of chapters){
 const add=(el,text,sub)=>{const a=document.createElement('a');a.href='#'+el.id;a.textContent=text;if(sub)a.className='sub';links.append(a);targets.push([el,a])};
 add(c,(c.querySelector('.section-no')?.textContent.trim()||'')+' · '+(c.querySelector('.section-head h2')?.textContent.trim()||c.id));
 $$('h3.block-title[id]',c).forEach(h=>add(h,h.textContent.trim(),true));
}else $$('a[href^="#"]',links||document.createElement('i')).forEach(a=>{const el=document.getElementById(a.hash.slice(1));if(el)targets.push([el,a])});

/* progress bar + active entry */
let queued=false;
function progress(){
 queued=false;const total=document.documentElement.scrollHeight-innerHeight,pct=total>0?Math.round(scrollY/total*100):100;
 const bar=$('.top-progress');if(bar)bar.style.width=pct+'%';const status=$('#reading-status');if(status)status.textContent='阅读进度 '+pct+'%';
 let active=targets[0];for(const t of targets)if(t[0].getBoundingClientRect().top<innerHeight*.32)active=t;
 targets.forEach(t=>{const on=t===active;t[1].classList.toggle('active',on);on?t[1].setAttribute('aria-current','location'):t[1].removeAttribute('aria-current')});
}
addEventListener('scroll',()=>{if(!queued){queued=true;requestAnimationFrame(progress)}},{passive:true});addEventListener('resize',progress);addEventListener('load',progress);progress();

/* in-page links open any <details> (and tab panel) that hides their target */
function reveal(hash,scroll){
 let id;try{id=decodeURIComponent((hash||'').replace(/^#/,''))}catch{return}
 const target=id&&document.getElementById(id);if(!target)return;
 for(let n=target;n;n=n.parentElement){if(n.tagName==='DETAILS')n.open=true;if(n.hidden&&n.id)$('[data-tab="'+n.id+'"]')?.click()}
 if(scroll)requestAnimationFrame(()=>target.scrollIntoView({block:'start',behavior:'instant'}));
}
document.addEventListener('click',e=>{const a=e.target.closest('a[href^="#"]');if(a&&!e.defaultPrevented)reveal(a.hash,true)});
addEventListener('hashchange',()=>reveal(location.hash,true));reveal(location.hash,true);

/* tabs / stepper / segmented: <div data-tabs> with buttons [data-tab="panelId"] and panels #panelId */
$$('[data-tabs]').forEach(group=>{
 const buttons=$$('[data-tab]',group).filter(b=>b.closest('[data-tabs]')===group);
 const pick=id=>buttons.forEach(b=>{const on=b.dataset.tab===id;b.setAttribute('aria-pressed',String(on));const p=document.getElementById(b.dataset.tab);if(p)p.hidden=!on});
 buttons.forEach(b=>b.addEventListener('click',()=>pick(b.dataset.tab)));
 pick((buttons.find(b=>b.getAttribute('aria-pressed')==='true')||buttons[0])?.dataset.tab);
});

/* playable flow: <section class="flow-player" data-steps="N"> steps through a process.
   Inside it, anything with data-show="2 3 5" is visible only on those steps (ranges: "2-5");
   data-lit="3" glows on that step; [data-flow-text] / [data-flow-status] panels work the same way via data-show.
   Stage buttons: .flow-stages button[data-go="step"]. Paper-specific motion: listen for the 'flow:step' event. */
$$('.flow-player').forEach(fp=>{
 const n=+fp.dataset.steps||1,seek=fp.querySelector('.flow-seek input'),out=fp.querySelector('.flow-seek output');
 const play=fp.querySelector('.flow-play'),prev=fp.querySelector('.flow-prev'),next=fp.querySelector('.flow-next'),reset=fp.querySelector('.flow-reset');
 const stages=$$('.flow-stages button[data-go]',fp);let step=1,timer=0;
 const has=(spec,k)=>spec.trim().split(/\s+/).some(p=>{const [a,b]=p.split('-').map(Number);return b?k>=a&&k<=b:k===a});
 function show(k){
  step=Math.max(1,Math.min(n,k));
  $$('[data-show]',fp).forEach(e=>{const on=has(e.dataset.show,step);if(e instanceof SVGElement)e.classList.toggle('is-off',!on);else e.hidden=!on});
  $$('[data-lit]',fp).forEach(e=>e.classList.toggle('is-lit',has(e.dataset.lit,step)));
  $$('[data-dim]',fp).forEach(e=>e.classList.toggle('is-dim',has(e.dataset.dim,step)));
  let cur=null;stages.forEach(b=>{if(+b.dataset.go<=step)cur=b});stages.forEach(b=>b===cur?b.setAttribute('aria-current','step'):b.removeAttribute('aria-current'));
  if(seek){seek.max=n;seek.value=step}if(out)out.textContent=step+' / '+n;
  if(prev)prev.disabled=step===1;if(next)next.disabled=step===n;
  fp.dispatchEvent(new CustomEvent('flow:step',{detail:{step,total:n}}));
 }
 function stop(){clearInterval(timer);timer=0;if(play)play.textContent='▶ 播放流程'}
 play?.addEventListener('click',()=>{if(timer){stop();return}if(step===n)show(1);play.textContent='❚❚ 暂停';timer=setInterval(()=>{if(step>=n){stop();return}show(step+1)},+fp.dataset.interval||1600)});
 prev?.addEventListener('click',()=>{stop();show(step-1)});next?.addEventListener('click',()=>{stop();show(step+1)});reset?.addEventListener('click',()=>{stop();show(1)});
 seek?.addEventListener('input',()=>{stop();show(+seek.value)});stages.forEach(b=>b.addEventListener('click',()=>{stop();show(+b.dataset.go)}));
 addEventListener('beforeprint',stop);show(1);
 document.addEventListener('DOMContentLoaded',()=>show(step));
});

/* paper figures: click to enlarge */
const dialog=$('#figure-dialog');
if(dialog){
 document.addEventListener('click',e=>{const b=e.target.closest('[data-zoom]');if(!b)return;const img=b.querySelector('img');$('#dialog-image').src=img.src;$('#dialog-image').alt=img.alt;$('#dialog-title').textContent=img.alt;dialog.showModal()});
 $('#close-dialog').addEventListener('click',()=>dialog.close());
 dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close()});
}

/* official videos: nothing is requested until the reader presses the load button.
   .video-shell holds <video data-src> (mp4) or <iframe data-src> (YouTube / Bilibili embed);
   an optional [data-video-for="shellId"] button group switches clips (data-src, data-title, data-note). */
$$('.video-shell').forEach(shell=>{
 const player=shell.querySelector('video,iframe'),start=shell.querySelector('.video-start'),status=shell.querySelector('.video-status');
 const say=t=>{if(status)status.textContent=t};if(!player||!start)return;
 const label=start.textContent;
 function unload(){if(player.tagName==='VIDEO'){player.pause();player.removeAttribute('src');player.load()}else player.removeAttribute('src');shell.classList.replace('loaded','unloaded');start.textContent=label;start.hidden=false;say('')}
 start.addEventListener('click',async()=>{
  shell.classList.remove('unloaded');shell.classList.add('loaded');
  if(player.tagName==='IFRAME'){if(!player.getAttribute('src'))player.src=player.dataset.src;start.hidden=true;return}
  if(!player.getAttribute('src'))player.src=player.dataset.src;say('正在加载官方视频…');
  try{await player.play();say('')}catch{say('可使用播放器继续播放；若加载失败，请单独打开官方视频。')}
  start.textContent='播放 / 继续';
 });
 player.addEventListener('error',()=>{if(player.getAttribute('src'))say('视频暂时无法加载，请检查网络或使用“单独打开视频”。')});
 player.addEventListener('playing',()=>say(''));
 if(!shell.id)return;
 const clips=$$('[data-video-for="'+shell.id+'"] [data-src]');
 clips.forEach(b=>b.addEventListener('click',()=>{
  unload();player.dataset.src=b.dataset.src;
  const set=(sel,v)=>{const el=shell.querySelector(sel);if(el&&v!==undefined)el.textContent=v};
  set('.video-title',b.dataset.title);set('.video-note',b.dataset.note);set('.video-placeholder b',b.dataset.title||b.textContent);
  const direct=shell.querySelector('.video-direct');if(direct)direct.href=b.dataset.href||b.dataset.src;
  clips.forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
 }));
});
})();

/* ---- variable / pipeline-edge tooltip (from the exemplar guide) ---- */
(()=>{
 'use strict';
 const glossary=JSON.parse(document.getElementById('variable-glossary')?.textContent||'{}');
 const edges=JSON.parse(document.getElementById('pipeline-edge-data')?.textContent||'{}');
 const card=document.getElementById('variable-help'),closeButton=card.querySelector('.vh-close');
 const footer=card.querySelector('.vh-footer');let svg=document.querySelector('.sys-svg');
 const link=document.createElement('a');link.className='vh-link';link.target='_blank';link.rel='noopener';link.hidden=true;card.querySelector('.vh-content').append(link);
 // Authors write only class + data-variable-key; accessibility attributes are filled in here.
 document.querySelectorAll('.variable-term[data-variable-key]').forEach(t=>{
  const g=glossary[t.dataset.variableKey];if(!g){t.classList.add('variable-term-missing');console.warn('glossary key missing:',t.dataset.variableKey);return}
  if(!t.hasAttribute('tabindex'))t.tabIndex=0;t.setAttribute('role','button');t.setAttribute('aria-haspopup','dialog');t.setAttribute('aria-expanded','false');
  if(!t.hasAttribute('aria-label'))t.setAttribute('aria-label',g.symbol+'：'+g.name+'；查看定义、来源与去向');
 });
 document.querySelectorAll('.sys-route-hit').forEach(p=>{
  const e=edges[p.closest('[data-pipeline-edge]')?.dataset.pipelineEdge];if(!e)return;
  if(!p.hasAttribute('tabindex'))p.tabIndex=0;p.setAttribute('role','button');p.setAttribute('aria-haspopup','dialog');p.setAttribute('aria-expanded','false');
  if(!p.hasAttribute('aria-label'))p.setAttribute('aria-label',e.sourceName+' → '+e.targetName+'：'+e.name+'；查看传递内容');
 });
 let anchor=null,pinned=false,closeTimer=0,positionFrame=0,suppressFocus=false,routePoint=null,pointerFocus=null;
 const edgeKey=term=>term?.closest('.sys-route')?.dataset.pipelineEdge;
 function triggerAt(target){
  if(!(target instanceof Element))return null;
  const variable=target.closest('[data-variable-key]');if(variable)return variable;
  const route=target.closest('[data-pipeline-edge],[data-edge-label],[data-edge-overlay]');
  const key=route?.dataset.pipelineEdge||route?.dataset.edgeLabel||route?.dataset.edgeOverlay;
  return key?route.closest('.sys-svg').querySelector(`[data-pipeline-edge="${key}"] .sys-route-hit`):null;
 }
 function highlight(key){
  if(!svg)return;
  svg.querySelectorAll('.is-route-active,.is-route-source,.is-route-target,.is-shared-active').forEach(n=>n.classList.remove('is-route-active','is-route-source','is-route-target','is-shared-active'));
  delete svg.dataset.activeEdge;delete svg.dataset.activeTone;
  if(!key||!edges[key])return;
  const info=edges[key];svg.dataset.activeEdge=key;svg.dataset.activeTone=info.tone;
  svg.querySelector(`[data-pipeline-edge="${key}"]`)?.classList.add('is-route-active');
  svg.querySelectorAll('[data-edge-label],[data-edge-overlay]').forEach(n=>{if((n.dataset.edgeLabel||n.dataset.edgeOverlay)===key)n.classList.add('is-route-active')});
  svg.querySelector(`[data-pipeline-node="${info.source}"]`)?.classList.add('is-route-source');
  svg.querySelector(`[data-pipeline-node="${info.target}"]`)?.classList.add('is-route-target');
  svg.querySelectorAll('[data-edge-shared]').forEach(n=>{if(n.dataset.edgeShared.split(' ').includes(key))n.classList.add('is-shared-active')});
 }
 function cancelClose(){clearTimeout(closeTimer)}
 function close(restoreFocus=false){
  cancelClose();const previous=anchor;
  if(anchor){anchor.setAttribute('aria-expanded','false');anchor.removeAttribute('aria-describedby')}
  anchor=null;pinned=false;routePoint=null;card.hidden=true;highlight(null);
  if(restoreFocus&&previous){suppressFocus=true;previous.focus({preventScroll:true});suppressFocus=false}
 }
 function choosePoint(term,event){
  if(!edgeKey(term))return null;
  const matrix=svg.getScreenCTM();
  if(event&&Number.isFinite(event.clientX)&&(event.type.startsWith('pointer')||event.detail>0)){
   return new DOMPoint(event.clientX,event.clientY).matrixTransform(matrix.inverse());
  }
  const clip=term.closest('.sys-scroll').getBoundingClientRect(),length=term.getTotalLength();
  let best=null,score=Infinity;
  for(let i=0;i<=40;i++){
   const p=term.getPointAtLength(length*i/40),screen=p.matrixTransform(matrix);
   if(screen.x<Math.max(clip.left,12)||screen.x>Math.min(clip.right,innerWidth-12)||screen.y<12||screen.y>innerHeight-12)continue;
   const distance=Math.hypot(screen.x-innerWidth/2,screen.y-innerHeight/2);
   if(distance<score){best=p;score=distance}
  }
  return best||term.getPointAtLength(length/2);
 }
 function position(){
  positionFrame=0;if(!anchor||card.hidden)return;
  const p=routePoint?.matrixTransform(svg.getScreenCTM());
  const rect=p?{left:p.x-1,right:p.x+1,top:p.y-1,bottom:p.y+1}:anchor.getBoundingClientRect();
  const margin=12,gap=18,width=document.documentElement.clientWidth,height=innerHeight;
  const clip=anchor.closest('.sys-scroll')?.getBoundingClientRect();
  if(rect.bottom<0||rect.top>height||rect.right<0||rect.left>width||(clip&&(rect.right<clip.left||rect.left>clip.right))){close();return}
  const box=card.getBoundingClientRect();let left,top;
  if(width<=600){left=margin;top=height-box.height-margin}
  else{
   if(rect.right+gap+box.width<=width-margin)left=rect.right+gap;
   else if(rect.left-gap-box.width>=margin)left=rect.left-gap-box.width;
   else left=(rect.left+rect.right-box.width)/2;
   top=rect.top-18;
   if(left<rect.right&&left+box.width>rect.left){
    if(rect.bottom+gap+box.height<=height-margin)top=rect.bottom+gap;
    else if(rect.top-gap-box.height>=margin)top=rect.top-gap-box.height;
   }
  }
  if(p&&width>600){
   // Prefer a position that leaves the selected route and its endpoints visible.
   const info=edges[edgeKey(anchor)],targets=[info.source,info.target].map(k=>svg.querySelector(`[data-pipeline-node="${k}"]`).getBoundingClientRect());
   const candidates=[
    [(rect.left+rect.right-box.width)/2,rect.top-gap-box.height],
    [(rect.left+rect.right-box.width)/2,rect.bottom+gap],
    [rect.right+gap,rect.top-18],[rect.left-gap-box.width,rect.top-18]
   ];
   let best=Infinity;
   for(const [x,y] of candidates){
    const l=Math.max(margin,Math.min(x,width-box.width-margin)),t=Math.max(margin,Math.min(y,height-box.height-margin));
    let cost=Math.abs(l-x)+Math.abs(t-y);
    for(const r of targets)cost+=5*Math.max(0,Math.min(l+box.width,r.right)-Math.max(l,r.left))*Math.max(0,Math.min(t+box.height,r.bottom)-Math.max(t,r.top));
    if(rect.left>=l-8&&rect.right<=l+box.width+8&&rect.top>=t-8&&rect.bottom<=t+box.height+8)cost+=1e7;
    const length=anchor.getTotalLength(),matrix=svg.getScreenCTM();
    for(let i=0;i<=20;i++){const v=anchor.getPointAtLength(length*i/20).matrixTransform(matrix);if(v.x>l&&v.x<l+box.width&&v.y>t&&v.y<t+box.height)cost+=300}
    if(cost<best){best=cost;left=l;top=t}
   }
  }
  card.style.left=Math.max(margin,Math.min(left,width-box.width-margin))+'px';
  card.style.top=Math.max(margin,Math.min(top,height-box.height-margin))+'px';
 }
 function show(term,lock=false,event=null){
  const key=edgeKey(term),info=key?edges[key]:glossary[term.dataset.variableKey];if(!info)return;
  cancelClose();
  if(anchor===term&&lock===pinned)return;
  if(anchor&&anchor!==term){anchor.setAttribute('aria-expanded','false');anchor.removeAttribute('aria-describedby')}
  highlight(null);svg=term.closest('.sys-svg')||svg;anchor=term;pinned=lock;routePoint=choosePoint(term,event);
  ['symbol','name','definition','origin','destination','note'].forEach(field=>{
   document.getElementById('variable-help-'+(field==='name'?'title':field)).textContent=info[field]||'';
  });
  card.dataset.kind=key?'edge':'variable';card.dataset.edge=key||'';
  link.hidden=!info.url;if(info.url){link.href=info.url;link.textContent=(info.urlLabel||'延伸阅读')+' ↗'}
  card.querySelector('#variable-help-definition').previousElementSibling.textContent=key?'传递内容':'定义';
  card.querySelector('#variable-help-destination').previousElementSibling.textContent=key?'接收端用途':'下游用途';
  const route=card.querySelector('.vh-route');route.hidden=!key;
  if(key){card.querySelector('.vh-from').textContent=info.sourceName;card.querySelector('.vh-to').textContent=info.targetName}
  highlight(key||term.closest('[data-edge-label]')?.dataset.edgeLabel);
  card.dataset.tone=info.tone;card.dataset.pinned=String(lock);
  card.setAttribute('role',lock?'dialog':'tooltip');closeButton.hidden=!lock;
  footer.textContent=lock?'已固定 · 点击其他连线或符号可切换 · Esc 关闭':key?'整条连线与起终点已高亮 · 点按可固定':'点按变量可固定这张卡片 · Esc 关闭';
  card.querySelector('.vh-content').scrollTop=0;card.hidden=false;
  term.setAttribute('aria-expanded','true');term.setAttribute('aria-describedby','variable-help');position();
 }
 function laterClose(){cancelClose();if(!pinned)closeTimer=setTimeout(()=>close(),300)}
 function togglePin(term,keyboard=false,event=null){
  if(anchor===term&&pinned){close(keyboard);return}
  show(term,true,event);if(keyboard)closeButton.focus({preventScroll:true});
 }
 document.addEventListener('pointerover',event=>{
  if(event.pointerType==='touch')return;
  const term=triggerAt(event.target);if(!term||(term===anchor&&term===triggerAt(event.relatedTarget)))return;
  if(!pinned)show(term,false,event);else if(term===anchor)cancelClose();
 });
 document.addEventListener('pointerout',event=>{
  const term=triggerAt(event.target);if(!term||term!==anchor||term===triggerAt(event.relatedTarget)||card.contains(event.relatedTarget))return;
  laterClose();
 });
 card.addEventListener('pointerenter',cancelClose);card.addEventListener('pointerleave',laterClose);
 // Pointer focus must not open a card before the click lands (especially on touch).
 document.addEventListener('pointerdown',event=>{pointerFocus=triggerAt(event.target)},true);
 document.addEventListener('pointercancel',()=>{pointerFocus=null});
 document.addEventListener('focusin',event=>{
  if(suppressFocus)return;const term=triggerAt(event.target);
  if(term&&term===pointerFocus)return;
  if(term&&!(anchor===term&&pinned))show(term);
  else if(anchor&&!term&&!card.contains(event.target))close();
 });
 document.addEventListener('click',event=>{
  pointerFocus=null;const term=triggerAt(event.target);
  if(term){event.preventDefault();togglePin(term,false,event);return}
  if(!card.contains(event.target))close();
 });
 document.addEventListener('keydown',event=>{
  pointerFocus=null;
  if(event.key==='Escape'&&anchor){event.preventDefault();close(card.contains(document.activeElement));return}
  const term=triggerAt(event.target);
  if(term&&(event.key==='Enter'||event.key===' ')){event.preventDefault();togglePin(term,true)}
 });
 closeButton.addEventListener('click',()=>close(true));
 document.addEventListener('guide:concept-open',()=>close());
 const reposition=()=>{if(anchor&&!positionFrame)positionFrame=requestAnimationFrame(position)};
 window.addEventListener('resize',reposition);
 document.addEventListener('scroll',event=>{if(!card.contains(event.target))reposition()},{capture:true,passive:true});
 window.addEventListener('beforeprint',()=>close());
})();

/* ---- floating, draggable reading-map button (from the exemplar guide) ---- */
(()=>{
 'use strict';
 const button=document.getElementById('reading-map-toggle');
 const panel=document.getElementById('reading-map-panel');
 const closeButton=document.getElementById('reading-map-close');
 if(!button||!panel||!closeButton)return;
 const key='paper-guide-reading-map-position';
 const margin=12,gap=12;
 let position=null,drag=null,suppressClick=false;
 const clamp=(value,min,max)=>Math.max(min,Math.min(value,Math.max(min,max)));
 function placePanel(){
  if(panel.hidden)return;
  const b=button.getBoundingClientRect(),width=panel.offsetWidth,height=panel.offsetHeight;
  let x,y=clamp(b.bottom-height,margin,innerHeight-height-margin);
  if(b.right+gap+width<=innerWidth-margin)x=b.right+gap;
  else if(b.left-gap-width>=margin)x=b.left-gap-width;
  else{
   x=clamp(b.left,margin,innerWidth-width-margin);
   y=b.top-gap-height>=margin?b.top-gap-height:b.bottom+gap;
   y=clamp(y,margin,innerHeight-height-margin);
  }
  panel.style.left=x+'px';panel.style.top=y+'px';panel.style.bottom='auto';
 }
 function applyPosition(x,y){
  const size=button.offsetWidth;
  const left=clamp(x,margin,innerWidth-size-margin),top=clamp(y,margin,innerHeight-size-margin);
  button.style.left=left+'px';button.style.top=top+'px';button.style.bottom='auto';
  return {left,top,size};
 }
 function restorePosition(){
  if(!position)return;
  const size=button.offsetWidth;
  applyPosition(margin+position.x*Math.max(0,innerWidth-size-margin*2),margin+position.y*Math.max(0,innerHeight-size-margin*2));
 }
 function setOpen(open,focus=true){
  panel.hidden=!open;button.setAttribute('aria-expanded',String(open));
  button.setAttribute('aria-label',open?'收起阅读目录':'展开阅读目录');
  button.title=(open?'收起':'展开')+'阅读目录 · 可拖动移动';
  if(open){
   placePanel();
   const active=panel.querySelector('a[aria-current="location"]')||panel.querySelector('a');
   if(active&&focus){active.focus({preventScroll:true});active.scrollIntoView({block:'nearest'})}
  }else if(focus)button.focus({preventScroll:true});
 }
 button.hidden=false;
 try{const saved=JSON.parse(localStorage.getItem(key));if(saved&&Number.isFinite(saved.x)&&Number.isFinite(saved.y))position={x:clamp(saved.x,0,1),y:clamp(saved.y,0,1)}}catch{}
 restorePosition();
 button.addEventListener('click',event=>{
  if(suppressClick&&event.detail!==0){event.preventDefault();suppressClick=false;return}
  suppressClick=false;setOpen(panel.hidden);
 });
 closeButton.addEventListener('click',()=>setOpen(false));
 document.addEventListener('pointerdown',event=>{if(!panel.hidden&&!panel.contains(event.target)&&!button.contains(event.target))setOpen(false,false)});
 document.addEventListener('keydown',event=>{if(event.key==='Escape'&&!panel.hidden){event.preventDefault();setOpen(false)}});
 panel.addEventListener('click',event=>{
  const link=event.target.closest('a[href^="#"]');if(!link)return;
  setOpen(false,false);
  const target=document.getElementById(link.hash.slice(1));
  if(target)requestAnimationFrame(()=>{if(!target.hasAttribute('tabindex'))target.setAttribute('tabindex','-1');target.focus({preventScroll:true})});
 });
 button.addEventListener('pointerdown',event=>{
  if(!event.isPrimary||event.button!==0)return;
  const rect=button.getBoundingClientRect();
  suppressClick=false;drag={id:event.pointerId,x:event.clientX,y:event.clientY,left:rect.left,top:rect.top,moved:false};
  button.setPointerCapture(event.pointerId);
 });
 button.addEventListener('pointermove',event=>{
  if(!drag||event.pointerId!==drag.id)return;
  const dx=event.clientX-drag.x,dy=event.clientY-drag.y;
  if(!drag.moved&&Math.hypot(dx,dy)<6)return;
  if(!drag.moved){drag.moved=true;button.classList.add('is-dragging');setOpen(false,false)}
  applyPosition(drag.left+dx,drag.top+dy);
 });
 function finishDrag(event){
  if(!drag||event.pointerId!==drag.id)return;
  const moved=drag.moved;drag=null;button.classList.remove('is-dragging');
  if(button.hasPointerCapture(event.pointerId))button.releasePointerCapture(event.pointerId);
  if(moved){
   suppressClick=true;const r=button.getBoundingClientRect();
   position={x:clamp((r.left-margin)/Math.max(1,innerWidth-r.width-margin*2),0,1),y:clamp((r.top-margin)/Math.max(1,innerHeight-r.height-margin*2),0,1)};
   try{localStorage.setItem(key,JSON.stringify(position))}catch{}
  }
 }
 button.addEventListener('pointerup',finishDrag);button.addEventListener('pointercancel',finishDrag);
 addEventListener('resize',()=>{restorePosition();placePanel()});
 const progress=document.getElementById('reading-status');
 function updateProgress(){const percentage=Number((progress?.textContent.match(/\d+/)||['0'])[0]);button.style.setProperty('--reading-percent',clamp(percentage,0,100)+'%')}
 if(progress){new MutationObserver(updateProgress).observe(progress,{childList:true,characterData:true,subtree:true});updateProgress()}
})();
