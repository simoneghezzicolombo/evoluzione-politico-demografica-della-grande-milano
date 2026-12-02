"use strict";
const data = JSON.parse(document.getElementById("data").textContent);
const el = id => document.getElementById(id);
const svgNS = "http://www.w3.org/2000/svg";
const number = new Intl.NumberFormat("it-IT", {maximumFractionDigits: 1,useGrouping:"always"});
const integer = new Intl.NumberFormat("it-IT", {maximumFractionDigits: 0,useGrouping:"always"});
const html = value => String(value ?? "").replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
const normalized = value => value.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase().trim();
const towns = data.towns.map((row, i) => ({...Object.fromEntries(data.townColumns.map((key, j) => [key, row[j]])), i}));
const byCode = new Map(towns.map(t => [t["Codice Istat"], t]));
const byName = new Map(towns.map(t => [normalized(t.Comune), t]));
const dates = {...Object.fromEntries(data.dates.map(d => [d.key, d])), ...data.referenda};
const poli = Object.fromEntries(data.electionColumns.map((key, i) => [key, i]));
const central = data.groups["Brianza centrale · 31"].map(code => byCode.get(code));
const meratese = new Set(data.groups["Meratese · 24"]);
const toMilan = "% diretti a Milano fra quelli fuori comune";
const income = "Reddito per contribuente 2024";
const initial = "europee_2024";
const fullView = [0, 0, data.territory.width, data.territory.height];
const map = el("map");
const paths = new Map();
const color = {town:"#163b34", group:"#a64936", baseline:"#879b56", amber:"#bc8842"};
const known = ["Milano","Monza","Vimercate","Merate","Olgiate Molgora","Seregno","Novara","Busto Arsizio"];
const xAxes = {
  vote2024: {label:"Europee 2024 · saldo sinistra–destra",unit:"pp"},
  commute: {label:"Lavoro verso Milano · 2021", unit:"%"},
  "commute-1991": {label:"Lavoro verso Milano · 1991", unit:"%"},
  "commute-2001": {label:"Lavoro verso Milano · 2001", unit:"%"},
  "commute-2011": {label:"Lavoro verso Milano · 2011", unit:"%"},
  study: {label:"Studio verso Milano · 2021", unit:"%"},
  road: {label:"Tempo stradale verso Milano · Istat 2021",unit:"min"},
  density: {label:"Densità di residenti · 2024",unit:"ab./km²"},
  income: {label:"Reddito per contribuente · 2024",unit:"€"},
  migrateMilan: {label:"Trasferiti da Milano · 2021",unit:"‰"}
};
const contextIds = [...Object.keys(xAxes).filter(id=>id!=="vote2024"),"population","popHistorical","migrateNet","migrateGraduates"];
const metrics = {
  signed: {label:"Scarto sinistra–destra", unit:"pp", span:[-28,28], diverge:true, political:true},
  profile: {label:"Distanza del profilo di voto", unit:"pp", span:[0,30], violet:true},
  profileChange: {label:"Variazione della distanza dalla tornata precedente", unit:"pp", span:[-15,15], diverge:true, violet:true},
  gap: {label:"Scarto destre dalla Brianza centrale", unit:"pp", span:[-28,28], diverge:true},
  delta: {label:"Variazione dello scarto, dal 1994", unit:"pp", span:[-22,22], diverge:true},
  destre: {label:"Area delle destre", unit:"%", span:[15,75]},
  lega: {label:"Lega", unit:"%", span:[0,50]},
  destra_nazionale: {label:"MSI, AN e FdI", unit:"%", span:[0,48]},
  forza_italia: {label:"Forza Italia e PdL", unit:"%", span:[0,42]},
  sinistre: {label:"Area delle sinistre", unit:"%", span:[5,65]},
  pd_avs: {label:"PD + AVS", unit:"%", span:[4,52]},
  dc: {label:"Democrazia Cristiana", unit:"%", span:[4,75]},
  sinistra_storica: {label:"PCI + PSI / Fronte popolare", unit:"%", span:[0,65]},
  ppi_margherita: {label:"PPI e liste popolari", unit:"%", span:[0,32]},
  m5s: {label:"Movimento 5 Stelle", unit:"%", span:[0,32]},
  commute: {label:"Pendolari per lavoro verso Milano · 2021", unit:"%", span:[0,55]},
  study: {label:"Pendolari per studio verso Milano · 2021", unit:"%", span:[0,60]},
  population: {label:"Residenti 2024 rispetto al 2014", unit:"%", span:[-16,16], diverge:true},
  popHistorical: {label:"Residenti 2011 rispetto al 1951", unit:"%", span:[-80,80], diverge:true},
  density: {label:"Densità di residenti · 2024", unit:"ab./km²", span:[0,4500]},
  income: {label:"Reddito per contribuente · 2024", unit:"€", span:[14000,39000]},
  road: {label:"Tempo stradale verso Milano", unit:"min", span:[0,110]},
  migrateNet: {label:"Saldo migratorio interno · 2021",unit:"‰",span:[-30,30],diverge:true},
  migrateGraduates: {label:"Saldo interno dei laureati italiani · 2021",unit:"‰",span:[-60,60],diverge:true},
  migrateMilan: {label:"Trasferiti da Milano · solo Città metropolitana",unit:"‰",span:[0,30]}
};
let current = initial;
let metric = "signed";
let electionMetric = metric;

