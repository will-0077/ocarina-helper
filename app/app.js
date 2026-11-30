/* 时之笛辅助器 — 原创应用代码 (AGPL-3.0)
 * 数据: app/data/atlas.json (由 tools/build_data.py 生成)
 * 地图图片: 运行时从公开 CDN 加载，带多级回退。
 */
"use strict";

const $ = (s) => document.querySelector(s);

const CAT_STYLE = {
  chest:     { color: "#e8a33d", icon: "🧰" },
  keyitem:   { color: "#e8c268", icon: "🗝️" },
  gs:        { color: "#d4d94f", icon: "🕷️" },
  heart:     { color: "#e85d75", icon: "💗" },
  container: { color: "#e83d4f", icon: "❤️" },
  bottle:    { color: "#7bc96f", icon: "🍶" },
  fairy:     { color: "#f09ae0", icon: "✨" },
  bean:      { color: "#8fd14f", icon: "🌱" },
  thought:   { color: "#4fc3f7", icon: "💬" },
};

const BASE_SIZE = 1000; // 地图内容逻辑宽度(px)，高度按 aspect 换算

const state = {
  atlas: null,
  placeId: "world",       // 'world' 或 place.id
  mapId: null,            // 当前楼层 id
  cats: new Set(),        // 启用中的分类
  collected: new Set(),   // 已收集 marker id
  search: "",
  // 视口变换
  tx: 0, ty: 0, z: 1, fitZ: 1,
};

const store = {
  load() {
    try {
      const raw = localStorage.getItem("oot-helper:v1");
      if (raw) {
        const d = JSON.parse(raw);
        state.collected = new Set(d.collected || []);
        if (Array.isArray(d.cats) && d.cats.length) state.cats = new Set(d.cats);
      }
    } catch (e) { /* 忽略损坏的存档 */ }
  },
  save() {
    localStorage.setItem("oot-helper:v1", JSON.stringify({
      collected: [...state.collected],
      cats: [...state.cats],
    }));
  },
};

/* ---------------- 数据加载 ---------------- */

async function loadAtlas() {
  if (window.ATLAS_DATA) {
    state.atlas = window.ATLAS_DATA;
  } else {
    const res = await fetch("data/atlas.json");
    if (!res.ok) throw new Error("atlas.json 加载失败");
    state.atlas = await res.json();
  }
  if (!state.cats.size) state.atlas.categories.forEach((c) => state.cats.add(c.key));
}

/* ---------------- 图片 URL 与回退 ---------------- */

function imageCandidates(path) {
  return state.atlas.meta.imageBases.map((b) => b + path);
}

function setMapImage(path) {
  const img = $("#mapImg");
  const urls = imageCandidates(path);
  let i = 0;
  $("#mapLoading").style.display = "flex";
  $("#mapError").hidden = true;
  img.style.visibility = "hidden";
  img.onload = () => {
    $("#mapLoading").style.display = "none";
    img.style.visibility = "visible";
  };
  img.onerror = () => {
    i += 1;
    if (i < urls.length) {
      img.src = urls[i];
    } else {
      $("#mapLoading").style.display = "none";
      $("#mapError").hidden = false;
    }
  };
  img.src = urls[0];
}

$("#retryBtn").addEventListener("click", () => renderMap());

/* ---------------- 当前视图数据 ---------------- */

function currentPlace() {
  if (state.placeId === "world") return null;
  return state.atlas.places.find((p) => p.id === state.placeId) || null;
}

function currentMap() {
  if (state.placeId === "world") {
    const w = state.atlas.meta.world;
    return { id: "world", label: "全图", image: w.image, aspect: w.width / w.height };
  }
  const p = currentPlace();
  if (!p || !p.maps.length) return null;
  return p.maps.find((m) => m.id === state.mapId) || p.maps[0];
}

function markersOf(placeId, mapId) {
  return state.atlas.markers.filter((m) => m.place === placeId && m.map === mapId);
}

/* ---------------- 侧边栏 ---------------- */

function placeProgress(pid) {
  const ms = state.atlas.markers.filter((m) => m.place === pid);
  if (!ms.length) return null;
  const got = ms.filter((m) => state.collected.has(m.id)).length;
  return { got, total: ms.length };
}

