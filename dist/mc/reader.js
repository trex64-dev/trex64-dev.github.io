const $ = selector => document.querySelector(selector);
const mobile = matchMedia('(max-width: 1000px)');
function resize() {
  document.querySelectorAll('.rail').forEach(panel => panel.open = !mobile.matches);
}
resize();
mobile.addEventListener('change',resize);
const sections = [...document.querySelectorAll('.sections a')];
const headings = sections.map(a => document.getElementById(decodeURIComponent(a.hash.slice(1))));
let active;
function track(){
  const index = headings.findLastIndex(h => h && h.getBoundingClientRect().top <= 90);
  const next = sections[index];
  if(next === active) return;
  active?.removeAttribute('aria-current');
  active = next;
  active?.setAttribute('aria-current','location');
  if(active && !mobile.matches){
    const panel = $('.sections');
    const y = active.getBoundingClientRect().top-panel.getBoundingClientRect().top;
    if(y<36 || y>panel.clientHeight-45) panel.scrollTop+=y-60;
  }
}
addEventListener('scroll',track,{passive:true});
track();
$('.sections')?.addEventListener('click',e=>{
  if(mobile.matches && e.target.closest('a')) $('.sections').open=false;
});
const zoom=$('#zoom');
document.querySelectorAll('.book a > img').forEach(img=>{
  img.parentElement.onclick=e=>{
    e.preventDefault();
    $('#zoom img').src=img.src;
    $('#zoom img').alt=img.alt;
    zoom.showModal();
  };
});
zoom.onclick=()=>zoom.close();
const box=$('#searchBox'), input=$('#searchBox input'), results=$('#results'), statusLine=$('#searchBox p');
let data;
function render(){
  const q=input.value.trim().toLowerCase();
  results.replaceChildren();
  if(!data || !q){statusLine.textContent=data?'Search all chapters, installation instructions and release notes.':'Loading…';return}
  for(const [url,chapter,title,text] of data){
    const pos=text.toLowerCase().indexOf(q);
    if(pos<0 && !title.toLowerCase().includes(q))continue;
    const link=document.createElement('a');
    link.href=url;
    link.onclick=()=>box.close();
    const label=document.createElement('b');
    label.textContent=title===chapter?title:chapter+' / '+title;
    link.append(label,(pos>60?'…':'')+text.slice(Math.max(0,pos-60),Math.max(0,pos)+130));
    results.append(link);
  }
  statusLine.textContent=results.childElementCount+' matching sections';
}
input.oninput=render;
$('#find').onclick=async()=>{
  box.showModal();
  input.focus();
  input.select();
  render();
  try{data??=await (await fetch('search.json')).json();render()}
  catch{statusLine.textContent='Search unavailable. Try again.'}
};
addEventListener('keydown',e=>{
  if(e.key==='/'&&!box.open&&!zoom.open&&!e.metaKey&&!e.ctrlKey){e.preventDefault();$('#find').click()}
});
