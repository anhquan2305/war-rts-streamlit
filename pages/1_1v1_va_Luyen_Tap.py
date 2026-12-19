import json
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="RTS 1v1 Online & Luyện Tập",
    page_icon="⚔️",
    layout="wide",
)

UNIT_CONFIG = [
    {"key": "1", "id": "Tho_Mo", "name": "Thợ Mỏ", "cost": 60, "pop": 1, "cd": 1.2, "hp": 70, "spd": 2.9, "rng": 0, "vision": 165, "dmg": 0, "rate": 99, "r": 11, "color": "#0284C7", "accent": "#FACC15", "canHide": True},
    {"key": "2", "id": "Bo_Binh", "name": "Bộ Binh", "cost": 50, "pop": 1, "cd": 1.0, "hp": 100, "spd": 3.1, "rng": 125, "vision": 175, "dmg": 15, "rate": 0.6, "r": 11, "color": "#2B6CB0", "accent": "#63B3ED", "canHide": True},
    {"key": "3", "id": "UAV", "name": "UAV Trinh Sát", "cost": 70, "pop": 1, "cd": 1.5, "hp": 50, "spd": 5.6, "rng": 0, "vision": 300, "dmg": 0, "rate": 99, "r": 12, "color": "#1A365D", "accent": "#00E5FF", "canHide": False},
    {"key": "4", "id": "RPG", "name": "Chống Tăng", "cost": 80, "pop": 1, "cd": 2.0, "hp": 85, "spd": 2.7, "rng": 165, "vision": 185, "dmg": 25, "rate": 2.4, "r": 11, "color": "#2C5282", "accent": "#4299E1", "canHide": True},
    {"key": "5", "id": "Ban_Tia", "name": "Bắn Tỉa", "cost": 100, "pop": 2, "cd": 2.5, "hp": 60, "spd": 2.8, "rng": 265, "vision": 235, "dmg": 75, "rate": 2.8, "r": 11, "color": "#2B6CB0", "accent": "#90CDF4", "canHide": True},
    {"key": "6", "id": "Phao_Binh", "name": "Pháo Binh", "cost": 150, "pop": 2, "cd": 2.6, "hp": 115, "spd": 2.35, "rng": 295, "vision": 220, "dmg": 40, "rate": 1.45, "r": 14, "color": "#1E40AF", "accent": "#7DD3FC", "canHide": False},
    {"key": "7", "id": "Xe_Tang", "name": "Xe Tăng", "cost": 200, "pop": 4, "cd": 4.0, "hp": 400, "spd": 2.0, "rng": 195, "vision": 190, "dmg": 60, "rate": 2.1, "r": 19, "color": "#1D4ED8", "accent": "#60A5FA", "canHide": False},
    {"key": "8", "id": "MLRS", "name": "Pháo MLRS", "cost": 250, "pop": 5, "cd": 5.0, "hp": 140, "spd": 1.85, "rng": 355, "vision": 170, "dmg": 35, "rate": 4.5, "r": 17, "color": "#1E3A8A", "accent": "#38BDF8", "canHide": False},
]

with st.sidebar:
    st.title("⚔️ 1v1 Online & Luyện Tập")
    mode = st.radio("Chế độ:", ["1v1 Online (WebSocket)", "Luyện tập (Sandbox)"])
    room_code = st.text_input("Mã phòng 1v1", value="PHONG-01")
    side = st.selectbox("Phe của bạn", ["blue", "red"], format_func=lambda s: "🔵 Phe Xanh (Trái)" if s == "blue" else "🔴 Phe Đỏ (Phải)")
    relay_url = st.text_input(
        "URL Relay WebSocket (wss://...)",
        value="ws://localhost:8765",
        help="Dùng wss:// từ Render/Railway/Fly.io để 2 máy khác mạng chơi 1v1 qua GitHub.",
    )
    st.caption("Lưu ý: GitHub/Streamlit chỉ host giao diện; relay WebSocket cần 1 URL wss:// công khai để 2 máy khác mạng kết nối.")

st.markdown(f"### {'🌐 1v1 Online' if mode.startswith('1v1') else '🧪 Chế Độ Luyện Tập'} — Phòng `{room_code}`")

