// The run report's script (static/report.html), moved out of it on 2026-12-21. Not served: it is put into each
// report.html when c1600/server/export_html.py writes one. The data it reads is declared in the report's first
// <script>. The convent's chart, when censos are on, is put in after this file, in the same <script> (_convent_card).

// ── Tab navigation ─────────────────────────────────────────────────
// Registry of all Chart.js instances for resize-on-show
const _allCharts = [];

function showTab(tab) {
  document.getElementById('page-economia').style.display   = tab === 'economia'   ? '' : 'none';
  document.getElementById('page-gobernador').style.display = tab === 'gobernador' ? '' : 'none';
  document.getElementById('page-ciudad').style.display     = tab === 'ciudad'     ? '' : 'none';
  document.getElementById('page-facciones').style.display  = tab === 'facciones'  ? '' : 'none';
  document.getElementById('page-mapa').style.display       = tab === 'mapa'       ? '' : 'none';
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  document.getElementById('tab-' + tab + '-btn').classList.add('active');
  // Chart.js cannot size itself when inside display:none — force resize after reveal
  setTimeout(() => _allCharts.forEach(c => { if (c) c.resize(); }), 50);
}

// Wrapper: create Chart AND register it for resize-on-show
function _mkChart(el, cfg_) {
  const c = new Chart(el, cfg_);
  _allCharts.push(c);
  return c;
}



Chart.defaults.font.family = "'IM Fell English', Georgia, serif";
Chart.defaults.color       = "#5c3d2e";

const baseOpts = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: { labels: { boxWidth: 12, font: { size: 10 }, color: "#5c3d2e" } },
    tooltip: {
      backgroundColor: "rgba(61,43,31,0.92)", titleColor: "#e8b84b",
      bodyColor: "#f4ead5", borderColor: "#9e7a4a", borderWidth: 1,
    }
  },
  scales: {
    x: { ticks: { font: { size: 9 }, color: "#9e7a4a" }, grid: { color: "rgba(158,122,74,0.15)" } },
    y: { ticks: { font: { size: 9 }, color: "#9e7a4a" }, grid: { color: "rgba(158,122,74,0.15)" } }
  }
};

// ── Price chart ──────────────────────────────────────────────────
_mkChart(document.getElementById("priceChart"), {
  type: "line",
  data: { labels: TURNS, datasets: PRICE_DATASETS },
  options: {...baseOpts}
});

// ── Gold chart ───────────────────────────────────────────────────
_mkChart(document.getElementById("goldChart"), {
  type: "line",
  data: { labels: TURNS, datasets: GOLD_DATASETS },
  options: {...baseOpts}
});

// ── All-volume chart ─────────────────────────────────────────────
_mkChart(document.getElementById("allVolChart"), {
  type: "line",
  data: { labels: TURNS, datasets: ALL_VOL_DATASETS },
  options: {...baseOpts, scales: {
    x: { ticks: { font: { size: 9 }, color: "#9e7a4a" }, grid: { color: "rgba(158,122,74,0.15)" } },
    y: { beginAtZero: true, ticks: { font: { size: 9 }, color: "#9e7a4a" }, grid: { color: "rgba(158,122,74,0.15)" } }
  }}
});

// ── Upstream (raw materials) chart ───────────────────────────────
_mkChart(document.getElementById("upstreamChart"), {
  type: "line",
  data: { labels: TURNS, datasets: UPSTREAM_DATASETS },
  options: {...baseOpts, scales: {
    x: { ticks: { font: { size: 9 }, color: "#9e7a4a" }, grid: { color: "rgba(158,122,74,0.15)" } },
    y: { beginAtZero: true, ticks: { font: { size: 9 }, color: "#9e7a4a" }, grid: { color: "rgba(158,122,74,0.15)" } }
  }, plugins: { ...baseOpts.plugins, tooltip: { ...baseOpts.plugins.tooltip } }}
});

// ── Gini chart ───────────────────────────────────────────────────
_mkChart(document.getElementById("giniChart"), {
  type: "line",
  data: { labels: TURNS, datasets: GINI_DATASETS },
  options: {...baseOpts, scales: {
    x: { ticks: { font: { size: 9 }, color: "#9e7a4a" }, grid: { color: "rgba(158,122,74,0.15)" } },
    y: { min: 0, max: 1, ticks: { font: { size: 9 }, color: "#9e7a4a" }, grid: { color: "rgba(158,122,74,0.15)" } }
  }}
});


