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
