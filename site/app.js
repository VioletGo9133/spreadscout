/* Source content is rendered as text; no credentials or private API calls in the browser. */
"use strict";
const payload = window.PRICE_DATA;
const { database: db, analysis, coverage } = payload;
const products = new Map(db.products.map(p => [p.product_id, p]));
const observations = new Map(db.observations.map(o => [o.observation_id, o]));
const platforms = ["eBay", "Amazon", "Temu", "Shopee", "AliExpress", "1688"];
let view = "opportunities", visible = [], headings = [];
const el = (tag, text, cls) => { const n = document.createElement(tag); if (text !== undefined) n.textContent = text; if (cls) n.className = cls; return n; };
const value = v => v === null || v === undefined ? "Unknown" : v;
const decimal = (v, n = 2) => typeof v === "number" && Number.isFinite(v) ? v.toFixed(n) : "Unknown";
const unit = o => o.price && o.pack_quantity ? `${o.currency} ${decimal(o.price / o.pack_quantity, 4)}` : "Unknown";
const packPrice = o => o.price === null ? "Unknown" : `${o.currency} ${decimal(o.price)}${o.price_high ? `–${decimal(o.price_high)}` : ""}`;
const stock = o => o.in_stock === true ? "Shown in stock" : o.in_stock === false ? "Out of stock" : "Stock unconfirmed";
const label = s => s.replaceAll("_", " ");
const source = url => { try { const u = new URL(url); if (u.protocol !== "https:") return el("span", "Unavailable"); const a = el("a", u.hostname); a.href = u.href; a.target = "_blank"; a.rel = "noopener noreferrer"; return a; } catch { return el("span", "Unavailable"); } };
const secondary = (title, sub, cls) => { const n = el("div", title, cls); n.append(el("span", sub, "secondary")); return n; };
const productButton = id => { const b = el("button", products.get(id).name, "product-link"); b.addEventListener("click", () => openProduct(id)); return b; };
const latest = db.refresh_log.at(-1);
const stats = [[db.products.length, "Product families"], [db.observations.length, "Price observations"], [analysis.pairs.filter(p => p.actionable).length, "Qualified opportunities"], [analysis.stability.filter(s => s.stable).length, "Stable product families"]];
stats.forEach(([v, text]) => { const c = el("div", undefined, "stat"); c.append(el("div", String(v), "value"), el("div", text, "label")); document.querySelector("#stats").append(c); });
document.querySelector("#runline").textContent = `Report: ${payload.generated_for} · Collection: ${latest.run_at.slice(0, 10)} · ${label(latest.status)}`;
for (const c of [...new Set(db.products.map(p => p.category))].sort()) { const o = el("option", c); o.value = c; document.querySelector("#category").append(o); }
for (const p of platforms) {
  const o = el("option", p); o.value = p; document.querySelector("#platform").append(o);
  const b = el("button", p); b.append(el("b", String(db.observations.filter(o => o.platform === p).length))); b.title = `Show ${p} observations`;
  b.addEventListener("click", () => { document.querySelector("#platform").value = p; document.querySelector("#search").value = ""; document.querySelector("#category").value = ""; setView("observations"); document.querySelector(".tabs").scrollIntoView({ behavior: "smooth", block: "start" }); });
  document.querySelector("#platform-strip").append(b);
}
function setView(next) {
  view = next;
  document.querySelectorAll(".tabs button").forEach(x => { x.classList.toggle("active", x.dataset.view === next); x.setAttribute("aria-pressed", String(x.dataset.view === next)); });
  render();
}
function pairStatus(p) {
  const retail = observations.get(p.retail_id);
  if (p.actionable) return "Qualified";
  if (retail.in_stock === false) return "Out of stock";
  if ((retail.notes || "").toLowerCase().includes("anomaly")) return "Price anomaly";
  return p.verified_multiple !== null ? "Verified spread; incomplete" : "Unverified lead";
}
function render() {
  const q = document.querySelector("#search").value.toLowerCase();
  const cat = document.querySelector("#category").value, platform = document.querySelector("#platform").value;
  const research = document.querySelector("#research").checked;
  document.querySelector("#research-control").style.display = view === "opportunities" ? "flex" : "none";
  document.querySelector("#platform").disabled = view === "categories";
  let rows;
  if (view === "opportunities") {
    headings = ["Product", "Retail / market", "Retail per unit", "Supply per unit", "Price spread", "Contribution / pack", "Evidence status"];
    rows = analysis.pairs.filter(p => research || p.actionable).sort((a, b) => (b.verified_multiple ?? b.research_multiple ?? -1) - (a.verified_multiple ?? a.research_multiple ?? -1)).map(p => {
      const r = observations.get(p.retail_id), s = observations.get(p.supply_id), ratio = p.verified_multiple ?? p.research_multiple;
      return { product_id: p.product_id, platform: p.retail_platform, pair: p, cells: [products.get(p.product_id).name, `${p.retail_platform} / ${r.market}`, unit(r), unit(s), ratio === null ? "Unknown" : `${decimal(ratio, 1)}×`, p.contribution_usd_per_pack === null ? "Unknown" : `USD ${decimal(p.contribution_usd_per_pack)}`, pairStatus(p)] };
    });
  } else if (view === "products") {
    headings = ["Product", "ID", "Category", "Matching requirements", "Observations"];
    rows = db.products.map(p => ({ product_id: p.product_id, cells: [p.name, p.product_id, p.category, p.match_notes, db.observations.filter(o => o.product_id === p.product_id && (!platform || o.platform === platform)).length] }));
  } else if (view === "observations") {
    headings = ["Product / ID", "Platform / market", "Pack price", "Quantity", "Specification", "Retrieved / quote date", "Source", "Evidence notes"];
    rows = db.observations.map(o => ({ product_id: o.product_id, platform: o.platform, obs: o, cells: [`${products.get(o.product_id).name} · ${o.observation_id}`, `${o.platform} / ${o.market}`, packPrice(o), value(o.pack_quantity), value(o.spec), `${o.observed_at.slice(0, 10)} / ${o.quoted_at ?? "Unknown"}`, o.source_url, `${label(o.evidence_type)}: ${o.notes}`] }));
  } else if (view === "categories") {
    headings = ["Category", "Tracked products", "Sufficient history", "Stable products", "Stability score", "Evidence status"];
    rows = analysis.categories.map(c => ({ category: c.category, cells: [c.category, c.tracked_products, c.qualified_products, c.stable_products, c.score ?? "Not ranked", c.status] }));
  } else {
    headings = ["Product", "Platform", "Observations", "Last retrieved", "Evidence status"];
    rows = coverage.map(c => ({ product_id: c.product_id, platform: c.platform, cells: [c.product, c.platform, c.observations, value(c.latest_retrieval), c.status] }));
  }
  visible = rows.filter(r => (!cat || (r.category ?? products.get(r.product_id)?.category) === cat) && (!platform || !r.platform || r.platform === platform) && r.cells.join(" ").toLowerCase().includes(q));
  const wrap = document.querySelector("#table-wrap"); wrap.replaceChildren();
  document.querySelector("#count").textContent = `${visible.length} rows · Click a product for source details`;
  if (!visible.length) {
    const empty = el("div", undefined, "empty");
    empty.append(el("b", view === "opportunities" && !research ? "No qualified opportunities yet" : "No matching observations"), el("span", view === "opportunities" && !research ? "The current leads still need verified quotes, complete costs and comparable demand history." : "Try another marketplace, category or search. Missing data remains visible in Coverage."));
    if (view === "opportunities" && !research) { const b = el("button", "Explore research leads"); b.addEventListener("click", () => { document.querySelector("#research").checked = true; render(); }); empty.append(b); }
    wrap.append(empty); return;
  }
  const table = el("table"), head = el("thead"), hr = el("tr"), body = el("tbody");
  headings.forEach(h => { const th = el("th", h); th.scope = "col"; hr.append(th); }); head.append(hr); table.append(head, body);
  visible.forEach(r => {
    const tr = el("tr");
    r.cells.forEach((c, i) => {
      const td = el("td");
      if (i === 0 && r.product_id) { td.append(productButton(r.product_id)); if (r.obs) td.append(el("span", r.obs.observation_id, "secondary")); }
      else if (view === "observations" && i === 6) td.append(source(r.obs.source_url));
      else if (view === "opportunities" && i === 4) td.append(secondary(c, r.pair.verified_multiple === null ? "Unverified ratio" : "Reviewed ratio", "ratio" + (r.pair.verified_multiple !== null ? " verified" : "")));
      else if (view === "opportunities" && i === 6) { const p = r.pair; td.append(el("span", c, "pill" + (p.actionable ? " good" : c === "Price anomaly" || c === "Out of stock" ? " danger" : "")), el("span", `${p.blocked_by.length} checks · ${p.missing_costs.length} cost gaps`, "secondary")); }
      else td.textContent = String(c);
      if ((view === "observations" && [4, 7].includes(i)) || (view === "products" && i === 3)) td.className = "note-cell";
      if ((view === "opportunities" && [2, 3, 5].includes(i)) || (view === "observations" && i === 2)) td.classList.add("amount");
      tr.append(td);
    }); body.append(tr);
  }); wrap.append(table);
}
const dialog = document.querySelector("#product-dialog");
function openProduct(id, updateHash = true) {
  const p = products.get(id); if (!p) return;
  const content = document.querySelector("#product-content"); content.replaceChildren();
  const title = el("h2", p.name); title.id = "product-title";
  content.append(title, el("p", `${p.product_id} · ${p.category}`, "product-meta"), el("div", `Match before comparing: ${p.match_notes}`, "product-rules"));
  const stability = analysis.stability.find(s => s.product_id === id);
  if (stability) content.append(el("p", `Comparable history: ${stability.history_weeks} weeks · Independent verified suppliers: ${stability.independent_suppliers} · Stability: ${stability.stable ? "Established in observed period" : "Not established"}`, "product-meta"));
  for (const side of ["retail", "supply"]) {
    const list = db.observations.filter(o => o.product_id === id && o.side === side).sort((a, b) => b.observed_at.localeCompare(a.observed_at));
    content.append(el("h3", `${side === "retail" ? "Retail observations" : "1688 supply leads"} · ${list.length}`, "dialog-section"));
    if (!list.length) { content.append(el("p", "No usable quote collected yet.", "product-meta")); continue; }
    const grid = el("div", undefined, "listing-grid");
    for (const o of list) {
      const card = el("article", undefined, "listing-card");
      card.append(el("div", `${o.platform} / ${o.market} · ${o.observation_id}`, "label"), el("div", packPrice(o), "price"), el("p", `${value(o.pack_quantity)} pieces / pack · ${unit(o)} per unit`), el("p", o.spec), el("p", `${stock(o)}${o.side === "supply" ? ` · MOQ: ${value(o.moq)} pieces` : ""}`), el("p", `Retrieved ${o.observed_at.slice(0, 10)} · Quote date: ${o.quoted_at ?? "Unknown"}`));
      if (o.sold_display) card.append(el("p", `Displayed sold: ${o.sold_display} · Period unspecified`));
      card.append(el("p", `${label(o.evidence_type)}. ${o.notes}`, "source-note"), source(o.source_url)); grid.append(card);
    } content.append(grid);
  }
  if (!dialog.open) dialog.showModal();
  if (updateHash) history.replaceState(null, "", `#product-${id}`);
}
function closeProduct() { dialog.close(); history.replaceState(null, "", location.pathname + location.search); }
document.querySelector("#close-dialog").addEventListener("click", closeProduct);
dialog.addEventListener("cancel", () => history.replaceState(null, "", location.pathname + location.search));
dialog.addEventListener("click", event => { if (event.target === dialog) { const r = dialog.getBoundingClientRect(); if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) closeProduct(); } });
document.querySelectorAll(".tabs button").forEach(b => b.addEventListener("click", () => setView(b.dataset.view)));
for (const id of ["search", "category", "platform", "research"]) document.getElementById(id).addEventListener("input", render);
document.querySelector("#download").addEventListener("click", () => {
  const cell = v => { let s = String(v ?? ""); if (/^[\s]*[=+@-]/.test(s)) s = "'" + s; return '"' + s.replaceAll('"', '""') + '"'; };
  const csv = [headings, ...visible.map(r => r.cells)].map(r => r.map(cell).join(",")).join("\r\n");
  const u = URL.createObjectURL(new Blob(["\uFEFF" + csv], { type: "text/csv;charset=utf-8" }));
  const a = el("a"); a.href = u; a.download = `spreadscout-${view}-${payload.generated_for}.csv`; a.click(); setTimeout(() => URL.revokeObjectURL(u), 1000);
});
setView("opportunities");
if (/^#product-P\d+$/.test(location.hash)) openProduct(location.hash.slice(9), false);