// ── Worker chart ────────────────────────────────────────────────
_mkChart(document.getElementById("workerChart"), {
  type: "line",
  data: { labels: TURNS, datasets: [...WORKER_DATASETS, ...WORKER_CAP_DATASETS] },
  options: {...baseOpts, scales: {
    x: { ticks: { font: { size: 9 }, color: "#9e7a4a" }, grid: { color: "rgba(158,122,74,0.15)" } },
    y: { beginAtZero: true, ticks: { font: { size: 9 }, color: "#9e7a4a", stepSize: 2 }, grid: { color: "rgba(158,122,74,0.15)" }, title: { display: true, text: "Trabajadores", color: "#9e7a4a", font: { size: 10 } } }
  }, plugins: { ...baseOpts.plugins, tooltip: { ...baseOpts.plugins.tooltip,
    callbacks: { label: ctx => ctx.dataset.label + ": " + ctx.parsed.y + " trabajadores" } } }
  }
});

_mkChart(document.getElementById("labourUtilChart"), {
  type: "line",
  data: { labels: TURNS, datasets: [{
    label: "Utilización Laboral (%)",
    data: LABOUR_UTIL,
    borderColor: "#c9922a",
    backgroundColor: "rgba(201,146,42,0.15)",
    fill: true,
    borderWidth: 2, tension: 0.3, pointRadius: 1,
  }] },
  options: {...baseOpts, scales: {
    x: { ticks: { font: { size: 9 }, color: "#9e7a4a" }, grid: { color: "rgba(158,122,74,0.15)" } },
    y: { beginAtZero: true, max: 10, ticks: { font: { size: 9 }, color: "#9e7a4a", callback: v => v + "%" }, grid: { color: "rgba(158,122,74,0.15)" }, title: { display: true, text: "% Empleado", color: "#9e7a4a", font: { size: 10 } } }
  }}
});


// ── Capital & Land charts ────────────────────────────────────────
_mkChart(document.getElementById("capitalChart"), {
  type: "line",
  data: { labels: TURNS, datasets: CAPITAL_DATASETS },
  options: {...baseOpts, scales: {
    x: { ticks: { font: { size: 9 }, color: "#9e7a4a" }, grid: { color: "rgba(158,122,74,0.15)" } },
    y: { beginAtZero: true, ticks: { font: { size: 9 }, color: "#9e7a4a" }, grid: { color: "rgba(158,122,74,0.15)" },
         title: { display: true, text: "Capital (PoE)", color: "#9e7a4a", font: { size: 10 } } }
  }, plugins: { ...baseOpts.plugins, tooltip: { ...baseOpts.plugins.tooltip,
    callbacks: { label: ctx => {
      const k = ctx.parsed.y;
      const eff = (1 + k / 200).toFixed(2);
      return ctx.dataset.label + ": " + k.toFixed(0) + " PoE (×" + eff + ")";
    } } } }
  }
});

_mkChart(document.getElementById("landChart"), {
  type: "line",
  data: { labels: TURNS, datasets: LAND_DATASETS },
  options: {...baseOpts, scales: {
    x: { ticks: { font: { size: 9 }, color: "#9e7a4a" }, grid: { color: "rgba(158,122,74,0.15)" } },
    y: { beginAtZero: true, ticks: { font: { size: 9 }, color: "#9e7a4a", stepSize: 1 }, grid: { color: "rgba(158,122,74,0.15)" },
         title: { display: true, text: "Campos", color: "#9e7a4a", font: { size: 10 } } }
  }, plugins: { ...baseOpts.plugins, tooltip: { ...baseOpts.plugins.tooltip,
    callbacks: { label: ctx => ctx.dataset.label + ": " + ctx.parsed.y + " campos" } } }
  }
});

// ── Ranking bars ─────────────────────────────────────────────────
(function() {
  const maxG = Math.max(...AGENT_STATS.map(a => Math.abs(a.gold)));
  const el   = document.getElementById("rankingList");
  AGENT_STATS.forEach((ag, i) => {
    const meta  = AGENTS[ag.name] || {};
    const color = meta.color || "#888";
    const pct   = Math.max(2, Math.abs(ag.gold) / maxG * 100).toFixed(1);
    el.innerHTML += `
      <div class="rank-row ${ag.bankrupt ? 'bankrupt' : ''}">
        <span class="rank-num">${i+1}</span>
        <span class="rank-name">${ag.name}</span>
        <div class="rank-bar-wrap">
          <div class="rank-bar" style="width:${pct}%;background:${color}88;border-right:2px solid ${color}"></div>
        </div>
        <span class="rank-gold">${ag.gold.toFixed(1)} PoE${ag.bankrupt ? ' ☠' : ''}</span>
      </div>`;
  });
})();