function renderSidebar() {
  const nav = $("#placeList");
  nav.innerHTML = "";
  const q = state.search.trim().toLowerCase();

  const addItem = (id, name, sub, extra) => {
    const b = document.createElement("button");
    b.className = "placeItem" + (state.placeId === id ? " active" : "");
    let badge = "";
    if (id !== "world") {
      const pr = placeProgress(id);
      if (pr) badge = `<span class="pbadge${pr.got === pr.total ? " done" : ""}">${pr.got}/${pr.total}</span>`;
    }
    b.innerHTML = `<span class="pname">${name}${sub ? `<span class="en">${sub}</span>` : ""}</span>${extra || ""}${badge}`;
    b.addEventListener("click", () => { selectPlace(id); closeSidebar(); });
    nav.appendChild(b);
  };

  const worldEntry = () => addItem("world", "🌍 海拉鲁全图", "Hyrule World Map");
  if (!q || "海拉鲁全图hyrule".includes(q.replace(/\s/g, ""))) worldEntry();

  const groups = [
    ["zone", "🌳 世界区域"],
    ["dungeon", "🏛️ 迷宫神殿"],
  ];
  for (const [kind, title] of groups) {
    const list = state.atlas.places.filter((p) =>
      p.kind === kind && (!q || p.name.toLowerCase().includes(q) || p.nameEn.toLowerCase().includes(q)));
    if (!list.length) continue;
    const g = document.createElement("div");
    g.className = "groupTitle";
    g.textContent = title;
    nav.appendChild(g);
    for (const p of list) {
      const floors = p.maps.length > 1 ? `<span class="floors">${p.maps.length} 层</span>` : "";
      addItem(p.id, p.name, p.nameEn, floors);
    }
  }
}

$("#searchInput").addEventListener("input", (e) => {
  state.search = e.target.value;
  renderSidebar();
});

/* 移动端抽屉 */
const openSidebar = () => { $("#sidebar").classList.add("open"); $("#sidebarMask").classList.add("show"); };
const closeSidebar = () => { $("#sidebar").classList.remove("open"); $("#sidebarMask").classList.remove("show"); };
$("#menuBtn").addEventListener("click", openSidebar);
$("#sidebarMask").addEventListener("click", closeSidebar);

/* ---------------- 顶部：楼层与分类 ---------------- */

function renderFloorTabs() {
  const tabs = $("#floorTabs");
  tabs.innerHTML = "";
  const p = currentPlace();
  if (!p || p.maps.length <= 1) return;
  for (const m of p.maps) {
    const b = document.createElement("button");
    b.className = "floorTab" + (m.id === currentMap().id ? " active" : "");
    b.textContent = m.label;
    b.addEventListener("click", () => { state.mapId = m.id; renderAll(false); });
    tabs.appendChild(b);
  }
}

function renderCatBar() {
  const bar = $("#catBar");
  bar.innerHTML = "";
  const mapId = currentMap() ? currentMap().id : null;
  for (const c of state.atlas.categories) {
    const style = CAT_STYLE[c.key] || {};
    // 统计当前楼层该分类的数量（世界地图统计全部）
    const cnt = state.placeId === "world"
      ? state.atlas.markers.filter((m) => m.cat === c.key).length
      : state.atlas.markers.filter((m) => m.place === state.placeId && m.map === mapId && m.cat === c.key).length;
    if (state.placeId === "world" && cnt === 0) continue;
    const on = state.cats.has(c.key);
    const b = document.createElement("button");
    b.className = "catChip " + (on ? "on" : "off");
    b.style.setProperty("--c", style.color || "#999");
    b.innerHTML = `<span class="dot"></span><span>${style.icon || ""} ${c.name}</span><span class="cnt">${cnt}</span>`;
    b.addEventListener("click", () => {
      on ? state.cats.delete(c.key) : state.cats.add(c.key);
      store.save();
      renderCatBar(); renderMarkers(); renderStatus();
    });
    bar.appendChild(b);
  }
}

$("#filterBtn").addEventListener("click", () => $("#catBar").classList.toggle("collapsed"));

/* ---------------- 地图渲染 ---------------- */

function renderMap() {
  const m = currentMap();
  const content = $("#mapContent");
  const layer = $("#markerLayer");
  if (!m) {
    $("#mapImg").style.visibility = "hidden";
    $("#mapLoading").style.display = "none";
    $("#mapError").hidden = false;
    $("#mapError").querySelector("div").textContent = "😕 该区域暂无地图数据";
    layer.innerHTML = "";
    return;
  }
  const h = Math.round(BASE_SIZE / m.aspect);
  content.style.width = BASE_SIZE + "px";
  content.style.height = h + "px";
  setMapImage(m.image);
  fitMap();
  renderMarkers();
}