let selected = byName.get(normalized("Olgiate Molgora"));
let familyDates = [];
const dayOf = d => Date.parse(d.date)/86400000;
const currentIndex = () => familyDates.findIndex(d=>d.key===current);
let timer = 0;
let view = [...fullView];
let dragging = null;
let suppressClick = false;
const baselineCache = new Map();
const metricCache = new Map();

function svg(tag, attrs, body) {
  const node = document.createElementNS(svgNS, tag);
  for (const [k,v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (body !== undefined) node.textContent = body;
  return node;
}
function option(target, value, label) {
  const o = document.createElement("option");
  o.value = value;
  o.textContent = label;
  target.append(o);
}
function display(v, unit = "", signed = false) {
  if (!Number.isFinite(v)) return "—";
  const prefix = signed && v > 0 ? "+" : "";
  return prefix + (["€","ab./km²","min"].includes(unit) ? integer.format(v) : number.format(v)) + (unit === "%" ? "%" : unit ? " " + unit : "");
}
function vote(t, key, field) {
  const ref = data.referenda[key]?.towns[t.i];
  if (ref) return field === "validi" && ref[0]!==null ? ref[0]+ref[1] : null;
  const row = data.elections[key]?.[t.i];
  return row ? (field === "validi" ? row[0] : 100*row[poli[field]]/row[0]) : null;
}
function mean(values) {
  const observed = values.filter(Number.isFinite);
  return observed.length ? observed.reduce((a,b) => a+b, 0)/observed.length : null;
}
function benchmark(key) {
  if (!baselineCache.has(key)) baselineCache.set(key, mean(central.map(t => vote(t,key,"destre"))));
  return baselineCache.get(key);
}
function value(t, key, m) {
  if (m === "vote2024") return data.orientation.europee_2024.towns[t.i] ?? null;
  const basis = el("reference").value;
  if (m === "signed") {
    const referendum = data.referenda[key];
    if (referendum) {
      const row = referendum.towns[t.i];
      if (!row) return null;
      const total = row[0]+row[1];
      if (referendum.factor && !total || !referendum.factor && !row[2]) return null;
      const local = referendum.factor ? 100*referendum.factor*(row[0]-row[1])/total : 100*row[3]/row[2];
      return local-referendum[basis];
    }
    const scores = data.orientation[key], local = scores?.towns[t.i];
    return Number.isFinite(local) ? local-scores[basis] : null;
  }
  if (m.startsWith("ref")) {
    const referendum = data.referenda[key], row = referendum?.towns[t.i];
    if (!row) return null;
    if (m === "refTurnout") return row[2] ? 100*row[3]/row[2] : null;
    if (!(row[0]+row[1])) return null;
    const yes = 100*row[0]/(row[0]+row[1]);
    return m === "refYes" ? yes : yes-referendum[basis];
  }
  if (m === "profile" || m === "profileChange") {
    return data.profiles[key].values[t.i]?.[m === "profile" ? 0 : 1] ?? null;
  }
  if (m === "commute") return t[toMilan];
  if (m.startsWith("commute-")) return t["Verso Milano per lavoro (%) "+m.slice(-4)];
  if (m === "study") return t["% diretti a Milano per studio fuori comune"];
  if (m === "road") return t["Minuti stradali verso Milano"];
  if (m === "population") return t["2014"] > 0 && t["2024"] > 0 ? 100*(t["2024"]/t["2014"]-1) : null;
  if (m === "popHistorical") return t["Residenti al censimento 1951"] > 0 ? 100*(t["Residenti al censimento 2011"]/t["Residenti al censimento 1951"]-1) : null;
  if (m === "density") return t["Densità 2024"];
  if (m === "income") return t[income];
  if (m === "migrateNet") return t["Saldo interno 2021 per mille"];
  if (m === "migrateGraduates") return t["Saldo laureati italiani 2021 per mille"];
  if (m === "migrateMilan") return t["Da Milano 2021 per mille"];
  if (m === "gap" || m === "delta") {
    if (!eligible(key,m)) return null;
    const right = vote(t,key,"destre");
    const ref = benchmark(key);
    if (!Number.isFinite(right) || !Number.isFinite(ref)) return null;
    if (m === "gap") return right-ref;
    const past = value(t,"europee_1994","gap");
    return Number.isFinite(past) ? right-ref-past : null;
  }
  return eligible(key,m) ? vote(t,key,m) : null;
}
function eligible(key,m) {
  const d = dates[key];
  if (d.family === "referendum") return m === "signed";
  if (m === "signed") return Boolean(data.orientation[key]);
  if (m === "profile") return true;
  if (m === "profileChange") return Boolean(data.profiles[key].previous);
  if (contextIds.includes(m)) return towns.some(t => Number.isFinite(value(t,key,m)));
  if (["gap","destre","sinistre","forza_italia"].includes(m)) return d.year >= 1994;
  if (m === "delta") return d.family === "europee" && d.year > 1994;
  if (m === "pd_avs") return d.year >= 2019;
  const cacheKey = key + ":" + m;
  if (!metricCache.has(cacheKey)) metricCache.set(cacheKey,Object.values(data.elections[key]).some(row => row[poli[m]] > 0));
  return metricCache.get(cacheKey);
}
function setView(bounds) {
  view = bounds;
  map.setAttribute("viewBox", bounds.join(" "));
  map.classList.toggle("can-pan", view[2] < fullView[2]*.99);
}
function focus(point, span) {
  const rect = map.getBoundingClientRect();
  const aspect = rect.width > 0 && rect.height > 0 ? rect.width/rect.height : fullView[2]/fullView[3];
  const w = Math.min(fullView[2], span*aspect);
  const h = Math.min(fullView[3], span);
  setView([point[0]-w/2,point[1]-h/2,w,h]);
}
function zoom(factor) {
  const [x,y,w,h]=view;
  if (w*factor >= fullView[2] && h*factor >= fullView[3]) return setView(fullView);
  focus([x+w/2,y+h/2],Math.max(48,Math.min(fullView[3],h*factor)));
}
function shownTowns() {
  const p = el("province").value;
  return p === "all" ? towns : towns.filter(t => t["Codice Istat"].startsWith(p));
}
function setProvince() {
  if (el("province").value === "all") setView(fullView);
  else {
    const box = provinceView.get(el("province").value).getBBox();
    focus([box.x+box.width/2,box.y+box.height/2], Math.max(box.height,box.width)*1.24);
    if (!shownTowns().includes(selected)) {
      const province = data.divisions[el("province").value];
      const seat = shownTowns().find(t => province.startsWith(t.Comune) && t.Comune.length > 3);
      selected = seat ?? shownTowns()[0];
    }
  }
  render();
}
function selectTown(t,{center = false} = {}) {
  selected = t;
  if (el("province").value !== "all" && !t["Codice Istat"].startsWith(el("province").value)) el("province").value = "all";
  if (center) {
    const [,x,y] = data.territory.shapes[t["Codice Istat"]];
    focus([x,y],Math.min(view[3],fullView[3]*.49));
  }
  el("town-search").value = t.Comune;
  el("search-note").textContent = "";
  render();
}
function colorMix(a,b,x) {
  return `rgb(${a.map((v,i)=>Math.round(v+(b[i]-v)*x)).join(",")})`;
}
const cream = [244,240,222], teal = [8,111,112], rust = [167,71,47], blue = [31,76,151], red = [179,42,63], white = [255,255,255], violet = [93,61,141];
function fill(v,cfg) {
  if (!Number.isFinite(v)) return "#aeb3a7";
  const [lo,hi]=cfg.span;
  if (cfg.political) return colorMix(white,v < 0 ? blue : red,Math.min(1,Math.abs(v)/hi));
  if (cfg.diverge) return v < 0 ? colorMix(cream,teal,Math.min(1,-v/-lo)) : colorMix(cream,cfg.violet?violet:rust,Math.min(1,v/hi));
  return colorMix(cream,cfg.violet?violet:teal,Math.max(0,Math.min(1,(v-lo)/(hi-lo))));
}

const baseLayer = svg("g",{});
const outlineLayer = svg("g",{});
const labelLayer = svg("g",{});
const selectionMark = svg("circle",{class:"selected",r:2.8});
map.append(baseLayer,outlineLayer,labelLayer,selectionMark);
const provinceView = new Map();
for (const [code,d] of Object.entries(data.territory.shapes)) {
  const t = byCode.get(code);
  const path = svg("path",{d:d[0],class:"town","data-code":code,"fill-rule":"evenodd"});
  path.addEventListener("mouseenter",() => {
    const cfg = metrics[metric];
    el("maptip").textContent = t.Comune + " · " + display(value(t,current,metric),cfg.unit,cfg.diverge);
  });
  path.addEventListener("mouseleave",() => el("maptip").textContent = "Seleziona un comune sulla mappa.");
  path.addEventListener("click",() => {if (!suppressClick) selectTown(t);});
  paths.set(code,path);
  baseLayer.append(path);
}
for (const [p,d] of Object.entries(data.territory.boundary)) {
  const node = svg("path",{d,class:"province"});
  outlineLayer.append(node);
  provinceView.set(p,node);
}
for (const place of ["Novara","Varese","Como","Lecco","Monza","Milano","Bergamo","Cremona","Lodi","Pavia","Vimercate","Merate","Olgiate Molgora"]) {
  const t = byName.get(normalized(place));
  const [,x,y] = data.territory.shapes[t["Codice Istat"]];
  labelLayer.append(svg("circle",{cx:x,cy:y,r:1.75,fill:"#1d3931"}));
  const offset = place === "Olgiate Molgora" ? -4 : place === "Merate" ? 9 : 4;
  labelLayer.append(svg("text",{x:x+4,y:y+offset,class:"place"},place));
}
for (const [p,name] of Object.entries(data.divisions).sort((a,b)=>a[1].localeCompare(b[1],"it"))) option(el("province"),p,name);
for (const t of [...towns].sort((a,b) => a.Comune.localeCompare(b.Comune,"it"))) option(el("town-options"),t.Comune,t.Provincia);
for (const name of Object.keys(data.groups)) option(el("group"),name,name);
el("group").value = "Meratese · 24";
for (const town of known) {
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = town;
  button.addEventListener("click", () => selectTown(byName.get(normalized(town)),{center:true}));
  el("places").append(button);
}
el("town-search").addEventListener("change",() => {
  const q = normalized(el("town-search").value);
  if (!q) return;
  const exact = byName.get(q) ?? byCode.get(q);
  const matches = towns.filter(t => normalized(t.Comune).startsWith(q));
  if (exact || matches.length === 1) selectTown(exact ?? matches[0],{center:true});
  else el("search-note").textContent = "Scegli un nome dall’elenco o inserisci il codice Istat.";
});
el("town-search").addEventListener("keydown",event => {
  if (event.key === "Enter") el("town-search").dispatchEvent(new Event("change"));
});
el("zoom-in").addEventListener("click",()=>zoom(.66));
el("zoom-out").addEventListener("click",()=>zoom(1.5));
for (const [id,cfg] of Object.entries(xAxes)) option(el("scatter-axis"),id,cfg.label);
el("scatter-axis").value="commute";
el("scatter-axis").addEventListener("change",renderScatter);
el("corridoio").addEventListener("click",()=>{
  el("province").value="all";
  const [,x,y]=data.territory.shapes[byName.get(normalized("Monza"))["Codice Istat"]];
  focus([x+17,y-13],285);
  render();
});
el("reset").addEventListener("click",()=>{el("province").value="all";setProvince();});
el("province").addEventListener("change",setProvince);
map.addEventListener("pointerdown",e=>{
  if (!map.classList.contains("can-pan") || e.button !== 0) return;
  dragging={x:e.clientX,y:e.clientY,view:[...view],active:false};
});
map.addEventListener("pointermove",e=>{
  if (!dragging) return;
  const [x,y,w,h]=dragging.view;
  const dx=e.clientX-dragging.x, dy=e.clientY-dragging.y;
  if (!dragging.active && Math.hypot(dx,dy)<5) return;
  if (!dragging.active) map.setPointerCapture(e.pointerId);
  dragging.active=true;
  const rect=map.getBoundingClientRect(), k=Math.max(w/rect.width,h/rect.height);
  map.classList.add("dragging");
  setView([x-dx*k,y-dy*k,w,h]);
});
function finishDrag() {
  if (dragging?.active) {
    suppressClick=true;
    setTimeout(()=>{suppressClick=false;},0);
  }
  dragging=null;
  map.classList.remove("dragging");
}
map.addEventListener("pointerup",finishDrag);
map.addEventListener("pointercancel",finishDrag);

function refreshYears() {
  const family=el("family").value;
  familyDates=Object.values(dates).filter(d=>family==="tutte" || d.family===family)
    .sort((a,b)=>dayOf(a)-dayOf(b));
  el("election").replaceChildren();
  familyDates.forEach(d=>option(el("election"),d.key,d.label));
  el("time").min=dayOf(familyDates[0]);
  el("time").max=dayOf(familyDates.at(-1));
  el("time").disabled=familyDates.length===1;
  el("play").disabled=familyDates.length===1;
  const last = familyDates.find(d=>d.key===current) ?? familyDates.at(-1);
  setElection(last.key);
}
function setElection(key, position = dayOf(dates[key])) {
  current=key;
  metric=dates[key].family==="referendum" ? "signed" : electionMetric;
  if (dates[key].family==="referendum") el("scatter-axis").value="vote2024";
  el("election").value=key;
  el("year").textContent=dates[key].year;
  el("time").value=position;
  el("time").setAttribute("aria-valuetext",dates[key].label);
  el("previous").disabled=currentIndex()===0;
  el("next").disabled=currentIndex()===familyDates.length-1;
  el("metric").replaceChildren();
  for (const m of Object.keys(metrics)) if (eligible(key,m)) option(el("metric"),m,indicatorLabel(m,key));
  if (!eligible(key,metric)) option(el("metric"),metric,metrics[metric].label+" · dato assente");
  el("metric").value=metric;
  render();
}
function step(n) {
  const i=currentIndex()+n;
  if (i>=0 && i<familyDates.length) setElection(familyDates[i].key);
}
function stop() {
  clearInterval(timer);
  timer=0;
  el("play").textContent="Riproduci";
  el("play").setAttribute("aria-pressed","false");
}
el("family").addEventListener("change",()=>{stop();refreshYears();});
for (const button of document.querySelectorAll("[data-preset]")) {
  button.addEventListener("click",()=>{
    stop();
    current=button.dataset.preset;
    electionMetric="signed";
    if (el("family").value!=="tutte") el("family").value=dates[current].family;
    refreshYears();
  });
}
el("election").addEventListener("change",e=>{stop();setElection(e.target.value);});
el("reference").addEventListener("change",render);
el("metric").addEventListener("change",e=>{
  metric=e.target.value;
  if (dates[current].family!=="referendum") electionMetric=metric;
  render();
});
el("time").addEventListener("input",e=>{
  stop();
  const position=Number(e.target.value);
  const nearest=familyDates.reduce((best,d)=>Math.abs(dayOf(d)-position)<Math.abs(dayOf(best)-position)?d:best);
  if (nearest.key!==current) setElection(nearest.key,position);
});
el("time").addEventListener("change",()=>{el("time").value=dayOf(dates[current]);});
el("time").addEventListener("keydown",e=>{
  if (!["ArrowLeft","ArrowRight","ArrowDown","ArrowUp"].includes(e.key)) return;
  e.preventDefault();
  stop();
  step(["ArrowLeft","ArrowDown"].includes(e.key)?-1:1);
});
el("previous").addEventListener("click",()=>{stop();step(-1);});
el("next").addEventListener("click",()=>{stop();step(1);});
el("play").addEventListener("click",()=>{
  if (timer) return stop();
  if (currentIndex()===familyDates.length-1) setElection(familyDates[0].key);
  el("play").textContent="Pausa";
  el("play").setAttribute("aria-pressed","true");
  timer=setInterval(()=>{
    if (currentIndex()===familyDates.length-1) stop();
    else step(1);
  },1050);
});
el("group").addEventListener("change",renderSeries);

function indicatorLabel(m,key) {
  const ref = data.referenda[key];
  if (m!=="signed" || !ref) return metrics[m].label;
  if (!ref.factor) return "Proxy · scarto di affluenza";
  return ref.factor>0 ? "Proxy · scarto del saldo Sì–No" : "Proxy · scarto del saldo No–Sì";
}
function render() {
  const turnout=metric==="signed" && data.referenda[current]?.factor===0;
  const cfg=turnout ? {...metrics[metric],span:[-12,12]} : metrics[metric];
  const p=el("province").value;
  const visible=shownTowns();
  const visibleCodes=new Set(visible.map(t=>t["Codice Istat"]));
  for (const t of towns) {
    const code=t["Codice Istat"];
    const path=paths.get(code);
    path.setAttribute("fill",fill(value(t,current,metric),cfg));
    path.classList.toggle("dim",!visibleCodes.has(code));
  }
  const [,x,y]=data.territory.shapes[selected["Codice Istat"]];
  selectionMark.setAttribute("cx",x);
  selectionMark.setAttribute("cy",y);
  const observed=visible.filter(t=>Number.isFinite(value(t,current,metric))).length;
  el("map-coverage").textContent=`${integer.format(observed)} su ${integer.format(visible.length)} con dato · ${indicatorLabel(metric,current)}`;
  el("province-summary").textContent=p==="all" ? "10 province · 1.243 comuni" : `${data.divisions[p]} · ${visible.length} comuni`;
  const endpoint = cfg.violet ? "#5d3d8d" : cfg.diverge ? "#a7472f" : "#086f70";
  el("ramp").style.background = "linear-gradient(90deg," + (cfg.diverge ? "#086f70," : "") + "#f4f0de," + endpoint + ")";
  const profile = data.profiles[current];
  const note = el("profile-note");
  const isProfile = metric==="profile" || metric==="profileChange";
  note.hidden = !(isProfile || metric==="signed");
  el("reference").disabled = metric!=="signed";
  if (metric === "signed") {
    el("ramp").style.background = "linear-gradient(90deg,#1f4c97,#fff,#b32a3f)";
    const ref=data.referenda[current];
    if (!ref) {
      note.textContent = "Blu · più a destra del riferimento. Bianco · stesso saldo. Rosso · più a sinistra.";
      if (current==="camera_1994") note.textContent += " Camera 1994 · voti di lista della quota proporzionale.";
    } else if (turnout) note.textContent = "Affluenza · blu sotto il riferimento, bianco in parità, rosso sopra. Scala dedicata di ±12 punti.";
    else note.textContent = "Rosso · più " + (ref.factor>0?"Sì":"No") + " rispetto al riferimento. Bianco · parità. Blu · meno " + (ref.factor>0?"Sì.":"No.");
  } else note.textContent = metric === "profile"
    ? "Una distanza maggiore indica un profilo di voto più diverso dalla media della Brianza centrale."
    : profile?.previous
      ? "Valore positivo = maggiore distanza · Valore negativo = profili più simili · confronto con " + dates[profile.previous].label
      : "Serve una tornata precedente della stessa famiglia.";

  const [lo,hi]=cfg.span;
  const ticks=turnout ? [lo,lo/2,0,hi/2,hi] : cfg.diverge ? [lo,0,hi] : [lo,hi];
  el("ticks").replaceChildren(...ticks.map((v,i)=>{
    const label=document.createElement("span");
    const cap=cfg.political ? (i===0?"≤ ":i===ticks.length-1?"≥ ":"") : "";
    label.textContent=cap+(v===0 && cfg.diverge ? "0" : display(v,cfg.unit,cfg.diverge));
    return label;
  }));
  renderTown();
  renderSeries();
  renderScatter();
}
function renderTown() {
  const t=selected, cfg=metrics[metric];
  const rows = [
    [indicatorLabel(metric,current),display(value(t,current,metric),cfg.unit,cfg.diverge)],
    [dates[current].family==="referendum" ? "Voti validi" : "Voti validi di lista",display(vote(t,current,"validi"))],
    ["Verso Milano per lavoro (2021)",display(t[toMilan],"%")],
    ["Verso Milano per studio (2021)",display(t["% diretti a Milano per studio fuori comune"],"%")],
    ["Tempo stradale verso Milano",display(t["Minuti stradali verso Milano"],"min")],
    ["Residenti a fine 2024",Number.isFinite(t["2024"])?integer.format(t["2024"]):"—"],
    ["Reddito per contribuente (2024)",display(t[income],"€")]
  ].filter((r,i)=>(i!==1 || data.referenda[current]?.factor!==0) && (i<3 || r[1]!=="—"));
  const place = `${t.Provincia} · ${t["Codice Istat"]}`;
  let summary="";
  if (dates[current].family==="referendum") {
    summary=`<p class="selection-note">Sì ${html(display(value(t,current,"refYes"),"%"))} · Affluenza ${html(display(value(t,current,"refTurnout"),"%"))}</p>`;
    if (!data.referenda[current].factor) {
      const baseline=data.referenda[current][el("reference").value];
      summary=`<p class="selection-note">Affluenza locale ${html(display(value(t,current,"refTurnout"),"%"))} · riferimento ${html(display(baseline,"%"))}</p>`;
    }
    if (current==="referendum_2026_1" && t["Codice Istat"]==="018082") summary="<p>Lirio è incluso nello scrutinio di Montalto Pavese.</p>";
  } else if (metric==="signed") {
    const scores=data.orientation[current];
    if (scores) summary=`<p class="selection-note">Saldo locale ${html(display(scores.towns[t.i],"pp",true))} · riferimento ${html(display(scores[el("reference").value],"pp",true))}</p>`;
  } else if (cfg.violet) {
    const profile=data.profiles[current];
    const change=display(value(t,current,"profileChange"),"pp",true);
    if (metric === "profile" && change !== "—") {
      summary=`<p class="selection-note">Variazione da ${html(dates[profile.previous].label)} <strong>${html(change)}</strong></p>`;
    }
    summary += `<p class="selection-note muted">Riferimento calcolato su ${profile.referenceCount} dei 31 comuni della Brianza centrale.</p>`;
  } else if (eligible(current,"gap")) {
    const result=data.groups["Meratese · 24"].map(code=>value(byCode.get(code),current,"gap")).filter(Number.isFinite);
    const below=result.filter(v=>v < 0).length;
    summary=`<p class="selection-note"><strong>${below} su ${result.length}</strong> nel Meratese sotto la media della Brianza centrale per voto alle destre.</p>`;
  }
  el("town-card").innerHTML=`<span class="eyebrow">${html(dates[current].label)}</span><h3>${html(t.Comune)}</h3><span class="muted tag">${html(place)}</span><dl>${rows.map(([k,v])=>`<dt>${html(k)}</dt><dd>${html(v)}</dd>`).join("")}</dl>${summary}`;
  for (const button of el("places").children) button.setAttribute("aria-pressed",String(button.textContent===t.Comune));
}
const chart={left:55,right:550,top:15,bottom:226};
function lin(x,lo,hi,L,H) {return L+(x-lo)/(hi-lo||1)*(H-L);}
function scales(axis,lo,hi,xTicks,yTicks,xText,yText) {
  axis.replaceChildren();
  const y=v=>lin(v,lo,hi,chart.bottom,chart.top);
  for (const val of yTicks) {
    axis.append(svg("line",{x1:chart.left,x2:chart.right,y1:y(val),y2:y(val),class:"chartgrid",opacity:val===0?1:.8}));
    axis.append(svg("text",{x:chart.left-5,y:y(val)+3,"text-anchor":"end",class:"charttext"},yText(val)));
  }
  for (const tick of xTicks) axis.append(svg("text",{x:tick.x,y:chart.bottom+17,"text-anchor":"middle",class:"charttext"},xText(tick.value)));
  return y;
}
function keyItem(label,c) {
  return `<span><i class="dot" style="background:${c}"></i>${html(label)}</span>`;
}
function chartDomain(values,cfg) {
  const numeric=values.filter(Number.isFinite);
  const min=Math.min(...numeric),max=Math.max(...numeric);
  let increment=5;
  if (cfg.unit==="€") increment=5000;
  if (cfg.unit==="ab./km²") increment=1000;
  if (cfg.unit==="min") increment=20;
  const low=Math.floor(Math.min(0,min)/increment)*increment;
  const high=Math.max(low+increment,Math.ceil(max/increment)*increment);
  const ticks=Array.from({length:5},(_,i)=>low+(high-low)*i/4);
  return [low,high,ticks];
}
function renderSeries() {
  const axis=el("series");
  const groupName=el("group").value;
  const target=data.groups[groupName].map(code=>byCode.get(code));
  const source=dates[current].family;
  const showMetric=contextIds.includes(metric)||metric==="delta" ? "profile" : metric;
  const cfg=metrics[showMetric];
  const selectedFamily=el("family").value;
  const seriesDates=(showMetric==="signed" ? familyDates : data.dates.filter(d=>d.family===source))
    .filter(d=>eligible(d.key,showMetric));
  function groupValue(members,key) {
    if (showMetric!=="signed" && !showMetric.startsWith("ref")) {
      return mean(members.map(t=>value(t,key,showMetric)));
    }
    const pairs=members.map(t=>[
      value(t,key,showMetric),
      data.referenda[key]?.factor===0 ? data.referenda[key].towns[t.i]?.[2] : vote(t,key,"validi")
    ]).filter(([v,n])=>Number.isFinite(v) && n>0);
    return pairs.length ? pairs.reduce((acc,[v,n])=>acc+v*n,0)/pairs.reduce((acc,[,n])=>acc+n,0) : null;
  }
  const series=[
    {label:selected.Comune,paint:color.town,values:seriesDates.map(d=>value(selected,d.key,showMetric))},
    {label:groupName,paint:color.group,values:seriesDates.map(d=>groupValue(target,d.key))},
    {label:"Brianza centrale · 31",paint:color.baseline,values:seriesDates.map(d=>groupValue(central,d.key))}
  ];
  el("series-key").innerHTML=series.map(s=>keyItem(s.label,s.paint)).join("")+`<span>${html(cfg.label)}</span>`;
  if (selectedFamily==="tutte" && showMetric==="signed") el("series-key").innerHTML+="<span>Camera · linea continua, Europee · tratteggiata</span>";
  if (seriesDates.some(d=>d.family==="referendum")) el("series-key").innerHTML+="<span>◆ Proxy referendari</span>";
  if (!seriesDates.length) return axis.replaceChildren();
  const [lo,hi,ticks]=chartDomain(series.flatMap(s=>s.values),cfg);
  const yearFirst=seriesDates[0].year,yearLast=seriesDates.at(-1).year;
  const x=v=>yearFirst===yearLast ? (chart.left+chart.right)/2 : lin(v,yearFirst,yearLast,chart.left,chart.right);
  const yearTicks=seriesDates.filter((d,i)=>i===0||i===seriesDates.length-1||i%Math.ceil(seriesDates.length/7)===0);
  const y=scales(axis,lo,hi,yearTicks.map(d=>({x:x(d.year),value:d.year})),ticks,v=>v,v=>display(v,cfg.unit));
  if (seriesDates.some(d=>d.key===current)) axis.append(svg("line",{x1:x(dates[current].year),x2:x(dates[current].year),y1:chart.top,y2:chart.bottom,stroke:"#a09e84","stroke-dasharray":"3 4"}));
  for (const s of [...series].reverse()) {
    const lineByFamily = new Map();
    const seen = new Set();
    s.values.forEach((v,i)=>{
      const d=seriesDates[i];
      if (d.family==="referendum") return;
      if (!Number.isFinite(v)) {seen.delete(d.family);return;}
      const path=(lineByFamily.get(d.family) ?? "") + `${seen.has(d.family)?"L":"M"}${x(d.year)},${y(v)}`;
      lineByFamily.set(d.family,path);
      seen.add(d.family);
    });
    for (const [family,path] of lineByFamily) {
      axis.append(svg("path",{d:path,fill:"none",stroke:s.paint,"stroke-width":2.1,
        "stroke-dasharray":family==="europee" && selectedFamily==="tutte" ? "4 3" : ""}));
    }
    s.values.forEach((v,i)=>{
      if (!Number.isFinite(v)) return;
      const d=seriesDates[i];
      const cx=x(d.year),cy=y(v);
      const mark=d.family==="referendum"
        ? svg("path",{d:`M${cx},${cy-5}l5,5 -5,5 -5,-5Z`,fill:s.paint,"data-proxy":d.key})
        : svg("circle",{cx,cy,r:3.1,fill:s.paint});
      mark.append(svg("title",{},`${s.label} · ${d.label} · ${indicatorLabel(showMetric,d.key)} · ${display(v,cfg.unit,cfg.diverge)}`));
      axis.append(mark);
    });
  }
}
function renderScatter() {
  const axis=el("scatter");
  const cfg=metrics[metric];
  const xId=el("scatter-axis").value;
  const xCfg=xAxes[xId];
  const points=shownTowns().map(t=>[t,value(t,current,xId),value(t,current,metric)]).filter(([,x,y])=>Number.isFinite(x)&&Number.isFinite(y));
  if (!points.length) {
    axis.replaceChildren(svg("text",{x:55,y:80,class:"charttext"},"Nessun comune con entrambi i dati."));
    el("scatter-key").textContent="";
    return;
  }
  const [minX,maxX,xLabels]=chartDomain(points.map(p=>p[1]),xCfg);
  const x=v=>lin(v,minX,maxX,chart.left,chart.right);
  const [lo,hi,ticks]=chartDomain(points.map(p=>p[2]),cfg);
  const y=scales(axis,lo,hi,xLabels.map(v=>({x:x(v),value:v})),ticks,v=>display(v,xCfg.unit),v=>display(v,cfg.unit));
  axis.append(svg("text",{x:(chart.left+chart.right)/2,y:chart.bottom+38,"text-anchor":"middle",class:"charttext"},xCfg.label));
  for (const [t,xv,yv] of points.sort(([a],[b])=> Number(a===selected)-Number(b===selected))) {
    const emph=t===selected, core=meratese.has(t["Codice Istat"]);
    const circ=svg("circle",{cx:x(xv),cy:y(yv),r:emph?5:core?3:2.5,fill:emph?color.town:core?color.group:"#719b92",opacity:emph||core?1:.45,class:"scatter-dot"});
    circ.append(svg("title",{},`${t.Comune} · ${display(xv,xCfg.unit)} · ${display(yv,cfg.unit,cfg.diverge)}`));
    circ.addEventListener("click",()=>selectTown(t,{center:true}));
    axis.append(circ);
  }
  el("scatter-key").innerHTML=keyItem("Meratese · 24",color.group)+`<span>${points.length} comuni con entrambi i dati</span>`;
}

function download(name,columns,rows) {
  const cell=v=>`"${String(v??"").replaceAll('"','""')}"`;
  const csv= [columns,...rows].map(row=>row.map(cell).join(";")).join("\r\n");
  const url=URL.createObjectURL(new Blob(["\uFEFF",csv],{type:"text/csv;charset=utf-8"}));
  const link=document.createElement("a");
  link.href=url;
  link.download=name;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
}
el("export-map").addEventListener("click",()=>{
  const col=["Codice Istat","Comune","Provincia","Elezione selezionata","Indicatore","Unità","Valore","Riferimento"];
  const rows=shownTowns().map(t=>[t["Codice Istat"],t.Comune,t.Provincia,dates[current].label,indicatorLabel(metric,current),metrics[metric].unit,value(t,current,metric),el("reference").disabled ? "" : el("reference").selectedOptions[0].text]);
  download(`mosaico10-${current}-${metric}.csv`,col,rows);
});
el("export-panel").addEventListener("click",()=>{
  const rows=data.dates.flatMap(d=>Object.entries(data.elections[d.key]).map(([i,v])=>[d.key,...data.towns[i].slice(0,3),...v]));
  download("voto-comunale-1946-2024.csv",["elezione","Codice Istat","Comune","Provincia",...data.electionColumns],rows);
});
el("export-context").addEventListener("click",()=>download("contesto-comunale.csv",data.townColumns,data.towns));
el("export-taxonomy").addEventListener("click",()=>download("classificazione-liste.csv",data.taxonomyColumns,data.taxonomy));
function bytes(v) {
  return v >= 2**20 ? number.format(v/2**20)+" MB" : v>=1024 ? number.format(v/1024)+" kB" : v+" B";
}
function renderSources() {
  const q=normalized(el("sources-search").value);
  const rows=data.sources.filter(s=>normalized(s.tema+" "+s.file+" "+s.status).includes(q));
  el("source-count").textContent=`${rows.length} file corrispondenti`;
  el("source-rows").innerHTML=rows.map(s=>{
    const loc=s.archive || s.source;
    const from=s.source?.startsWith("https://")?`<a href="${html(s.source)}">${html(s.status)}</a>`:html(s.status);
    return `<tr><td>${html(s.tema)}</td><td class="source-name"><a href="${html(loc)}">${html(s.file.split("/").at(-1))}</a></td><td>${from}</td><td>${html(bytes(s.bytes))}</td></tr>`;
  }).join("");
}
el("sources-search").addEventListener("input",renderSources);
el("file-summary").textContent=`${data.sources.length} fonti originali indicizzate`;
setView(fullView);
refreshYears();
renderSources();