// ── Agent final table ────────────────────────────────────────────
(function() {
  const tbody = document.getElementById("agentTableBody");
  AGENT_STATS.forEach((ag, i) => {
    const meta    = AGENTS[ag.name] || {};
    const color   = meta.color || "#888";
    const invStr  = Object.entries(ag.inventory || {})
      .map(([k,v]) => `<span class="inv-tag">${k.replace('_',' ')}:${v}</span>`)
      .join("") || "—";
    const badge = ag.bankrupt
      ? `<span class="badge badge-bankrupt">BANCARROTA</span>`
      : ag.no_building
      ? `<span class="badge badge-nobuilding">Sin edificio</span>`
      : `<span class="badge badge-active">Activo</span>`;
    const wkCap  = ag.worker_cap || ag.workers;
    const wkPct  = wkCap > 0 ? Math.round(ag.workers / wkCap * 100) : 0;
    const wkBar  = `<div style="display:inline-block;width:${Math.max(2,wkPct)}%;height:5px;background:${color};border-radius:2px;vertical-align:middle"></div>`;
    const capK   = ag.capital || 0;
    const capEff = capK > 0 ? (1 + capK / 200).toFixed(2) : "—";
    const capStr = capK > 0 ? `${capK.toFixed(0)} <span style="opacity:0.65;font-size:0.72em">×${capEff}</span>` : "—";
    const landStr = ag.land > 0 ? `${ag.land} <span style="opacity:0.65;font-size:0.72em">campos</span>` : "—";
    // Merchant trade summary replaces K/land columns
    const isMerch = (ag.deliveries || 0) > 0 || (ag.cargo_count || 0) > 0;
    const kOrCargo = isMerch
      ? `${ag.deliveries||0} envíos`
      : capStr;
    const landOrRev = isMerch
      ? `${(ag.trade_revenue||0).toFixed(0)} PoE`
      : landStr;
    tbody.innerHTML += `
      <tr>
        <td class="num" style="color:var(--gold);font-family:Cinzel">${i+1}</td>
        <td><span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:${color};margin-right:5px;vertical-align:middle"></span>${ag.name}</td>
        <td class="num" style="font-family:Cinzel;font-weight:600">${ag.gold.toFixed(1)}</td>
        <td class="num" title="${ag.workers} / cap ${wkCap}">${ag.workers}/${wkCap} ${wkBar}</td>
        <td class="num" title="${isMerch?'Envíos completados':'Capital (K)'}">${kOrCargo}</td>
        <td class="num" title="${isMerch?'Ingresos totales de comercio':'Tierra'}">${landOrRev}</td>
        <td class="num">${ag.avg_rev.toFixed(1)}</td>
        <td class="num">${ag.peak.toFixed(0)}</td>
        <td>${badge}</td>
      </tr>
      <tr>
        <td></td>
        <td colspan="8" style="font-size:0.72rem;color:var(--ink-light);padding-top:0;padding-bottom:0.4rem">${invStr}</td>
      </tr>`;
  });
})();

// ── Market prices table ───────────────────────────────────────────
(function() {
  const tbody = document.getElementById("marketTableBody");
  MARKET_TBL.forEach(row => {
    const d   = row.delta;
    const cls = d > 0 ? "up" : d < 0 ? "down" : "neutral";
    const arr = d > 0 ? " ▲" : d < 0 ? " ▼" : "";
    tbody.innerHTML += `
      <tr>
        <td><em>${row.resource.replace(/_/g,' ')}</em></td>
        <td class="num neutral">${row.base.toFixed(2)}</td>
        <td class="num" style="font-family:Cinzel;font-weight:600">${row.final.toFixed(2)}</td>
        <td class="num ${cls}">${d.toFixed(1)}%${arr}</td>
        <td class="num">${row.vol_total.toFixed(0)}</td>
      </tr>`;
  });
})();

// ── Event chronicle ───────────────────────────────────────────────
(function() {
  const el = document.getElementById("eventList");
  const evs = [];
  LOG.forEach(t => t.events.forEach(ev => evs.push({turn: t.turn, ...ev})));
  if (!evs.length) {
    el.innerHTML = '<em style="color:var(--ink-light);font-style:italic;padding:0.5rem">No se registraron eventos.</em>';
    return;
  }
  evs.forEach(ev => {
    const n = ev.name || "";
    let cls = "event";
    if (n.includes("CROWN")||n.includes("PENALTY")||n.includes("Alcabala")) cls="crown";
    else if (n.includes("SHIP")) cls="ship";
    else if (n.includes("BANKRUPT")) cls="bkpt";
    el.innerHTML += `
      <div class="event-item ${cls}">
        <span class="event-turn">T ${ev.turn}</span>
        <span class="event-name">${ev.name}</span>
        <span class="event-desc">${ev.description}</span>
      </div>`;
  });
})();