function renderMarkers() {
  const layer = $("#markerLayer");
  layer.innerHTML = "";
  const m = currentMap();
  if (!m) return;

  if (state.placeId === "world") {
    // 世界地图：标各地区入口
    for (const p of state.atlas.places) {
      if (!p.pin) continue;
      const el = document.createElement("div");
      el.className = "marker";
      el.style.left = (p.pin.x * 100) + "%";
      el.style.top = (p.pin.y * 100) + "%";
      el.innerHTML = `<div class="pin" style="--c:${p.kind === "dungeon" ? "#e8a33d" : "#4fc3f7"}">${p.kind === "dungeon" ? "🏛" : "📍"}</div>`;
      el.title = p.name;
      el.addEventListener("click", (ev) => { ev.stopPropagation(); selectPlace(p.id); });
      layer.appendChild(el);
    }
    return;
  }

  for (const mk of markersOf(state.placeId, m.id)) {
    if (!state.cats.has(mk.cat)) continue;
    const style = CAT_STYLE[mk.cat] || {};
    const el = document.createElement("div");
    el.className = "marker" + (state.collected.has(mk.id) ? " collected" : "");
    el.style.left = (mk.x * 100) + "%";
    el.style.top = (mk.y * 100) + "%";
    el.innerHTML = `<div class="pin" style="--c:${style.color || "#999"}">${style.icon || "•"}</div>`;
    el.addEventListener("click", (ev) => { ev.stopPropagation(); openPopup(mk); });
    layer.appendChild(el);
  }
  updateMarkerScale();
}

/* 标记保持恒定视觉尺寸（反向缩放） */
function updateMarkerScale() {
  const s = Math.min(1.6, Math.max(0.35, 1 / state.z * state.fitZ));
  document.querySelectorAll("#markerLayer .marker .pin").forEach((p) => {
    p.style.transform = `scale(${s})`;
  });
}

/* ---------------- 平移缩放 ---------------- */

const view = () => $("#mapView");

function clampView() {
  const vw = view().clientWidth, vh = view().clientHeight;
  const cw = BASE_SIZE * state.z, ch = ($("#mapContent").offsetHeight || BASE_SIZE) * state.z;
  state.tx = cw <= vw ? (vw - cw) / 2 : Math.min(0, Math.max(vw - cw, state.tx));
  state.ty = ch <= vh ? (vh - ch) / 2 : Math.min(0, Math.max(vh - ch, state.ty));
}

function applyView() {
  $("#mapContent").style.transform = `translate(${state.tx}px, ${state.ty}px) scale(${state.z})`;
  updateMarkerScale();
}

function fitMap() {
  const vw = view().clientWidth, vh = view().clientHeight;
  const ch = $("#mapContent").offsetHeight || BASE_SIZE;
  state.fitZ = Math.min(vw / BASE_SIZE, vh / ch) * 0.98;
  state.z = state.fitZ;
  state.tx = (vw - BASE_SIZE * state.z) / 2;
  state.ty = (vh - ch * state.z) / 2;
  applyView();
}

function zoomAt(factor, cx, cy) {
  const nz = Math.min(state.fitZ * 10, Math.max(state.fitZ * 0.4, state.z * factor));
  const k = nz / state.z;
  state.tx = cx - (cx - state.tx) * k;
  state.ty = cy - (cy - state.ty) * k;
  state.z = nz;
  clampView(); applyView();
}

(function initGestures() {
  const el = view();
  const pointers = new Map();
  let lastDist = 0;

  el.addEventListener("pointerdown", (e) => {
    el.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    lastDist = 0;
  });
  el.addEventListener("pointermove", (e) => {
    if (!pointers.has(e.pointerId)) return;
    const prev = pointers.get(e.pointerId);
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    const rect = el.getBoundingClientRect();
    if (pointers.size === 1) {
      state.tx += e.clientX - prev.x;
      state.ty += e.clientY - prev.y;
      clampView(); applyView();
    } else if (pointers.size === 2) {
      const [a, b] = [...pointers.values()];
      const dist = Math.hypot(a.x - b.x, a.y - b.y);
      const cx = (a.x + b.x) / 2 - rect.left, cy = (a.y + b.y) / 2 - rect.top;
      if (lastDist) zoomAt(dist / lastDist, cx, cy);
      lastDist = dist;
    }
  });
  const end = (e) => { pointers.delete(e.pointerId); lastDist = 0; };
  el.addEventListener("pointerup", end);
  el.addEventListener("pointercancel", end);

  el.addEventListener("wheel", (e) => {
    e.preventDefault();
    const rect = el.getBoundingClientRect();
    zoomAt(e.deltaY < 0 ? 1.15 : 1 / 1.15, e.clientX - rect.left, e.clientY - rect.top);
  }, { passive: false });

  el.addEventListener("dblclick", (e) => {
    const rect = el.getBoundingClientRect();
    zoomAt(1.6, e.clientX - rect.left, e.clientY - rect.top);
  });
})();

