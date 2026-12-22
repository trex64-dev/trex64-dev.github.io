const frames = [
  ["boot-current","Boot menu"],
  ["host-start","Starting VIC-20"],
  ["core-home-vc20","VIC-20 core menu"],
  ["host-download-list","Core registry"],
];
const controls = document.querySelector(".steps");
const toggle = document.querySelector("#toggle");
let current = 0, timer;
function show(index){
  current = index;
  const [file,label] = frames[index];
  const screen = document.querySelector("#screen");
  screen.src = "manual/img/"+file+".png";
  screen.alt = label;
  document.querySelector("#caption").textContent = "0"+(index+1)+" / "+label;
  [...controls.children].forEach((button,i)=>button.setAttribute("aria-pressed",i===index));
}
function play(enabled){
  clearInterval(timer);
  timer = enabled ? setInterval(()=>show((current+1)%frames.length),4500) : null;
  toggle.textContent = enabled ? "Ⅱ" : "▶";
  toggle.setAttribute("aria-label",enabled?"Pause slideshow":"Play slideshow");
}
frames.forEach(([,label],i)=>{
  const button = document.createElement("button");
  button.setAttribute("aria-label",label);
  button.onclick = ()=>{play(false);show(i)};
  controls.append(button);
});
toggle.onclick=()=>play(!timer);
show(0);
play(!matchMedia("(prefers-reduced-motion: reduce)").matches);
fetch("data/catalog.json").then(r=>r.json()).then(data=>{
  document.querySelector("#version").textContent=data.release;
  document.querySelector("#count").textContent=data.boards.t50.length+" cores";
}).catch(()=>{document.querySelector(".stats").hidden=true});