// ── Turn viewer ───────────────────────────────────────────────────
const slider    = document.getElementById("turnSlider");
const turnLabel = document.getElementById("turnLabel");

const RES_LABEL = {
  raw_cotton:"Algodón", cloth:"Paño", clothing:"Ropa",
  sugar_cane:"Caña Azúcar", molasses:"Melaza", rum:"Ron"
};

function renderTurn(idx) {
  const tl    = LOG[idx];
  const prevMp = idx > 0 ? LOG[idx-1].market : tl.market;
  turnLabel.textContent = `Turno ${tl.turn}`;

  // Event banner
  const banner = document.getElementById("turnEventBanner");
  banner.innerHTML = "";
  tl.events.forEach(ev => {
    const n = ev.name || "";
    let cls = "event";
    if (n.includes("CROWN")||n.includes("PENALTY")||n.includes("Alcabala")) cls="crown";
    else if (n.includes("SHIP")) cls="ship";
    else if (n.includes("BANKRUPT")) cls="bkpt";
    banner.innerHTML += `<div class="turn-event-badge ${cls}"><b>${ev.name}</b> — ${ev.description}</div>`;
  });

  // Prices
  const mp = tl.market;
  const pKeys = [
    ["raw_cotton","Algodón crudo"],["cloth","Paño"],["clothing","Ropa"],
    ["sugar_cane","Caña Azúcar"],["molasses","Melaza"],["rum","Ron"],
    ["tobacco_leaf","Hoja Tabaco"],["cured_tobacco","Tabaco Curado"],["cigars","Cigarros"],
    ["cacao_beans","Cacao Grano"],["cacao_paste","Pasta Cacao"],["chocolate","Chocolate"]
  ];
  document.getElementById("turnPrices").innerHTML = pKeys.map(([k,lbl]) => {
    const v = mp[k]||0, p = prevMp[k]||v;
    const cls = v>p?"up":v<p?"down":"";
    const arr = v>p?" ▲":v<p?" ▼":"";
    return `<div class="price-row"><span class="price-name">${lbl}</span><span class="price-val ${cls}">${v.toFixed(2)}${arr}</span></div>`;
  }).join("");

  // Agents
  const sorted = tl.agents.slice().sort((a,b)=>b.gold-a.gold);
  document.getElementById("turnAgents").innerHTML = sorted.map(ag => {
    const meta  = AGENTS[ag.name]||{};
    const color = meta.color||"#888";
    const inv   = Object.entries(ag.inventory||{}).filter(([,v])=>v>0)
      .map(([k,v])=>`${k.replace('_',' ')}:${Math.round(v)}`).join("  ")||"—";
    const wkCap = ag.worker_cap != null ? ag.worker_cap : ag.workers;
    const wkStr = wkCap !== ag.workers ? `${ag.workers}/<span style="opacity:0.6">${wkCap}</span>` : `${ag.workers}`;
    // Capital (K) efficiency tag for weavers
    const capK   = ag.capital || 0;
    const capTag = capK > 0 ? `<span style="font-size:0.68rem;color:#c8a96e;margin-left:0.3rem">K×${(1+capK/200).toFixed(2)}</span>` : "";
    // Land tag for farmers
    const landTag = (ag.land && ag.land > 0) ? `<span style="font-size:0.68rem;color:#27ae60;margin-left:0.3rem">🌾${ag.land}f</span>` : "";
    // Merchant cargo tag
    const cargoCnt = ag.cargo_count || 0;
    const cargoVal = ag.cargo_value || 0;
    const cargoTag = cargoCnt > 0 ? `<span style="font-size:0.68rem;color:#3d7a8a;margin-left:0.3rem">⛵${cargoCnt}(${cargoVal.toFixed(0)}PoE)</span>` : "";
    return `
      <div class="agent-card ${ag.bankrupt?'bankrupt':''}">
        <div class="agent-strip" style="background:${color}"></div>
        <span class="agent-name-cell">${ag.name}${capTag}${landTag}${cargoTag}</span>
        <span class="agent-inv">${inv}</span>
        <span class="agent-workers-cell" title="trabajadores / capacidad" style="font-size:0.72rem;color:${color};min-width:3rem;text-align:right;margin-right:0.4rem">👷${wkStr}</span>
        <span class="agent-gold-cell">${ag.gold.toFixed(0)}</span>
      </div>`;
  }).join("");

  // Trades
  const trades = tl.trades || [];
  const tradeOrder = [
    "raw_cotton","cloth","clothing",
    "sugar_cane","molasses","rum",
    "tobacco_leaf","cured_tobacco","cigars",
    "cacao_beans","cacao_paste","chocolate"
  ];
  let tradeHTML = "";
  let totalUnits = 0;
  // Group by resource
  const byRes = {};
  trades.forEach(tr => {
    if (!byRes[tr.resource]) byRes[tr.resource] = [];
    byRes[tr.resource].push(tr);
    totalUnits += tr.qty;
  });
  tradeOrder.forEach(res => {
    if (!byRes[res]) return;
    byRes[res].forEach(tr => {
      const lbl = RES_LABEL[res] || res.replace(/_/g,' ');
      tradeHTML += `
        <div class="trade-row">
          <span class="trade-res">${lbl}</span>
          <span class="trade-qty">${tr.qty.toFixed(1)}u</span>
          <span class="trade-price">${tr.price.toFixed(2)} PoE</span>
          <span class="trade-parties">${tr.seller} → ${tr.buyer}</span>
        </div>`;
    });
  });
  document.getElementById("turnTrades").innerHTML = tradeHTML || '<em style="color:var(--ink-light);padding:0.5rem;font-size:0.78rem">Sin ventas este turno.</em>';

  // Meta bar
  const taxThis = tl.town ? (tl.town.tax_this_turn||0).toFixed(1) : "—";
  const pool    = tl.town ? (tl.town.labour_pool || 2800) : 2800;
  const avail   = tl.town ? tl.town.available_workers : pool;
  const employed = pool - avail;
  const utilPct  = (employed / Math.max(1, pool) * 100).toFixed(1);
  document.getElementById("metaTrades").textContent = `⚖ ${trades.length} trades`;
  document.getElementById("metaVol").textContent = `📦 ${totalUnits.toFixed(1)} unidades`;
  document.getElementById("metaTax").textContent = `♔ ${taxThis} PoE alcabala`;
  document.getElementById("metaWorkers").textContent = `👷 ${employed} empleados (${utilPct}%)`;

  // Governor treasury & spending summary
  const gov = tl.governor || {};
  const treasury    = gov.treasury || 0;
  const guardsEff   = gov.guards_effectiveness   || 0;
  const patrEff     = gov.patrols_effectiveness  || 0;
  const sanEff      = gov.sanitation_effectiveness || 0;
  const guardsSp    = gov.guards_spend    || 0;
  const patrSp      = gov.patrols_spend   || 0;
  const sanSp       = gov.sanitation_spend|| 0;
  const housingSp   = gov.housing_spend      || 0;
  const housingFund = gov.housing_build_fund  || 0;
  const customsRev  = gov.customs_revenue     || 0;
  const totalSpend  = guardsSp + patrSp + sanSp + housingSp;
  let govStr = `♚ Tesoro:${treasury.toFixed(0)}PoE  Gasto:${totalSpend.toFixed(1)}PoE`;
  if (guardsSp > 0)  govStr += `  guardias:${guardsSp.toFixed(1)}(${(guardsEff*100).toFixed(0)}%)`;
  if (patrSp > 0)    govStr += `  patrullas:${patrSp.toFixed(1)}(${(patrEff*100).toFixed(0)}%)`;
  if (sanSp > 0)     govStr += `  sanidad:${sanSp.toFixed(1)}(${(sanEff*100).toFixed(0)}%)`;
  if (housingSp > 0) govStr += `  vivienda:${housingSp.toFixed(1)}(fondo:${housingFund.toFixed(0)})`;
  if (customsRev > 0) govStr += `  ⚓arancel:+${customsRev.toFixed(1)}PoE`;
  // Show active tariffs from directives
  const directives = gov.directives || {};
  const tariffs = directives.import_tariffs || {};
  const tariffList = Object.entries(tariffs).filter(([,v])=>v>0).map(([g,v])=>`${g}=${(v*100).toFixed(0)}%`);
  if (tariffList.length) govStr += `  [aranceles: ${tariffList.join(', ')}]`;
  document.getElementById("metaGov").textContent = govStr;
}