$("#zoomIn").addEventListener("click", () => zoomAt(1.4, view().clientWidth / 2, view().clientHeight / 2));
$("#zoomOut").addEventListener("click", () => zoomAt(1 / 1.4, view().clientWidth / 2, view().clientHeight / 2));
$("#zoomFit").addEventListener("click", fitMap);
window.addEventListener("resize", () => { clampView(); applyView(); });

/* ---------------- 标记弹窗 ---------------- */

let popupMarker = null;

function openPopup(mk) {
  popupMarker = mk;
  const cat = state.atlas.categories.find((c) => c.key === mk.cat);
  const style = CAT_STYLE[mk.cat] || {};
  $("#popupIcon").textContent = style.icon || "•";
  $("#popupName").textContent = (mk.n ? `#${mk.n} ` : "") + mk.name;
  $("#popupCat").textContent = cat ? cat.name : mk.cat;

  const tags = [];
  if (mk.age) tags.push(`<span class="tag">${mk.age}</span>`);
  if (mk.night) tags.push(`<span class="tag">🌙 仅夜晚</span>`);
  (mk.requires || []).forEach((r) => tags.push(`<span class="tag req">需要: ${r}</span>`));
  $("#popupTags").innerHTML = tags.join("");

  const desc = $("#popupDesc");
  desc.textContent = mk.desc || "（暂无详细描述）";
  $("#popupCheckInput").checked = state.collected.has(mk.id);
  $("#popup").hidden = false;
}

$("#popupClose").addEventListener("click", () => { $("#popup").hidden = true; });
$("#popup").addEventListener("click", (e) => { if (e.target.id === "popup") $("#popup").hidden = true; });
$("#popupCheckInput").addEventListener("change", (e) => {
  if (!popupMarker) return;
  e.target.checked ? state.collected.add(popupMarker.id) : state.collected.delete(popupMarker.id);
  store.save();
  renderMarkers(); renderSidebar(); renderStatus();
});

/* ---------------- 关于 ---------------- */

$("#aboutBtn").addEventListener("click", () => { $("#aboutModal").hidden = false; });
$("#aboutClose").addEventListener("click", () => { $("#aboutModal").hidden = true; });
$("#aboutModal").addEventListener("click", (e) => { if (e.target.id === "aboutModal") $("#aboutModal").hidden = true; });

/* ---------------- 状态栏与导航 ---------------- */

function renderStatus() {
  const total = state.atlas.markers.length;
  const got = state.collected.size;
  let txt = `总进度 ${got}/${total}`;
  if (state.placeId !== "world") {
    const pr = placeProgress(state.placeId);
    if (pr) txt = `本区域 ${pr.got}/${pr.total} · ` + txt;
  }
  $("#progressText").textContent = txt;
}

function renderAll(fit = true) {
  const p = currentPlace();
  $("#placeName").textContent = p ? p.name : "海拉鲁全图";
  $("#placeMeta").textContent = p
    ? [p.nameEn, p.region, p.kind === "dungeon" ? "迷宫" : "区域"].filter(Boolean).join(" · ")
    : "点击地图上的标记进入对应区域";
  renderFloorTabs();
  renderCatBar();
  if (fit) renderMap(); else { renderMap(); }
  renderStatus();
}

function selectPlace(id) {
  state.placeId = id;
  if (id !== "world") {
    const p = currentPlace();
    state.mapId = p ? (p.startMap || (p.maps[0] && p.maps[0].id)) : null;
  } else {
    state.mapId = "world";
  }
  renderSidebar();
  renderAll();
}

/* ---------------- 启动 ---------------- */

(async function boot() {
  store.load();
  try {
    await loadAtlas();
  } catch (e) {
    $("#mapLoading").style.display = "none";
    $("#mapError").hidden = false;
    return;
  }
  renderSidebar();
  selectPlace("world");
})();
