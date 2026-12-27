document.documentElement.classList.add('js');
const $=selector=>document.querySelector(selector);
const sample=$('#sample'),controls=[...document.querySelectorAll('input')];
const presets=[sample.textContent,'라일락이 피는 밤 Lilac Nights','The shape of a quiet day','서울 37° 33′ N · 126° 59′ E'];
const names=['Thin','ExtraLight','Light','Regular','Medium','SemiBold','Bold','ExtraBold','Black'];
for(const [i,name] of names.entries()){
 const row=document.createElement('div'), weight=(i+1)*100;
 row.innerHTML='<div><span>'+weight+'</span> '+name+'</div><div class="type" style="font-weight:'+weight+'">서울의 여름 <span>Summer in Seoul</span></div>';
 $('#scale').append(row);
}
const buttons=[...document.querySelectorAll('.examples button')];
function update(){
 const [w,x,s]=controls.map(el=>{el.nextElementSibling.value=el.value;return el.value});
 sample.style.fontWeight=w;
 sample.style.fontStretch=x+'%';
 sample.style.fontSize=s+'px';
}
function select(i){
 buttons.forEach((button,n)=>button.setAttribute('aria-pressed',String(n===i)));
 if(i>=0)sample.textContent=presets[i];
}
buttons.forEach((button,i)=>button.onclick=()=>select(i));
sample.oninput=()=>select(-1);
for(const el of controls)el.oninput=update;
$('#reset').onclick=()=>{
 for(const el of controls)el.value=el.defaultValue;
 $('#size').value=Math.round(Math.min(148,innerWidth*.118));
 select(0);update();
};
$('#reset').click();
$('#copy').onclick=async e=>{
 const button=e.currentTarget;
 try{await navigator.clipboard.writeText($('code').textContent);button.textContent='복사했습니다'}
 catch{const r=document.createRange();r.selectNodeContents($('code'));getSelection().removeAllRanges();getSelection().addRange(r);button.textContent='선택한 코드를 복사하세요'}
 setTimeout(()=>button.textContent='CSS 복사',2400);
};
const navLinks=[...document.querySelectorAll('nav a[href^="#"]')];
const sections=navLinks.map(a=>document.querySelector(a.getAttribute('href'))).filter(Boolean);
const spy=new IntersectionObserver(entries=>{
 for(const entry of entries){
  if(entry.isIntersecting)navLinks.forEach(a=>a.classList.toggle('active',a.getAttribute('href')==='#'+entry.target.id));
 }
},{rootMargin:'-35% 0px -55% 0px'});
sections.forEach(section=>spy.observe(section));

const reveal=document.querySelector('.reveal');
if(reveal){
 const revealObserver=new IntersectionObserver(entries=>{
  for(const entry of entries)if(entry.isIntersecting){entry.target.classList.add('in');revealObserver.disconnect()}
 },{threshold:.25});
 revealObserver.observe(reveal);
}

/* First screen: one scroll gesture moves the film fully out of view and
   lands exactly on the title. The rest of the page scrolls naturally. */
const hero=document.querySelector('.hero'),titleBlock=document.querySelector('.title-block');
if(hero&&titleBlock){
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 let snapping=false;
 const titleTop=()=>titleBlock.getBoundingClientRect().top+scrollY;
 const goTo=top=>{
  snapping=true;
  scrollTo({top,behavior:reduced.matches?'auto':'smooth'});
  setTimeout(()=>{snapping=false},reduced.matches?50:950);
 };
 const inFilm=()=>scrollY<titleTop()-4;
 const atTitleTop=()=>Math.abs(scrollY-titleTop())<=4;
 addEventListener('wheel',e=>{
  if(snapping){e.preventDefault();return}
  if(e.deltaY>0&&inFilm()){e.preventDefault();goTo(titleTop())}
  else if(e.deltaY<0&&atTitleTop()){e.preventDefault();goTo(0)}
 },{passive:false});
 let touchY=null;
 addEventListener('touchstart',e=>{touchY=e.touches[0].clientY},{passive:true});
 addEventListener('touchmove',e=>{
  if(touchY===null)return;
  const dy=touchY-e.touches[0].clientY;
  if(snapping){e.preventDefault();return}
  if(dy>24&&inFilm()){e.preventDefault();touchY=null;goTo(titleTop())}
  else if(dy<-24&&atTitleTop()){e.preventDefault();touchY=null;goTo(0)}
 },{passive:false});
 addEventListener('keydown',e=>{
  if(snapping||e.target!==document.body)return;
  if(['ArrowDown','PageDown',' '].includes(e.key)&&inFilm()){e.preventDefault();goTo(titleTop())}
  else if(['ArrowUp','PageUp'].includes(e.key)&&atTitleTop()){e.preventDefault();goTo(0)}
 });
 const hint=document.querySelector('.scroll-hint');
 if(hint)hint.addEventListener('click',e=>{e.preventDefault();goTo(titleTop())});
}