slider.addEventListener("input", e => {
  renderTurn(parseInt(e.target.value));
  updateGovPanel(parseInt(e.target.value));
});
renderTurn(parseInt(slider.value));
updateGovPanel(parseInt(slider.value));

// ── Governor Treasury chart ──────────────────────────────────────
_mkChart(document.getElementById("treasuryChart"), {
  type: "line",
  data: { labels: TURNS, datasets: [{
    label: "Tesorería (PoE)",
    data: GOV_TREASURY,
    borderColor: "#c9922a",
    backgroundColor: "rgba(201,146,42,0.15)",
    fill: true,
    borderWidth: 2, tension: 0.3, pointRadius: 1,
  }] },
  options: {...baseOpts, scales: {
    x: { ticks: { font: { size: 9 }, color: "#9e7a4a" }, grid: { color: "rgba(158,122,74,0.15)" } },
    y: { beginAtZero: true, ticks: { font: { size: 9 }, color: "#9e7a4a" }, grid: { color: "rgba(158,122,74,0.15)" },
         title: { display: true, text: "PoE", color: "#9e7a4a", font: { size: 10 } } }
  }}
});

// ── Governor Spending stacked bar chart ──────────────────────────
_mkChart(document.getElementById("spendingChart"), {
  type: "bar",
  data: { labels: TURNS, datasets: GOV_SPENDING },
  options: {...baseOpts,
    scales: {
      x: { stacked: true, ticks: { font: { size: 9 }, color: "#9e7a4a" }, grid: { color: "rgba(158,122,74,0.15)" } },
      y: { stacked: true, beginAtZero: true, ticks: { font: { size: 9 }, color: "#9e7a4a" }, grid: { color: "rgba(158,122,74,0.15)" },
           title: { display: true, text: "PoE/turno", color: "#9e7a4a", font: { size: 10 } } }
    },
    plugins: { ...baseOpts.plugins, tooltip: { ...baseOpts.plugins.tooltip, mode: "index" } }
  }
});

