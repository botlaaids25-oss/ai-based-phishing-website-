const $=s=>document.querySelector(s),esc=t=>String(t).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const api=(p,o)=>fetch("/api"+p,o).then(async r=>{const j=await r.json().catch(()=>({}));if(!r.ok)throw new Error(j.error||"Request failed");return j});
const ICON=(c)=>`<svg style="color:var(--${c})"><use href="#shield"/></svg>`;
document.querySelectorAll("#tabs button").forEach(b=>b.onclick=()=>{document.querySelectorAll(".tab,#tabs button").forEach(e=>e.classList.remove("on"));b.classList.add("on");$("#"+b.dataset.t).classList.add("on");refresh()});
document.querySelectorAll(".demo").forEach(b=>b.onclick=()=>{$("#url").value=b.dataset.u;scan()});
$("#clear").onclick=()=>{$("#url").value="";$("#result").innerHTML=""};$("#scan").onclick=scan;$("#url").onkeydown=e=>e.key==="Enter"&&scan();
async function scan(){const u=$("#url").value,r=$("#result");r.innerHTML='<p><span class="spin"></span> Scanning…</p>';
 try{const d=await api("/scan",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({url:u,source:"website"})});
  const bad=d.prediction==="phishing",pct=(d.phishing_probability*100).toFixed(1);
  r.innerHTML=bad?`<div class="res bad"><h3>${ICON("rd")}PHISHING WEBSITE DETECTED</h3><p><code>${esc(d.url)}</code></p><p>Risk: <b>${d.risk}</b> · Model phishing probability: ${pct}%</p>${d.reasons.length?"<ul>"+d.reasons.map(x=>`<li>${esc(x)}</li>`).join("")+"</ul>":""}<p><b>Avoid this website.</b> Do not enter passwords, banking details or personal information.</p></div>`
  :`<div class="res ok"><h3>${ICON("gr")}LEGITIMATE WEBSITE</h3><p><code>${esc(d.url)}</code></p><p>Model prediction: legitimate · Risk: <b>${d.risk}</b> · Phishing probability: ${pct}%</p><p>This URL passed the model’s checks. That is not a guarantee of safety, so stay cautious with sensitive information.</p>${d.reasons.length?"<p class='muted'>Minor flags: "+d.reasons.map(esc).join("; ")+"</p>":""}</div>`;
  refresh()}catch(e){r.innerHTML=`<div class="res unk"><h3>Unable to verify this website</h3><p>${esc(e.message)}</p></div>`}}
async function refresh(){
 try{const s=await api("/stats");$("#s-total").textContent=s.total;$("#s-phish").textContent=s.phishing;$("#s-legit").textContent=s.legitimate;
  $("#s-acc").textContent=s.accuracy==null?"–":(s.accuracy*100).toFixed(1)+"%";$("#be").textContent=s.model_loaded?"online, model loaded":"online, model NOT trained";
  $("#x-total").textContent=(s.extension.phishing||0)+(s.extension.legitimate||0);$("#x-ph").textContent=s.extension.phishing||0;$("#x-lg").textContent=s.extension.legitimate||0;
  const pp=s.total?s.phishing/s.total*360:0;$("#donut").style.background=s.total?`conic-gradient(var(--rd) 0 ${pp}deg,var(--gr) ${pp}deg 360deg)`:"var(--bd)";
  $("#legend").innerHTML=`<p class="red">Phishing: ${s.phishing}</p><p class="green">Legitimate: ${s.legitimate}</p>`;$("#rate").textContent=s.detection_rate+"%";
  const mx=Math.max(1,...Object.values(s.daily).map(d=>d.phishing+d.legitimate));
  $("#daily").innerHTML=Object.entries(s.daily).map(([k,v])=>`<div><i class="p" style="height:${v.phishing/mx*140}px"></i><i class="l" style="height:${v.legitimate/mx*140}px"></i>${k.slice(5)}</div>`).join("");
  $("#src").innerHTML=Object.keys(s.by_source).length?Object.entries(s.by_source).map(([k,v])=>`<p>${esc(k)}: <b>${v}</b></p>`).join(""):"<p class='muted'>No scans yet. Scan a URL to see data.</p>";
 }catch(e){$("#be").textContent="offline"}
 loadHistory();loadMetrics()}
async function loadHistory(){try{const h=await api(`/history?q=${encodeURIComponent($("#q").value)}&filter=${$("#f").value}`);
 $("#rows").innerHTML=h.length?h.map(r=>`<tr><td>${esc(r.url)}</td><td>${esc(r.ts.replace("T"," "))}</td><td><span class="tag ${r.prediction}">${r.prediction}</span></td><td>${r.risk}</td><td>${esc(r.source)}</td></tr>`).join(""):"<tr><td colspan=5 class='muted'>No scans match. Scan a URL to start your history.</td></tr>"}catch(e){}}
$("#q").oninput=loadHistory;$("#f").onchange=loadHistory;$("#wipe").onclick=async()=>{if(confirm("Delete all scan history?")){await api("/history",{method:"DELETE"});refresh()}};
async function loadMetrics(){try{const m=await api("/metrics"),c=m.confirmation_matrix||m.confusion_matrix,pc=x=>(x*100).toFixed(2)+"%";
 $("#synth").hidden=!m.synthetic_dataset;$("#synth").textContent="Model trained on a synthetic starter dataset. Metrics below are real for that data but do not predict real-world accuracy. Retrain with a real dataset (see README).";
 $("#mbox").innerHTML=`<h2>Model Performance (held-out test set, ${m.test_rows} URLs)</h2><div class="grid3"><div class="mini"><b>${pc(m.accuracy)}</b>Accuracy</div><div class="mini"><b>${pc(m.precision)}</b>Precision</div><div class="mini"><b>${pc(m.recall)}</b>Recall</div><div class="mini"><b>${pc(m.f1)}</b>F1-score</div></div><h3>Confusion matrix</h3><div class="cm"><div></div><div>Pred. legitimate</div><div>Pred. phishing</div><div>Actual legitimate</div><div class="green">${c[0][0]}</div><div>${c[0][1]}</div><div>Actual phishing</div><div>${c[1][0]}</div><div class="green">${c[1][1]}</div></div><h3>Top features</h3>${Object.entries(m.importances).map(([k,v])=>`<p>${k}: ${(v*100).toFixed(1)}%</p>`).join("")}`}
 catch(e){$("#mbox").textContent=e.message}}
refresh();