cfg = {
    "mode": "pvp" if mode.startswith("1v1") else "practice",
    "room": room_code.strip() or "PHONG-01",
    "side": side,
    "relayUrl": relay_url.strip(),
    "maxPop": 50,
}

html_code = """<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; }
  body { background: transparent; color: #eef2f6; font-family: system-ui, sans-serif; }
  .wrap { width: 1160px; max-width: 100%; margin: 0 auto; background: #141b24; border: 2px solid #253344; border-radius: 10px; overflow: hidden; position: relative; }
  .hud { display: flex; justify-content: space-between; align-items: center; padding: 8px 12px; background: #0f1620; border-bottom: 1px solid #1e293b; gap: 8px; flex-wrap: wrap; font-size: 13px; font-weight: 700; }
  .status { padding: 3px 9px; border-radius: 6px; background: #1e293b; color: #93c5fd; }
  .tools { display: flex; gap: 6px; padding: 6px 10px; background: #111822; border-top: 1px solid #1e293b; flex-wrap: wrap; }
  button { background: #1b2c44; color: #fff; border: 1px solid #33527a; border-radius: 6px; padding: 6px 10px; cursor: pointer; font-weight: 700; font-size: 12px; }
  button:hover { background: #263f61; }
  canvas { display: block; width: 100%; height: auto; background: #1c2a33; cursor: crosshair; }
  .banner { position: absolute; inset: 44px 0 92px 0; display: none; align-items: center; justify-content: center; background: rgba(7, 11, 17, 0.72); z-index: 5; }
  .banner-box { background: #0f172a; border: 2px solid #38bdf8; border-radius: 12px; padding: 24px 36px; text-align: center; }
  .banner-box h2 { font-size: 28px; margin-bottom: 12px; }
</style>
</head>
<body>
<div class="wrap">
  <div class="hud">
    <div style="display:flex;gap:12px;flex-wrap:wrap;align-items:center;">
      <span class="status" id="netStatus">🔌 Chờ kết nối...</span>
      <span style="color:#FACC15;">💰 <span id="gold">500</span></span>
      <span style="color:#38BDF8;">🏰 Xanh: <span id="hpBlue">2600</span></span>
      <span style="color:#F87171;">🏴 Đỏ: <span id="hpRed">2600</span></span>
    </div>
    <button onclick="resetMatch()">🔄 Ván mới</button>
  </div>
  <canvas id="c" width="1160" height="540"></canvas>
  <div class="banner" id="endBanner">
    <div class="banner-box">
      <h2 id="endTitle">Kết thúc trận</h2>
      <button onclick="resetMatch()">🔄 Chơi lại ván mới</button>
    </div>
  </div>
  <div class="tools" id="spawnBar"></div>
  <div class="tools" id="sandboxBar" style="display:none;">
    <button onclick="toggleFog()">👁️ Bật/Tắt Fog</button>
    <button onclick="addGold(5000)">💰 +5000 Vàng</button>
    <button onclick="healBases()">❤️ Hồi đầy Nhà Chính</button>
    <button onclick="toggleFreeSpawn()">⚡ Free Spawn: <span id="freeLabel">TẮT</span></button>
    <button onclick="spawnDummyWave()">🎯 Đặt bia/quân Đỏ</button>
    <button onclick="clearEnemies()">🧹 Xóa quân địch</button>
  </div>
</div>
<script>
const CFG = __CFG_JSON__;
const UNITS = __UNITS_JSON__;
const canvas = document.getElementById("c");
const ctx = canvas.getContext("2d");

let ws = null;
let fogEnabled = CFG.mode === "pvp";
let freeSpawn = CFG.mode === "practice";
let gold = CFG.mode === "practice" ? 9999 : 400;
let hpBlue = 2600, hpRed = 2600;
let gameOver = false;
let entities = [];
let projectiles = [];
let particles = [];
let drag = null;

// --- Terrain cache (giống phong cách chiến dịch) ---
const terrainCache = document.createElement("canvas");
terrainCache.width = canvas.width;
terrainCache.height = canvas.height;

function buildTerrainCache() {
  const tctx = terrainCache.getContext("2d");
  const grad = tctx.createLinearGradient(0, 0, canvas.width, canvas.height);
  grad.addColorStop(0, "#1c2b26");
  grad.addColorStop(0.5, "#22342d");
  grad.addColorStop(1, "#182529");
  tctx.fillStyle = grad;
  tctx.fillRect(0, 0, canvas.width, canvas.height);

  // Tactical grid
  tctx.strokeStyle = "rgba(148, 163, 184, 0.08)";
  tctx.lineWidth = 1;
  for (let x = 0; x <= canvas.width; x += 40) {
    tctx.beginPath(); tctx.moveTo(x, 0); tctx.lineTo(x, canvas.height); tctx.stroke();
  }
  for (let y = 0; y <= canvas.height; y += 40) {
    tctx.beginPath(); tctx.moveTo(0, y); tctx.lineTo(canvas.width, y); tctx.stroke();
  }

  // Main road + lane curves
  tctx.save();
  tctx.strokeStyle = "rgba(120, 113, 108, 0.35)";
  tctx.lineWidth = 46;
  tctx.lineCap = "round";
  tctx.beginPath();
  tctx.moveTo(95, canvas.height / 2);
  tctx.bezierCurveTo(380, canvas.height / 2 - 70, 780, canvas.height / 2 + 70, canvas.width - 95, canvas.height / 2);
  tctx.stroke();

  tctx.strokeStyle = "rgba(226, 232, 240, 0.14)";
  tctx.setLineDash([12, 14]);
  tctx.lineWidth = 2;
  tctx.stroke();
  tctx.restore();

  // Hiding spots (bụi rậm / vùng ẩn nấp)
  const spots = [
    [350, 140, 44], [580, 405, 48], [810, 150, 42], [580, 130, 34]
  ];
  for (const [sx, sy, sr] of spots) {
    const g = tctx.createRadialGradient(sx, sy, 4, sx, sy, sr);
    g.addColorStop(0, "rgba(34, 197, 94, 0.25)");
    g.addColorStop(1, "rgba(21, 128, 61, 0.0)");
    tctx.fillStyle = g;
    tctx.beginPath(); tctx.arc(sx, sy, sr, 0, Math.PI * 2); tctx.fill();
    tctx.strokeStyle = "rgba(74, 222, 128, 0.35)";
    tctx.setLineDash([4, 4]);
    tctx.beginPath(); tctx.arc(sx, sy, sr * 0.72, 0, Math.PI * 2); tctx.stroke();
    tctx.setLineDash([]);
  }

  // Gold veins
  const mines = [[165, 110], [165, canvas.height - 110], [canvas.width - 165, 110], [canvas.width - 165, canvas.height - 110]];
  for (const [mx, my] of mines) {
    tctx.fillStyle = "rgba(250, 204, 21, 0.16)";
    tctx.beginPath(); tctx.arc(mx, my, 24, 0, Math.PI * 2); tctx.fill();
    tctx.fillStyle = "#FACC15";
    tctx.beginPath(); tctx.arc(mx, my, 7, 0, Math.PI * 2); tctx.fill();
  }
}
buildTerrainCache();

const spawnBar = document.getElementById("spawnBar");
UNITS.forEach(u => {
  const b = document.createElement("button");
  b.textContent = `[${u.key}] ${u.name} ($${u.cost})`;
  b.onclick = () => sendOrSpawnUnit(CFG.side, u.id);
  spawnBar.appendChild(b);
});

const freeLabel = document.getElementById("freeLabel");
if (CFG.mode === "practice") {
  document.getElementById("sandboxBar").style.display = "flex";
  document.getElementById("netStatus").textContent = "🧪 Luyện tập (Offline)";
  freeLabel.textContent = freeSpawn ? "BẬT" : "TẮT";
} else {
  connectRelay();
}

function setStatus(txt) { document.getElementById("netStatus").textContent = txt; }

function connectRelay() {
  if (!CFG.relayUrl) return setStatus("⚠️ Thiếu URL Relay");
  try {
    ws = new WebSocket(CFG.relayUrl);
    ws.onopen = () => {
      setStatus(`🟢 Đã nối phòng ${CFG.room} (${CFG.side.toUpperCase()})`);
      ws.send(JSON.stringify({ type: "join", room: CFG.room, side: CFG.side }));
    };
    ws.onclose = () => setStatus("🔴 Mất kết nối Relay");
    ws.onerror = () => setStatus("⚠️ Lỗi kết nối Relay");
    ws.onmessage = (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.type === "cmd") applyCmd(msg.cmd, true);
      if (msg.type === "peer_joined") setStatus(`🟢 2/2 người sẵn sàng (${CFG.room})`);
    };
  } catch (e) {
    setStatus("⚠️ URL WebSocket không hợp lệ");
  }
}

function sendOrSpawnUnit(side, typeId) {
  if (gameOver) return;
  const cmd = { action: "spawn", side, typeId, nonce: Math.random().toString(36).slice(2, 8) };
  applyCmd(cmd, false);
  if (CFG.mode === "pvp" && ws && ws.readyState === 1) {
    ws.send(JSON.stringify({ type: "cmd", room: CFG.room, cmd }));
  }
}

function applyCmd(cmd, fromRemote) {
  if (cmd.action === "spawn") {
    const def = UNITS.find(u => u.id === cmd.typeId) || UNITS[1];
    if (!fromRemote && !freeSpawn) {
      if (gold < def.cost) return;
      gold -= def.cost;
    }
    const isBlue = cmd.side === "blue";
    entities.push({
      id: cmd.nonce || Math.random().toString(36).slice(2, 8),
      side: cmd.side,
      type: def.id,
      name: def.name,
      x: isBlue ? 135 + Math.random() * 35 : canvas.width - 135 - Math.random() * 35,
      y: canvas.height / 2 + (Math.random() - 0.5) * 140,
      hp: def.hp, maxHp: def.hp,
      spd: def.spd * 0.45,
      rng: def.rng || 110,
      dmg: def.dmg || 8,
      r: def.r,
      color: isBlue ? def.color : "#B91C1C",
      accent: isBlue ? def.accent : "#FCA5A5",
      tx: isBlue ? canvas.width - 110 : 110,
      ty: canvas.height / 2 + (Math.random() - 0.5) * 60,
      sel: false,
      cd: 0
    });
  } else if (cmd.action === "move") {
    entities.filter(e => e.side === cmd.side && cmd.ids.includes(e.id)).forEach(e => {
      e.tx = cmd.x; e.ty = cmd.y;
    });
  } else if (cmd.action === "reset") {
    entities = []; projectiles = []; particles = [];
    hpBlue = 2600; hpRed = 2600;
    gameOver = false;
    document.getElementById("endBanner").style.display = "none";
    gold = CFG.mode === "practice" ? 9999 : 400;
  }
}

function resetMatch() {
  const cmd = { action: "reset" };
  applyCmd(cmd, false);
  if (CFG.mode === "pvp" && ws && ws.readyState === 1) ws.send(JSON.stringify({ type: "cmd", room: CFG.room, cmd }));
}
function toggleFog() { fogEnabled = !fogEnabled; }
function addGold(n) { gold += n; }
function healBases() {
  hpBlue = 2600; hpRed = 2600;
  gameOver = false;
  document.getElementById("endBanner").style.display = "none";
}
function toggleFreeSpawn() {
  freeSpawn = !freeSpawn;
  freeLabel.textContent = freeSpawn ? "BẬT" : "TẮT";
}
function spawnDummyWave() {
  const enemySide = CFG.side === "blue" ? "red" : "blue";
  ["Bo_Binh", "Bo_Binh", "RPG", "Xe_Tang"].forEach(t => applyCmd({ action: "spawn", side: enemySide, typeId: t }, true));
}
function clearEnemies() {
  entities = entities.filter(e => e.side === CFG.side);
}

canvas.addEventListener("contextmenu", e => e.preventDefault());
canvas.addEventListener("mousedown", e => {
  if (gameOver) return;
  const rect = canvas.getBoundingClientRect();
  const x = (e.clientX - rect.left) * (canvas.width / rect.width);
  const y = (e.clientY - rect.top) * (canvas.height / rect.height);
  if (e.button === 2) {
    const sel = entities.filter(en => en.side === CFG.side && en.sel);
    const ids = sel.map(en => en.id);
    const cmd = { action: "move", side: CFG.side, ids, x, y };
    applyCmd(cmd, false);
    if (CFG.mode === "pvp" && ws && ws.readyState === 1) ws.send(JSON.stringify({ type: "cmd", room: CFG.room, cmd }));
    return;
  }
  drag = { x1: x, y1: y, x2: x, y2: y };
});
canvas.addEventListener("mousemove", e => {
  if (!drag) return;
  const rect = canvas.getBoundingClientRect();
  drag.x2 = (e.clientX - rect.left) * (canvas.width / rect.width);
  drag.y2 = (e.clientY - rect.top) * (canvas.height / rect.height);
});
canvas.addEventListener("mouseup", () => {
  if (!drag) return;
  const minX = Math.min(drag.x1, drag.x2), maxX = Math.max(drag.x1, drag.x2);
  const minY = Math.min(drag.y1, drag.y2), maxY = Math.max(drag.y1, drag.y2);
  entities.forEach(en => {
    if (en.side === CFG.side) en.sel = (en.x >= minX - 10 && en.x <= maxX + 10 && en.y >= minY - 10 && en.y <= maxY + 10);
  });
  drag = null;
});

function spawnBurst(x, y, color) {
  for (let i = 0; i < 7; i++) {
    const a = Math.random() * Math.PI * 2;
    const sp = 1 + Math.random() * 2.5;
    particles.push({ x, y, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, life: 0.35, color });
  }
}

function finishMatch(winnerSide) {
  if (gameOver) return;
  gameOver = true;
  const banner = document.getElementById("endBanner");
  const title = document.getElementById("endTitle");
  if (CFG.mode === "practice") {
    title.textContent = winnerSide === "blue" ? "🏆 Phe Xanh phá hủy Nhà Chính Đỏ!" : "💥 Nhà Chính Xanh bị phá hủy!";
  } else {
    title.textContent = winnerSide === CFG.side ? "🏆 CHIẾN THẮNG!" : "💀 THẤT BẠI!";
  }
  banner.style.display = "flex";
}

function update(dt) {
  if (!gameOver) {
    if (CFG.mode === "pvp") gold += dt * 14;
    for (const e of entities) {
      if (e.cd > 0) e.cd -= dt;
      const enemies = entities.filter(o => o.side !== e.side);
      let target = null, best = Infinity;
      for (const o of enemies) {
        const d = Math.hypot(o.x - e.x, o.y - e.y);
        if (d < best) { best = d; target = o; }
      }
      const baseX = e.side === "blue" ? canvas.width - 70 : 70;
      const baseY = canvas.height / 2;
      const dBase = Math.hypot(baseX - e.x, baseY - e.y);

      if (target && best <= e.rng && e.dmg > 0) {
        if (e.cd <= 0) {
          e.cd = 0.85;
          projectiles.push({ x: e.x, y: e.y, tx: target.x, ty: target.y, side: e.side, dmg: e.dmg, targetId: target.id, t: 0, color: e.accent });
        }
      } else if (dBase <= e.rng && e.dmg > 0) {
        if (e.cd <= 0) {
          e.cd = 0.95;
          projectiles.push({ x: e.x, y: e.y, tx: baseX, ty: baseY, side: e.side, dmg: e.dmg, targetBase: true, t: 0, color: e.accent });
        }
      } else {
        const gx = target ? target.x : e.tx;
        const gy = target ? target.y : e.ty;
        const ang = Math.atan2(gy - e.y, gx - e.x);
        e.x += Math.cos(ang) * e.spd;
        e.y += Math.sin(ang) * e.spd;
      }
    }
  }

  for (const p of projectiles) {
    p.t += dt * 5.5;
    p.x += (p.tx - p.x) * Math.min(1, dt * 12);
    p.y += (p.ty - p.y) * Math.min(1, dt * 12);
    if (p.t >= 1) {
      spawnBurst(p.tx, p.ty, p.color);
      if (p.targetBase) {
        if (p.side === "blue") hpRed = Math.max(0, hpRed - p.dmg);
        else hpBlue = Math.max(0, hpBlue - p.dmg);
      } else {
        const tgt = entities.find(o => o.id === p.targetId);
        if (tgt) tgt.hp -= p.dmg;
      }
    }
  }
  projectiles = projectiles.filter(p => p.t < 1);
  entities = entities.filter(e => e.hp > 0);
  particles.forEach(pt => { pt.x += pt.vx; pt.y += pt.vy; pt.life -= dt; });
  particles = particles.filter(pt => pt.life > 0);

  if (!gameOver && (hpRed <= 0 || hpBlue <= 0)) {
    finishMatch(hpRed <= 0 ? "blue" : "red");
  }

  document.getElementById("gold").textContent = Math.floor(gold);
  document.getElementById("hpBlue").textContent = Math.ceil(hpBlue);
  document.getElementById("hpRed").textContent = Math.ceil(hpRed);
}

function drawBase(x, y, side, hp) {
  const isBlue = side === "blue";
  ctx.fillStyle = isBlue ? "#1d4ed8" : "#b91c1c";
  ctx.strokeStyle = isBlue ? "#93c5fd" : "#fca5a5";
  ctx.lineWidth = 2.5;
  ctx.fillRect(x - 28, y - 34, 56, 68);
  ctx.strokeRect(x - 28, y - 34, 56, 68);

  const pct = Math.max(0, hp / 2600);
  ctx.fillStyle = "#0f172a";
  ctx.fillRect(x - 32, y - 48, 64, 8);
  ctx.fillStyle = isBlue ? "#38bdf8" : "#f87171";
  ctx.fillRect(x - 32, y - 48, 64 * pct, 8);
}

function draw() {
  ctx.drawImage(terrainCache, 0, 0);

  drawBase(70, canvas.height / 2, "blue", hpBlue);
  drawBase(canvas.width - 70, canvas.height / 2, "red", hpRed);

  for (const e of entities) {
    if (e.sel) {
      ctx.strokeStyle = "#fde047";
      ctx.lineWidth = 2.5;
      ctx.beginPath(); ctx.arc(e.x, e.y, e.r + 5, 0, Math.PI * 2); ctx.stroke();
    }
    ctx.beginPath();
    ctx.arc(e.x, e.y, e.r, 0, Math.PI * 2);
    ctx.fillStyle = e.color;
    ctx.fill();
    ctx.lineWidth = 2;
    ctx.strokeStyle = e.accent;
    ctx.stroke();

    // HP bar
    const hpPct = Math.max(0, e.hp / e.maxHp);
    ctx.fillStyle = "rgba(15, 23, 42, 0.85)";
    ctx.fillRect(e.x - 14, e.y - e.r - 10, 28, 4);
    ctx.fillStyle = e.side === "blue" ? "#38bdf8" : "#f87171";
    ctx.fillRect(e.x - 14, e.y - e.r - 10, 28 * hpPct, 4);
  }

  for (const p of projectiles) {
    ctx.strokeStyle = p.color;
    ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(p.tx, p.ty); ctx.stroke();
  }

  for (const pt of particles) {
    ctx.globalAlpha = Math.max(0, pt.life / 0.35);
    ctx.fillStyle = pt.color;
    ctx.beginPath(); ctx.arc(pt.x, pt.y, 3, 0, Math.PI * 2); ctx.fill();
    ctx.globalAlpha = 1;
  }

  if (fogEnabled && CFG.mode === "pvp") {
    ctx.save();
    ctx.fillStyle = "rgba(8, 12, 18, 0.45)";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.globalCompositeOperation = "destination-out";
    ctx.fillStyle = "#000";
    const rev = (x, y, r) => { ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill(); };
    const ownBaseX = CFG.side === "blue" ? 70 : canvas.width - 70;
    rev(ownBaseX, canvas.height / 2, 260);
    entities.filter(e => e.side === CFG.side).forEach(e => rev(e.x, e.y, 190));
    ctx.restore();
  }

  if (drag) {
    ctx.strokeStyle = "#38bdf8";
    ctx.strokeRect(Math.min(drag.x1, drag.x2), Math.min(drag.y1, drag.y2), Math.abs(drag.x2 - drag.x1), Math.abs(drag.y2 - drag.y1));
  }
}

let last = performance.now();
function loop(now) {
  const dt = Math.min(0.05, (now - last) / 1000);
  last = now;
  update(dt);
  draw();
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
</script>
</body>
</html>
"""

safe_cfg = json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/")
safe_units = json.dumps(UNIT_CONFIG, ensure_ascii=False).replace("</", "<\\/")
html_out = (
    html_code
    .replace("__CFG_JSON__", safe_cfg)
    .replace("__UNITS_JSON__", safe_units)
)
components.html(html_out, height=740, scrolling=False)