// ── Tax rate chart ───────────────────────────────────────────────
_mkChart(document.getElementById("taxRateChart"), {
  type: "line",
  data: { labels: TURNS, datasets: [{
    label: "Alcabala (%)",
    data: GOV_TAX,
    borderColor: "#8e44ad",
    backgroundColor: "rgba(142,68,173,0.10)",
    fill: true,
    borderWidth: 2, tension: 0.1, pointRadius: 0,
    stepped: "before",
  }] },
  options: {...baseOpts, scales: {
    x: { ticks: { font: { size: 9 }, color: "#9e7a4a" }, grid: { color: "rgba(158,122,74,0.15)" } },
    y: { beginAtZero: true, ticks: { font: { size: 9 }, color: "#9e7a4a", callback: v => v.toFixed(1)+"%" }, grid: { color: "rgba(158,122,74,0.15)" } }
  }}
});

// ── Gini chart (governor tab copy) ───────────────────────────────
_mkChart(document.getElementById("giniChartGov"), {
  type: "line",
  data: { labels: TURNS, datasets: GINI_DATASETS_GOV },
  options: {...baseOpts, scales: {
    x: { ticks: { font: { size: 9 }, color: "#9e7a4a" }, grid: { color: "rgba(158,122,74,0.15)" } },
    y: { min: 0, max: 1, ticks: { font: { size: 9 }, color: "#9e7a4a" }, grid: { color: "rgba(158,122,74,0.15)" } }
  }}
});

// ── Money flow chart ─────────────────────────────────────────────
_mkChart(document.getElementById("moneyFlowChart"), {
  type: "line",
  data: { labels: TURNS, datasets: MONEY_FLOW },
  options: {...baseOpts, scales: {
    x: { ticks: { font: { size: 9 }, color: "#9e7a4a" }, grid: { color: "rgba(158,122,74,0.15)" } },
    y: { ticks: { font: { size: 9 }, color: "#9e7a4a" }, grid: { color: "rgba(158,122,74,0.15)" },
         title: { display: true, text: "Δ Oro (PoE/turno)", color: "#9e7a4a", font: { size: 10 } } }
  }, plugins: { ...baseOpts.plugins,
    tooltip: { ...baseOpts.plugins.tooltip,
      callbacks: { label: ctx => ctx.dataset.label + ": " + (ctx.parsed.y >= 0 ? "+" : "") + ctx.parsed.y.toFixed(1) + " PoE" } } }
  }
});

