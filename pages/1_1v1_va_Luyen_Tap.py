import json
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="RTS 1v1 Online & Luyện Tập",
    page_icon="⚔️",
    layout="wide",
)

UNIT_CONFIG = [
    {"key": "1", "id": "Tho_Mo", "name": "Thợ Mỏ", "cost": 60, "pop": 1, "cd": 1.2, "hp": 70, "spd": 2.9, "rng": 0, "vision": 165, "dmg": 0, "rate": 99, "r": 11, "color": "#0284C7", "accent": "#FACC15", "canHide": True, "tag": "⛏️"},
    {"key": "2", "id": "Bo_Binh", "name": "Bộ Binh", "cost": 50, "pop": 1, "cd": 1.0, "hp": 100, "spd": 3.1, "rng": 125, "vision": 175, "dmg": 15, "rate": 0.6, "r": 11, "color": "#2563EB", "accent": "#93C5FD", "canHide": True, "tag": "🪖"},
    {"key": "3", "id": "UAV", "name": "UAV Trinh Sát", "cost": 70, "pop": 1, "cd": 1.5, "hp": 50, "spd": 5.6, "rng": 0, "vision": 300, "dmg": 0, "rate": 99, "r": 12, "color": "#0F172A", "accent": "#22D3EE", "canHide": False, "tag": "🛸"},
    {"key": "4", "id": "RPG", "name": "Chống Tăng", "cost": 80, "pop": 1, "cd": 2.0, "hp": 85, "spd": 2.7, "rng": 165, "vision": 185, "dmg": 25, "rate": 2.4, "r": 11, "color": "#1D4ED8", "accent": "#F59E0B", "canHide": True, "tag": "🚀"},
    {"key": "5", "id": "Ban_Tia", "name": "Bắn Tỉa", "cost": 100, "pop": 2, "cd": 2.5, "hp": 60, "spd": 2.8, "rng": 265, "vision": 235, "dmg": 75, "rate": 2.8, "r": 11, "color": "#1E40AF", "accent": "#E2E8F0", "canHide": True, "tag": "🎯"},
    {"key": "6", "id": "Phao_Binh", "name": "Pháo Binh", "cost": 150, "pop": 2, "cd": 2.6, "hp": 115, "spd": 2.35, "rng": 295, "vision": 220, "dmg": 40, "rate": 1.45, "r": 14, "color": "#1E3A8A", "accent": "#FDBA74", "canHide": False, "tag": "💣"},
    {"key": "7", "id": "Xe_Tang", "name": "Xe Tăng", "cost": 200, "pop": 4, "cd": 4.0, "hp": 400, "spd": 2.0, "rng": 195, "vision": 190, "dmg": 60, "rate": 2.1, "r": 19, "color": "#1D4ED8", "accent": "#60A5FA", "canHide": False, "tag": "🛡️"},
    {"key": "8", "id": "MLRS", "name": "Pháo MLRS", "cost": 250, "pop": 5, "cd": 5.0, "hp": 140, "spd": 1.85, "rng": 355, "vision": 170, "dmg": 35, "rate": 4.5, "r": 17, "color": "#172554", "accent": "#38BDF8", "canHide": False, "tag": "🔥"},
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
    st.caption("Chuột trái: kéo chọn quân | Chuột phải: điều quân | Phím 1-8: gọi nhanh | H: giữ vị trí/đánh | S: dừng.")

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
  body { background: transparent; color: #eef2f6; font-family: system-ui, -apple-system, sans-serif; }
  .wrap { width: 1160px; max-width: 100%; margin: 0 auto; background: #0f1722; border: 2px solid #26364a; border-radius: 12px; overflow: hidden; position: relative; box-shadow: 0 14px 36px rgba(0,0,0,0.45); }
  .hud { display: flex; justify-content: space-between; align-items: center; padding: 8px 12px; background: linear-gradient(90deg, #0b121c, #132030); border-bottom: 1px solid #233347; gap: 8px; flex-wrap: wrap; font-size: 13px; font-weight: 700; }
  .status { padding: 3px 10px; border-radius: 999px; background: #18283b; border: 1px solid #2c4766; color: #93c5fd; }
  .pill { padding: 3px 9px; border-radius: 6px; background: rgba(15,23,42,0.75); border: 1px solid rgba(148,163,184,0.2); }
  .tools { display: flex; gap: 6px; padding: 7px 10px; background: #0c131d; border-top: 1px solid #1e2d40; flex-wrap: wrap; align-items: center; }
  button { background: linear-gradient(180deg, #1e334d, #162538); color: #f1f5f9; border: 1px solid #385982; border-radius: 7px; padding: 6px 10px; cursor: pointer; font-weight: 700; font-size: 12px; transition: transform 0.08s ease, background 0.15s ease; }
  button:hover { background: linear-gradient(180deg, #2a486d, #1d324c); }
  button:active { transform: translateY(1px); }
  button.active { border-color: #facc15; box-shadow: 0 0 0 1px rgba(250,204,21,0.35); color: #fef08a; }
  canvas { display: block; width: 100%; height: auto; background: #162229; cursor: crosshair; }
  .banner { position: absolute; inset: 45px 0 96px 0; display: none; align-items: center; justify-content: center; background: rgba(6, 10, 16, 0.76); backdrop-filter: blur(3px); z-index: 5; }
  .banner-box { background: #0d1624; border: 2px solid #38bdf8; border-radius: 14px; padding: 26px 40px; text-align: center; box-shadow: 0 20px 50px rgba(0,0,0,0.6); }
  .banner-box h2 { font-size: 28px; margin-bottom: 14px; }
  .hint { margin-left: auto; font-size: 11px; color: #94a3b8; font-weight: 600; }
</style>
</head>
<body>
<div class="wrap">
  <div class="hud">
    <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center;">
      <span class="status" id="netStatus">🔌 Chờ kết nối...</span>
      <span class="pill" style="color:#FACC15;">💰 <span id="gold">500</span></span>
      <span class="pill" style="color:#60A5FA;">👥 Pop: <span id="pop">0</span>/50</span>
      <span class="pill" style="color:#38BDF8;">🏰 Xanh: <span id="hpBlue">2600</span></span>
      <span class="pill" style="color:#F87171;">🏴 Đỏ: <span id="hpRed">2600</span></span>
    </div>
    <div style="display:flex;gap:6px;align-items:center;">
      <button id="btnHold" onclick="orderHold()">🛡️ Giữ vị trí (H)</button>
      <button onclick="orderStop()">⏹️ Dừng (S)</button>
      <button onclick="resetMatch()">🔄 Ván mới</button>
    </div>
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
    <button id="btnFog" onclick="toggleFog()">👁️ Fog: TẮT</button>
    <button onclick="addGold(5000)">💰 +5000 Vàng</button>
    <button onclick="healBases()">❤️ Hồi đầy Nhà Chính</button>
    <button id="btnFree" onclick="toggleFreeSpawn()">⚡ Free Spawn: BẬT</button>
    <button onclick="spawnDummyWave()">🎯 Đặt bia/quân Đỏ</button>
    <button onclick="clearEnemies()">🧹 Xóa quân địch</button>
    <span class="hint">Chuột trái: kéo chọn • Chuột phải: di chuyển/tấn công • 1-8: gọi quân</span>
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
let turrets = [];
let projectiles = [];
let particles = [];
let floatingTexts = [];
let moveMarkers = [];
let drag = null;
let mousePos = { x: -999, y: -999 };
let simTime = 0;

// --- Terrain cache (giàu chiều sâu hơn, có viền, bóng, tháp pháo, rừng & đường) ---
const terrainCache = document.createElement("canvas");
terrainCache.width = canvas.width;
terrainCache.height = canvas.height;

const MINES = [
  { x: 175, y: 108, gold: 2500 },
  { x: 175, y: canvas.height - 108, gold: 2500 },
  { x: canvas.width - 175, y: 108, gold: 2500 },
  { x: canvas.width - 175, y: canvas.height - 108, gold: 2500 },
];

const HIDING_SPOTS = [
  { x: 350, y: 145, r: 46 },
  { x: 580, y: 405, r: 50 },
  { x: 810, y: 150, r: 44 },
  { x: 580, y: 125, r: 36 },
];

function buildTerrainCache() {
  const tctx = terrainCache.getContext("2d");
  const grad = tctx.createRadialGradient(canvas.width * 0.5, canvas.height * 0.5, 90, canvas.width * 0.5, canvas.height * 0.5, 720);
  grad.addColorStop(0, "#293d33");
  grad.addColorStop(0.6, "#1e2e28");
  grad.addColorStop(1, "#121c1d");
  tctx.fillStyle = grad;
  tctx.fillRect(0, 0, canvas.width, canvas.height);

  // Subtle organic patches
  for (let i = 0; i < 65; i++) {
    const px = ((i * 197) % (canvas.width - 60)) + 30;
    const py = ((i * 131) % (canvas.height - 60)) + 30;
    const pr = 16 + (i % 4) * 9;
    tctx.fillStyle = i % 2 === 0 ? "rgba(74, 222, 128, 0.035)" : "rgba(15, 23, 42, 0.14)";
    tctx.beginPath(); tctx.arc(px, py, pr, 0, Math.PI * 2); tctx.fill();
  }

  // Tactical grid
  tctx.strokeStyle = "rgba(148, 163, 184, 0.07)";
  tctx.lineWidth = 1;
  for (let x = 0; x <= canvas.width; x += 40) {
    tctx.beginPath(); tctx.moveTo(x, 0); tctx.lineTo(x, canvas.height); tctx.stroke();
  }
  for (let y = 0; y <= canvas.height; y += 40) {
    tctx.beginPath(); tctx.moveTo(0, y); tctx.lineTo(canvas.width, y); tctx.stroke();
  }

  // Center tactical line
  tctx.save();
  tctx.strokeStyle = "rgba(226, 232, 240, 0.12)";
  tctx.setLineDash([6, 8]);
  tctx.beginPath(); tctx.moveTo(canvas.width / 2, 16); tctx.lineTo(canvas.width / 2, canvas.height - 16); tctx.stroke();
  tctx.restore();

  // Road with border & center dashed line
  tctx.save();
  tctx.lineCap = "round";
  tctx.beginPath();
  tctx.moveTo(95, canvas.height / 2);
  tctx.bezierCurveTo(380, canvas.height / 2 - 72, 780, canvas.height / 2 + 72, canvas.width - 95, canvas.height / 2);
  tctx.strokeStyle = "rgba(15, 23, 42, 0.55)";
  tctx.lineWidth = 56;
  tctx.stroke();

  tctx.strokeStyle = "#4b5563";
  tctx.lineWidth = 46;
  tctx.stroke();

  tctx.strokeStyle = "rgba(250, 204, 21, 0.22)";
  tctx.setLineDash([14, 14]);
  tctx.lineWidth = 2;
  tctx.stroke();
  tctx.restore();

  // Hiding spots
  for (const s of HIDING_SPOTS) {
    const g = tctx.createRadialGradient(s.x, s.y, 4, s.x, s.y, s.r);
    g.addColorStop(0, "rgba(34, 197, 94, 0.30)");
    g.addColorStop(1, "rgba(21, 128, 61, 0)");
    tctx.fillStyle = g;
    tctx.beginPath(); tctx.arc(s.x, s.y, s.r, 0, Math.PI * 2); tctx.fill();
    tctx.strokeStyle = "rgba(134, 239, 172, 0.45)";
    tctx.setLineDash([4, 4]);
    tctx.beginPath(); tctx.arc(s.x, s.y, s.r * 0.78, 0, Math.PI * 2); tctx.stroke();
    tctx.setLineDash([]);
  }

  // Gold veins
  for (const m of MINES) {
    const g = tctx.createRadialGradient(m.x, m.y, 3, m.x, m.y, 30);
    g.addColorStop(0, "rgba(250, 204, 21, 0.35)");
    g.addColorStop(1, "rgba(250, 204, 21, 0)");
    tctx.fillStyle = g;
    tctx.beginPath(); tctx.arc(m.x, m.y, 30, 0, Math.PI * 2); tctx.fill();
    tctx.fillStyle = "#EAB308";
    tctx.strokeStyle = "#FEF08A";
    tctx.lineWidth = 1.5;
    tctx.beginPath(); tctx.arc(m.x, m.y, 10, 0, Math.PI * 2); tctx.fill(); tctx.stroke();
  }

  // Border frame
  tctx.strokeStyle = "rgba(148, 163, 184, 0.22)";
  tctx.lineWidth = 3;
  tctx.strokeRect(2, 2, canvas.width - 4, canvas.height - 4);
}
buildTerrainCache();

function initTurrets() {
  turrets = [
    { id: "t_b1", side: "blue", x: 255, y: canvas.height / 2 - 78, hp: 650, maxHp: 650, rng: 195, dmg: 22, cd: 0 },
    { id: "t_b2", side: "blue", x: 255, y: canvas.height / 2 + 78, hp: 650, maxHp: 650, rng: 195, dmg: 22, cd: 0 },
    { id: "t_r1", side: "red",  x: canvas.width - 255, y: canvas.height / 2 - 78, hp: 650, maxHp: 650, rng: 195, dmg: 22, cd: 0 },
    { id: "t_r2", side: "red",  x: canvas.width - 255, y: canvas.height / 2 + 78, hp: 650, maxHp: 650, rng: 195, dmg: 22, cd: 0 },
  ];
}
initTurrets();

const spawnBar = document.getElementById("spawnBar");
UNITS.forEach(u => {
  const b = document.createElement("button");
  b.textContent = `${u.tag} [${u.key}] ${u.name} ($${u.cost})`;
  b.title = `HP ${u.hp} | DMG ${u.dmg} | Tầm ${u.rng} | Pop ${u.pop}`;
  b.onclick = () => sendOrSpawnUnit(CFG.side, u.id);
  spawnBar.appendChild(b);
});

const btnFog = document.getElementById("btnFog");
const btnFree = document.getElementById("btnFree");
function syncSandboxButtons() {
  if (!btnFog || !btnFree) return;
  btnFog.textContent = `👁️ Fog: ${fogEnabled ? "BẬT" : "TẮT"}`;
  btnFog.classList.toggle("active", fogEnabled);
  btnFree.textContent = `⚡ Free Spawn: ${freeSpawn ? "BẬT" : "TẮT"}`;
  btnFree.classList.toggle("active", freeSpawn);
}

if (CFG.mode === "practice") {
  document.getElementById("sandboxBar").style.display = "flex";
  document.getElementById("netStatus").textContent = "🧪 Luyện tập (Offline)";
  syncSandboxButtons();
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

function currentPop(side) {
  return entities.filter(e => e.side === side).reduce((acc, e) => acc + (e.pop || 1), 0);
}

function addFloatText(x, y, text, color) {
  floatingTexts.push({ x, y, text, color, life: 0.9 });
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
    if (currentPop(cmd.side) + (def.pop || 1) > CFG.maxPop) {
      if (!fromRemote) addFloatText(canvas.width / 2, 60, "Đầy dân số (50/50)", "#F87171");
      return;
    }
    if (!fromRemote && !freeSpawn) {
      if (gold < def.cost) {
        addFloatText(canvas.width / 2, 60, "Không đủ vàng", "#FACC15");
        return;
      }
      gold -= def.cost;
    }
    const isBlue = cmd.side === "blue";
    const sx = isBlue ? 132 + Math.random() * 34 : canvas.width - 132 - Math.random() * 34;
    const sy = canvas.height / 2 + (Math.random() - 0.5) * 140;
    entities.push({
      id: cmd.nonce || Math.random().toString(36).slice(2, 8),
      side: cmd.side,
      type: def.id,
      name: def.name,
      tag: def.tag || "•",
      pop: def.pop || 1,
      canHide: !!def.canHide,
      x: sx, y: sy,
      angle: isBlue ? 0 : Math.PI,
      hp: def.hp, maxHp: def.hp,
      spd: def.spd * 0.48,
      rng: def.rng || 110,
      vision: def.vision || 180,
      dmg: def.dmg || 8,
      r: def.r,
      color: isBlue ? def.color : "#B91C1C",
      accent: isBlue ? def.accent : "#FCA5A5",
      tx: isBlue ? canvas.width - 130 : 130,
      ty: canvas.height / 2 + (Math.random() - 0.5) * 60,
      hold: false,
      sel: false,
      cd: 0,
      mineCd: 0
    });
    addFloatText(sx, sy - 18, `+${def.name}`, isBlue ? "#38BDF8" : "#F87171");
  } else if (cmd.action === "move") {
    const targets = entities.filter(e => e.side === cmd.side && cmd.ids.includes(e.id));
    if (targets.length) {
      moveMarkers.push({ x: cmd.x, y: cmd.y, life: 0.55, color: cmd.side === "blue" ? "#38BDF8" : "#F87171" });
      const cols = Math.max(1, Math.ceil(Math.sqrt(targets.length)));
      targets.forEach((e, idx) => {
        const row = Math.floor(idx / cols);
        const col = idx % cols;
        e.tx = Math.max(30, Math.min(canvas.width - 30, cmd.x + (col - (cols - 1) / 2) * 26));
        e.ty = Math.max(30, Math.min(canvas.height - 30, cmd.y + (row - (cols - 1) / 2) * 26));
        e.hold = false;
      });
    }
  } else if (cmd.action === "hold") {
    entities.filter(e => e.side === cmd.side && cmd.ids.includes(e.id)).forEach(e => {
      e.hold = true; e.tx = e.x; e.ty = e.y;
    });
  } else if (cmd.action === "stop") {
    entities.filter(e => e.side === cmd.side && cmd.ids.includes(e.id)).forEach(e => {
      e.hold = false; e.tx = e.x; e.ty = e.y;
    });
  } else if (cmd.action === "reset") {
    entities = []; projectiles = []; particles = []; floatingTexts = []; moveMarkers = [];
    initTurrets();
    hpBlue = 2600; hpRed = 2600;
    gameOver = false;
    document.getElementById("endBanner").style.display = "none";
    gold = CFG.mode === "practice" ? 9999 : 400;
  }
}

function selectedIds() {
  return entities.filter(en => en.side === CFG.side && en.sel).map(en => en.id);
}
function orderHold() {
  const ids = selectedIds();
  if (!ids.length) return;
  const cmd = { action: "hold", side: CFG.side, ids };
  applyCmd(cmd, false);
  if (CFG.mode === "pvp" && ws && ws.readyState === 1) ws.send(JSON.stringify({ type: "cmd", room: CFG.room, cmd }));
}
function orderStop() {
  const ids = selectedIds();
  if (!ids.length) return;
  const cmd = { action: "stop", side: CFG.side, ids };
  applyCmd(cmd, false);
  if (CFG.mode === "pvp" && ws && ws.readyState === 1) ws.send(JSON.stringify({ type: "cmd", room: CFG.room, cmd }));
}
function resetMatch() {
  const cmd = { action: "reset" };
  applyCmd(cmd, false);
  if (CFG.mode === "pvp" && ws && ws.readyState === 1) ws.send(JSON.stringify({ type: "cmd", room: CFG.room, cmd }));
}
function toggleFog() { fogEnabled = !fogEnabled; syncSandboxButtons(); }
function addGold(n) { gold += n; addFloatText(canvas.width / 2, 70, `+${n} Vàng`, "#FACC15"); }
function healBases() {
  hpBlue = 2600; hpRed = 2600;
  initTurrets();
  gameOver = false;
  document.getElementById("endBanner").style.display = "none";
  addFloatText(canvas.width / 2, 70, "❤️ Hồi đầy Nhà & Trụ", "#4ADE80");
}
function toggleFreeSpawn() { freeSpawn = !freeSpawn; syncSandboxButtons(); }
function spawnDummyWave() {
  const enemySide = CFG.side === "blue" ? "red" : "blue";
  ["Bo_Binh", "Bo_Binh", "RPG", "Xe_Tang"].forEach(t => applyCmd({ action: "spawn", side: enemySide, typeId: t }, true));
}
function clearEnemies() { entities = entities.filter(e => e.side === CFG.side); }

window.addEventListener("keydown", e => {
  if (e.key >= "1" && e.key <= "8") {
    const u = UNITS[Number(e.key) - 1];
    if (u) sendOrSpawnUnit(CFG.side, u.id);
  } else if (e.key.toLowerCase() === "h") {
    orderHold();
  } else if (e.key.toLowerCase() === "s") {
    orderStop();
  }
});

canvas.addEventListener("contextmenu", e => e.preventDefault());
canvas.addEventListener("mousedown", e => {
  if (gameOver) return;
  const rect = canvas.getBoundingClientRect();
  const x = (e.clientX - rect.left) * (canvas.width / rect.width);
  const y = (e.clientY - rect.top) * (canvas.height / rect.height);
  if (e.button === 2) {
    const ids = selectedIds();
    if (!ids.length) return;
    const cmd = { action: "move", side: CFG.side, ids, x, y };
    applyCmd(cmd, false);
    if (CFG.mode === "pvp" && ws && ws.readyState === 1) ws.send(JSON.stringify({ type: "cmd", room: CFG.room, cmd }));
    return;
  }
  drag = { x1: x, y1: y, x2: x, y2: y };
});
canvas.addEventListener("mousemove", e => {
  const rect = canvas.getBoundingClientRect();
  mousePos.x = (e.clientX - rect.left) * (canvas.width / rect.width);
  mousePos.y = (e.clientY - rect.top) * (canvas.height / rect.height);
  if (!drag) return;
  drag.x2 = mousePos.x;
  drag.y2 = mousePos.y;
});
canvas.addEventListener("mouseup", () => {
  if (!drag) return;
  const minX = Math.min(drag.x1, drag.x2), maxX = Math.max(drag.x1, drag.x2);
  const minY = Math.min(drag.y1, drag.y2), maxY = Math.max(drag.y1, drag.y2);
  const isClick = Math.hypot(drag.x2 - drag.x1, drag.y2 - drag.y1) < 8;
  entities.forEach(en => {
    if (en.side !== CFG.side) return;
    if (isClick) {
      en.sel = Math.hypot(en.x - drag.x1, en.y - drag.y1) <= en.r + 12;
    } else {
      en.sel = (en.x >= minX - 10 && en.x <= maxX + 10 && en.y >= minY - 10 && en.y <= maxY + 10);
    }
  });
  drag = null;
});

function spawnBurst(x, y, color, count = 8) {
  for (let i = 0; i < count; i++) {
    const a = Math.random() * Math.PI * 2;
    const sp = 1.2 + Math.random() * 2.8;
    particles.push({ x, y, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, life: 0.38, color });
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
  simTime += dt;
  if (!gameOver) {
    if (CFG.mode === "pvp") gold += dt * 14;

    // Miner income near gold mines
    for (const e of entities) {
      if (e.type === "Tho_Mo" && e.side === CFG.side) {
        for (const m of MINES) {
          if (Math.hypot(e.x - m.x, e.y - m.y) < 42) {
            e.mineCd -= dt;
            if (e.mineCd <= 0) {
              e.mineCd = 2.4;
              gold += 25;
              addFloatText(e.x, e.y - 16, "+25", "#FACC15");
            }
          }
        }
      }
    }

    // Turrets attack
    for (const t of turrets) {
      if (t.hp <= 0) continue;
      if (t.cd > 0) t.cd -= dt;
      const enemy = entities.find(o => o.side !== t.side && Math.hypot(o.x - t.x, o.y - t.y) <= t.rng);
      if (enemy && t.cd <= 0) {
        t.cd = 1.1;
        projectiles.push({ x: t.x, y: t.y, tx: enemy.x, ty: enemy.y, side: t.side, dmg: t.dmg, targetId: enemy.id, t: 0, color: t.side === "blue" ? "#38BDF8" : "#FB7185" });
      }
    }

    // Units update
    for (const e of entities) {
      if (e.cd > 0) e.cd -= dt;
      const enemies = entities.filter(o => o.side !== e.side);
      let target = null, best = Infinity;
      for (const o of enemies) {
        const d = Math.hypot(o.x - e.x, o.y - e.y);
        if (d < best) { best = d; target = o; }
      }
      const enemyTurret = turrets.find(t => t.hp > 0 && t.side !== e.side && Math.hypot(t.x - e.x, t.y - e.y) <= e.rng);
      const baseX = e.side === "blue" ? canvas.width - 70 : 70;
      const baseY = canvas.height / 2;
      const dBase = Math.hypot(baseX - e.x, baseY - e.y);

      if (target && best <= e.rng && e.dmg > 0) {
        e.angle = Math.atan2(target.y - e.y, target.x - e.x);
        if (e.cd <= 0) {
          e.cd = 0.85;
          projectiles.push({ x: e.x, y: e.y, tx: target.x, ty: target.y, side: e.side, dmg: e.dmg, targetId: target.id, t: 0, color: e.accent });
        }
      } else if (enemyTurret && e.dmg > 0) {
        e.angle = Math.atan2(enemyTurret.y - e.y, enemyTurret.x - e.x);
        if (e.cd <= 0) {
          e.cd = 0.9;
          projectiles.push({ x: e.x, y: e.y, tx: enemyTurret.x, ty: enemyTurret.y, side: e.side, dmg: e.dmg, targetTurretId: enemyTurret.id, t: 0, color: e.accent });
        }
      } else if (dBase <= e.rng && e.dmg > 0) {
        e.angle = Math.atan2(baseY - e.y, baseX - e.x);
        if (e.cd <= 0) {
          e.cd = 0.95;
          projectiles.push({ x: e.x, y: e.y, tx: baseX, ty: baseY, side: e.side, dmg: e.dmg, targetBase: true, t: 0, color: e.accent });
        }
      } else if (!e.hold) {
        const gx = target && best < 260 ? target.x : e.tx;
        const gy = target && best < 260 ? target.y : e.ty;
        const dist = Math.hypot(gx - e.x, gy - e.y);
        if (dist > 6) {
          e.angle = Math.atan2(gy - e.y, gx - e.x);
          e.x += Math.cos(e.angle) * e.spd;
          e.y += Math.sin(e.angle) * e.spd;
        }
      }
    }
  }

  for (const p of projectiles) {
    p.t += dt * 5.2;
    p.x += (p.tx - p.x) * Math.min(1, dt * 12);
    p.y += (p.ty - p.y) * Math.min(1, dt * 12);
    if (p.t >= 1) {
      spawnBurst(p.tx, p.ty, p.color, 6);
      if (p.targetBase) {
        if (p.side === "blue") hpRed = Math.max(0, hpRed - p.dmg);
        else hpBlue = Math.max(0, hpBlue - p.dmg);
      } else if (p.targetTurretId) {
        const tr = turrets.find(t => t.id === p.targetTurretId);
        if (tr) tr.hp = Math.max(0, tr.hp - p.dmg);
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
  floatingTexts.forEach(ft => { ft.y -= dt * 26; ft.life -= dt; });
  floatingTexts = floatingTexts.filter(ft => ft.life > 0);
  moveMarkers.forEach(mm => { mm.life -= dt; });
  moveMarkers = moveMarkers.filter(mm => mm.life > 0);

  if (!gameOver && (hpRed <= 0 || hpBlue <= 0)) {
    finishMatch(hpRed <= 0 ? "blue" : "red");
  }

  document.getElementById("gold").textContent = Math.floor(gold);
  document.getElementById("pop").textContent = currentPop(CFG.side);
  document.getElementById("hpBlue").textContent = Math.ceil(hpBlue);
  document.getElementById("hpRed").textContent = Math.ceil(hpRed);
}

function drawBase(x, y, side, hp) {
  const isBlue = side === "blue";
  ctx.save();
  ctx.fillStyle = "rgba(0,0,0,0.35)";
  ctx.fillRect(x - 31, y - 33, 68, 74);

  ctx.fillStyle = isBlue ? "#1d4ed8" : "#b91c1c";
  ctx.strokeStyle = isBlue ? "#93c5fd" : "#fca5a5";
  ctx.lineWidth = 2.5;
  ctx.beginPath();
  ctx.roundRect(x - 30, y - 36, 60, 72, 8);
  ctx.fill(); ctx.stroke();

  ctx.fillStyle = isBlue ? "#38bdf8" : "#f87171";
  ctx.font = "bold 11px system-ui";
  ctx.textAlign = "center";
  ctx.fillText(isBlue ? "HQ XANH" : "HQ ĐỎ", x, y + 4);

  const pct = Math.max(0, hp / 2600);
  ctx.fillStyle = "#0b1220";
  ctx.fillRect(x - 34, y - 52, 68, 9);
  ctx.fillStyle = isBlue ? "#38bdf8" : "#f87171";
  ctx.fillRect(x - 34, y - 52, 68 * pct, 9);
  ctx.restore();
}

function draw() {
  ctx.drawImage(terrainCache, 0, 0);

  // Move markers
  for (const mm of moveMarkers) {
    const r = (1 - mm.life / 0.55) * 20 + 4;
    ctx.strokeStyle = mm.color;
    ctx.globalAlpha = Math.max(0, mm.life / 0.55);
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(mm.x, mm.y, r, 0, Math.PI * 2); ctx.stroke();
    ctx.globalAlpha = 1;
  }

  drawBase(70, canvas.height / 2, "blue", hpBlue);
  drawBase(canvas.width - 70, canvas.height / 2, "red", hpRed);

  // Turrets
  for (const t of turrets) {
    if (t.hp <= 0) continue;
    const isBlue = t.side === "blue";
    ctx.fillStyle = isBlue ? "#1e3a8a" : "#7f1d1d";
    ctx.strokeStyle = isBlue ? "#60a5fa" : "#fca5a5";
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(t.x, t.y, 16, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = "#f8fafc";
    ctx.font = "bold 10px system-ui"; ctx.textAlign = "center";
    ctx.fillText("TRỤ", t.x, t.y + 3);
    const pct = t.hp / t.maxHp;
    ctx.fillStyle = "#0f172a"; ctx.fillRect(t.x - 16, t.y - 25, 32, 4);
    ctx.fillStyle = isBlue ? "#38bdf8" : "#f87171"; ctx.fillRect(t.x - 16, t.y - 25, 32 * pct, 4);
  }

  // Units
  for (const e of entities) {
    const hidden = e.canHide && HIDING_SPOTS.some(s => Math.hypot(e.x - s.x, e.y - s.y) <= s.r * 0.85);
    ctx.save();
    if (hidden && e.side !== CFG.side) ctx.globalAlpha = 0.25;

    if (e.sel) {
      ctx.strokeStyle = "#fde047";
      ctx.lineWidth = 2.4;
      ctx.beginPath(); ctx.arc(e.x, e.y, e.r + 5.5, 0, Math.PI * 2); ctx.stroke();
      ctx.strokeStyle = "rgba(253, 224, 71, 0.22)";
      ctx.setLineDash([4, 4]);
      ctx.beginPath(); ctx.arc(e.x, e.y, e.rng, 0, Math.PI * 2); ctx.stroke();
      ctx.setLineDash([]);
    }

    // Shadow
    ctx.fillStyle = "rgba(0,0,0,0.35)";
    ctx.beginPath(); ctx.arc(e.x + 2, e.y + 3, e.r, 0, Math.PI * 2); ctx.fill();

    // Body
    ctx.fillStyle = e.color;
    ctx.strokeStyle = e.accent;
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(e.x, e.y, e.r, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

    // Barrel / heading
    ctx.strokeStyle = "#f8fafc";
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    ctx.moveTo(e.x, e.y);
    ctx.lineTo(e.x + Math.cos(e.angle) * (e.r + 6), e.y + Math.sin(e.angle) * (e.r + 6));
    ctx.stroke();

    // Tag
    ctx.font = `${Math.max(10, e.r - 2)}px system-ui`;
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText(e.tag, e.x, e.y + 0.5);

    // HP bar
    const hpPct = Math.max(0, e.hp / e.maxHp);
    ctx.fillStyle = "rgba(15, 23, 42, 0.9)";
    ctx.fillRect(e.x - 15, e.y - e.r - 11, 30, 4);
    ctx.fillStyle = e.side === "blue" ? "#38bdf8" : "#f87171";
    ctx.fillRect(e.x - 15, e.y - e.r - 11, 30 * hpPct, 4);
    ctx.restore();
  }

  // Projectiles
  for (const p of projectiles) {
    ctx.strokeStyle = p.color;
    ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(p.tx, p.ty); ctx.stroke();
  }

  // Particles
  for (const pt of particles) {
    ctx.globalAlpha = Math.max(0, pt.life / 0.38);
    ctx.fillStyle = pt.color;
    ctx.beginPath(); ctx.arc(pt.x, pt.y, 3.2, 0, Math.PI * 2); ctx.fill();
    ctx.globalAlpha = 1;
  }

  // Floating texts
  for (const ft of floatingTexts) {
    ctx.globalAlpha = Math.max(0, ft.life / 0.9);
    ctx.fillStyle = ft.color;
    ctx.font = "bold 12px system-ui";
    ctx.textAlign = "center";
    ctx.fillText(ft.text, ft.x, ft.y);
    ctx.globalAlpha = 1;
  }

  // Fog of War
  if (fogEnabled && CFG.mode === "pvp") {
    ctx.save();
    ctx.fillStyle = "rgba(6, 10, 16, 0.52)";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.globalCompositeOperation = "destination-out";
    ctx.fillStyle = "#000";
    const rev = (x, y, r) => { ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill(); };
    const ownBaseX = CFG.side === "blue" ? 70 : canvas.width - 70;
    rev(ownBaseX, canvas.height / 2, 290);
    turrets.filter(t => t.hp > 0 && t.side === CFG.side).forEach(t => rev(t.x, t.y, 210));
    entities.filter(e => e.side === CFG.side).forEach(e => rev(e.x, e.y, e.vision || 190));
    ctx.restore();
  }

  // Drag box
  if (drag) {
    ctx.fillStyle = "rgba(56, 189, 248, 0.12)";
    ctx.strokeStyle = "#38bdf8";
    ctx.lineWidth = 1.5;
    const x = Math.min(drag.x1, drag.x2), y = Math.min(drag.y1, drag.y2);
    const w = Math.abs(drag.x2 - drag.x1), h = Math.abs(drag.y2 - drag.y1);
    ctx.fillRect(x, y, w, h); ctx.strokeRect(x, y, w, h);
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
components.html(html_out, height=760, scrolling=False)