// ── Price heatmap ─────────────────────────────────────────────────
(function() {
  const hm      = HEATMAP_DATA;
  const turns   = hm.turns;
  const nT      = turns.length;
  const nR      = hm.resources.length;
  // Show at most 50 turn columns (every Nth)
  const stride  = nT <= 50 ? 1 : Math.ceil(nT / 50);
  const cols    = turns.filter((_, i) => i % stride === 0);

  // Color: ratio < 1 → green shade, ratio = 1 → neutral, ratio > 1 → red shade
  function heatColor(ratio) {
    if (ratio <= 1.0) {
      // green: ratio 0.3 = #27ae60 full, 1.0 = neutral beige
      const t = Math.max(0, (1.0 - ratio) / 0.7);
      const r = Math.round(244 - t * (244-39));
      const g = Math.round(234 - t * (234-174));
      const b = Math.round(213 - t * (213-96));
      return `rgb(${r},${g},${b})`;
    } else {
      // red: ratio 1.0 = neutral, 2.0+ = #c0392b full red
      const t = Math.min(1, (ratio - 1.0) / 1.0);
      const r = Math.round(244 + t * (192-244));
      const g = Math.round(234 - t * (234-57));
      const b = Math.round(213 - t * (213-43));
      return `rgb(${r},${g},${b})`;
    }
  }

  let html = '<table class="heatmap-table"><thead><tr><th style="text-align:right">Turno→</th>';
  cols.forEach(t => { html += `<th>${t}</th>`; });
  html += '</tr></thead><tbody>';

  hm.resources.forEach((res, ri) => {
    html += `<tr><td class="heatmap-row-lbl">${hm.labels[ri]}</td>`;
    turns.forEach((t, ti) => {
      if (ti % stride !== 0) return;
      const ratio = hm.ratios[res][ti] || 1;
      const bg    = heatColor(ratio);
      const title = `T${t}: ×${ratio.toFixed(2)}`;
      html += `<td style="background:${bg}" title="${title}"></td>`;
    });
    html += '</tr>';
  });

  html += '</tbody></table>';
  document.getElementById("priceHeatmap").innerHTML = html;
})();

// ── Ciudad: Population vs Capacity chart ─────────────────────────
_mkChart(document.getElementById("popCapacityChart"), {
  type: "line",
  data: {
    labels: TURNS,
    datasets: [
      {
        label: "Población",
        data: POP_SERIES,
        borderColor: "#c0392b", backgroundColor: "rgba(192,57,43,0.12)",
        borderWidth: 2, pointRadius: 0, fill: false, tension: 0.3,
      },
      {
        label: "Capacidad vivienda",
        data: CAPACITY_SERIES,
        borderColor: "#27ae60", backgroundColor: "rgba(39,174,96,0.10)",
        borderWidth: 2, pointRadius: 0, fill: false, tension: 0.1,
        borderDash: [5, 3],
      },
    ]
  },
  options: {
    ...baseOpts,
    scales: {
      x: { ...baseOpts.scales.x },
      y: {
        ...baseOpts.scales.y,
        title: { display: true, text: "Personas", color: "#9e7a4a", font: { size: 10 } },
      }
    },
    plugins: {
      ...baseOpts.plugins,
      annotation: {
        annotations: {
          villa: {
            type: "line", yMin: 1500, yMax: 1500,
            borderColor: "#e8b84b", borderWidth: 1, borderDash: [4, 4],
            label: { content: "Villa 1,500", enabled: true, position: "end",
                      color: "#e8b84b", font: { size: 9 } },
          }
        }
      }
    }
  }
});

// ── Ciudad: Happiness by stratum chart ───────────────────────────
_mkChart(document.getElementById("happinessStratumChart"), {
  type: "line",
  data: {
    labels: TURNS,
    datasets: [
      {
        label: "General",
        data: HAPPINESS_DATA.overall,
        borderColor: "#8e44ad", backgroundColor: "transparent",
        borderWidth: 2.5, pointRadius: 0, tension: 0.3,
      },
      {
        label: "Pobres (60%)",
        data: HAPPINESS_DATA.poor,
        borderColor: "#e67e22", backgroundColor: "transparent",
        borderWidth: 1.5, pointRadius: 0, tension: 0.3,
      },
      {
        label: "Clases medias (30%)",
        data: HAPPINESS_DATA.middle,
        borderColor: "#2980b9", backgroundColor: "transparent",
        borderWidth: 1.5, pointRadius: 0, tension: 0.3,
      },
      {
        label: "Élite (10%)",
        data: HAPPINESS_DATA.high,
        borderColor: "#c0392b", backgroundColor: "transparent",
        borderWidth: 1.5, pointRadius: 0, tension: 0.3,
        borderDash: [4, 2],
      },
    ]
  },
  options: {
    ...baseOpts,
    scales: {
      x: { ...baseOpts.scales.x },
      y: {
        ...baseOpts.scales.y,
        min: 0, max: 1,
        title: { display: true, text: "Índice de contento", color: "#9e7a4a", font: { size: 10 } },
        ticks: { ...baseOpts.scales.y.ticks,
                  callback: v => (v * 100).toFixed(0) + "%" },
      }
    },
    plugins: {
      ...baseOpts.plugins,
      annotation: {
        annotations: {
          threshold: {
            type: "line", yMin: 0.65, yMax: 0.65,
            borderColor: "#27ae60", borderWidth: 1, borderDash: [4, 4],
            label: { content: "Umbral crecimiento 65%", enabled: true, position: "end",
                      color: "#27ae60", font: { size: 9 } },
          }
        }
      }
    }
  }
});

// ── Ciudad: Housing build fund chart ─────────────────────────────
_mkChart(document.getElementById("buildFundChart"), {
  type: "line",
  data: {
    labels: TURNS,
    datasets: [{
      label: "Fondo de construcción (PoE)",
      data: BUILD_FUND_SERIES,
      borderColor: "#9e7a4a", backgroundColor: "rgba(158,122,74,0.15)",
      borderWidth: 2, pointRadius: 0, fill: true, tension: 0.2,
    }]
  },
  options: {
    ...baseOpts,
    scales: {
      x: { ...baseOpts.scales.x },
      y: {
        ...baseOpts.scales.y,
        min: 0,
        title: { display: true, text: "PoE acumulados", color: "#9e7a4a", font: { size: 10 } },
      }
    }
  }
});

// ── Governor control panel updater ───────────────────────────────
function updateGovPanel(idx) {
  const gov = LOG[idx].governor || {};
  const gs = gov.guards_spend     || 0;
  const ps = gov.patrols_spend    || 0;
  const ss = gov.sanitation_spend || 0;
  const hs = gov.housing_spend    || 0;
  const hf = gov.housing_build_fund || 0;
  const tr = gov.treasury         || 0;
  const tx = (gov.tax_rate        || 0.04) * 100;

  document.getElementById("govSliderGuards").value  = gs;
  document.getElementById("govSliderPatrols").value = ps;
  document.getElementById("govSliderSanit").value   = ss;
  document.getElementById("govSliderHousing").value = hs;

  document.getElementById("govValGuards").textContent   = gs.toFixed(1) + " PoE";
  document.getElementById("govValPatrols").textContent  = ps.toFixed(1) + " PoE";
  document.getElementById("govValSanit").textContent    = ss.toFixed(1) + " PoE";
  document.getElementById("govValHousing").textContent  = hs.toFixed(1) + " PoE (fondo: " + hf.toFixed(0) + ")";

  document.getElementById("govTreasuryDisplay").textContent = tr.toFixed(0) + " PoE";
  document.getElementById("govTaxDisplay").textContent       = tx.toFixed(1) + "%";
}

// ── Player Directives Controls ──────────────────────────────────
(function() {
  const btn = document.getElementById('applyDirectivesBtn');
  if (!btn) return;

  const statusEl = document.getElementById('directivesStatus');

  btn.addEventListener('click', () => {
    const payload = {
      spending_caps: {
        guards:     parseFloat(document.getElementById('capSliderGuards').value),
        patrols:    parseFloat(document.getElementById('capSliderPatrols').value),
        sanitation: parseFloat(document.getElementById('capSliderSanit').value),
        housing:    parseFloat(document.getElementById('capSliderHousing').value),
      },
      tax_rate_override: parseFloat(document.getElementById('taxSlider').value) / 100,
      import_tariffs: (function() {
        // Collect all tariff_<good> inputs dynamically
        const t = {};
        document.querySelectorAll('input[id^="tariff_"]').forEach(el => {
          const good = el.id.replace('tariff_', '');
          const pct  = parseFloat(el.value) || 0;
          if (pct > 0) t[good] = pct / 100;
        });
        return t;
      })(),
    };

    statusEl.textContent = 'Enviando directivas...';
    fetch('/directives', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    })
    .then(res => res.json())
    .then(data => {
      if (data.status === 'applied') {
        statusEl.textContent = `Directivas aplicadas para el próximo turno. ${data.summary}`;
      } else {
        statusEl.textContent = `Error: ${data.error}`;
      }
    })
    .catch(err => {
      statusEl.textContent = 'Error de conexión. ¿Está el servidor Flask activo?';
      console.error("Directives POST error:", err);
    });
  });
})();
