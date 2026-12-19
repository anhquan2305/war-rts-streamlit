import json
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="RTS Chiến Dịch & 1v1 Online",
    page_icon="⚔️",
    layout="wide",
)

UNIT_CONFIG = [
    {"key": "1", "id": "Tho_Mo", "name": "Thợ Mỏ", "cost": 60, "pop": 1, "cd": 1.2, "hp": 70, "spd": 2.9, "rng": 0, "vision": 165, "dmg": 0, "rate": 99, "r": 11, "color": "#0284C7", "accent": "#FACC15", "canHide": True, "canAttack": False, "role": "miner", "tag": "⛏️"},
    {"key": "2", "id": "Bo_Binh", "name": "Bộ Binh", "cost": 50, "pop": 1, "cd": 1.0, "hp": 100, "spd": 3.1, "rng": 125, "vision": 175, "dmg": 15, "rate": 0.6, "r": 11, "color": "#2563EB", "accent": "#93C5FD", "canHide": True, "canAttack": True, "role": "infantry", "tag": "🪖"},
    {"key": "3", "id": "UAV", "name": "UAV Trinh Sát", "cost": 70, "pop": 1, "cd": 1.5, "hp": 50, "spd": 5.6, "rng": 0, "vision": 300, "dmg": 0, "rate": 99, "r": 12, "color": "#0F172A", "accent": "#22D3EE", "canHide": False, "canAttack": False, "role": "uav", "tag": "🛸"},
    {"key": "4", "id": "RPG", "name": "Chống Tăng", "cost": 80, "pop": 1, "cd": 2.0, "hp": 85, "spd": 2.7, "rng": 165, "vision": 185, "dmg": 25, "rate": 2.4, "r": 11, "color": "#1D4ED8", "accent": "#F59E0B", "canHide": True, "canAttack": True, "role": "rpg", "tag": "🚀"},
    {"key": "5", "id": "Ban_Tia", "name": "Bắn Tỉa", "cost": 100, "pop": 2, "cd": 2.5, "hp": 60, "spd": 2.8, "rng": 265, "vision": 235, "dmg": 75, "rate": 2.8, "r": 11, "color": "#1E40AF", "accent": "#E2E8F0", "canHide": True, "canAttack": True, "role": "sniper", "tag": "🎯"},
    {"key": "6", "id": "Phao_Binh", "name": "Pháo Binh", "cost": 150, "pop": 2, "cd": 2.6, "hp": 115, "spd": 2.35, "rng": 295, "vision": 220, "dmg": 40, "rate": 1.45, "r": 14, "color": "#1E3A8A", "accent": "#FDBA74", "canHide": False, "canAttack": True, "role": "artillery", "tag": "💣"},
    {"key": "7", "id": "Xe_Tang", "name": "Xe Tăng", "cost": 200, "pop": 4, "cd": 4.0, "hp": 400, "spd": 2.0, "rng": 195, "vision": 190, "dmg": 60, "rate": 2.1, "r": 19, "color": "#1D4ED8", "accent": "#60A5FA", "canHide": False, "canAttack": True, "role": "tank", "tag": "🛡️"},
    {"key": "8", "id": "MLRS", "name": "Pháo MLRS", "cost": 250, "pop": 5, "cd": 5.0, "hp": 140, "spd": 1.85, "rng": 355, "vision": 170, "dmg": 35, "rate": 4.5, "r": 17, "color": "#172554", "accent": "#38BDF8", "canHide": False, "canAttack": True, "role": "mlrs", "tag": "🔥"},
]

with st.sidebar:
    st.title("⚔️ Chiến Dịch & 1v1")
    mode = st.radio("Chế độ:", ["Chiến dịch (Địch tự spawn)", "1v1 Online (WebSocket)", "Luyện tập (Sandbox)"])
    room_code = st.text_input("Mã phòng 1v1", value="PHONG-01", disabled=mode.startswith("Chiến dịch"))
    side = st.selectbox(
        "Phe của bạn",
        ["blue", "red"],
        index=0,
        disabled=mode.startswith("Chiến dịch"),
        format_func=lambda s: "🔵 Phe Xanh (Trái)" if s == "blue" else "🔴 Phe Đỏ (Phải)",
    )
    relay_url = st.text_input(
        "URL Relay WebSocket (wss://...)",
        value="ws://localhost:8765",
        disabled=mode.startswith("Chiến dịch"),
        help="Dùng wss:// từ Render/Railway/Fly.io để 2 máy khác mạng chơi 1v1.",
    )
    st.caption("Chuột trái: kéo chọn | Chuột phải: điều quân | 1-8: gọi nhanh | H: giữ vị trí | S: dừng.")

mode_key = "campaign" if mode.startswith("Chiến dịch") else ("pvp" if mode.startswith("1v1") else "practice")
st.markdown(f"### {'⚔️ Chiến Dịch' if mode_key == 'campaign' else ('🌐 1v1 Online' if mode_key == 'pvp' else '🧪 Luyện Tập')} — Phòng `{room_code}`")

cfg = {
    "mode": mode_key,
    "room": room_code.strip() or "PHONG-01",
    "side": "blue" if mode_key == "campaign" else side,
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
  .wrap { width: 1160px; max-width: 100%; margin: 0 auto; background: #0c131c; border: 2px solid #283a4f; border-radius: 12px; overflow: hidden; position: relative; box-shadow: 0 16px 40px rgba(0,0,0,0.5); }
  .hud { display: flex; justify-content: space-between; align-items: center; padding: 8px 12px; background: linear-gradient(90deg, #091018, #122030); border-bottom: 1px solid #233448; gap: 8px; flex-wrap: wrap; font-size: 13px; font-weight: 700; }
  .status { padding: 3px 10px; border-radius: 999px; background: #162638; border: 1px solid #2d4a6b; color: #93c5fd; }
  .pill { padding: 3px 9px; border-radius: 6px; background: rgba(15,23,42,0.8); border: 1px solid rgba(148,163,184,0.22); }
  .tools { display: flex; gap: 6px; padding: 7px 10px; background: #0a1018; border-top: 1px solid #1d2c3e; flex-wrap: wrap; align-items: center; }
  button { background: linear-gradient(180deg, #1d324c, #142436); color: #f1f5f9; border: 1px solid #395b84; border-radius: 7px; padding: 6px 10px; cursor: pointer; font-weight: 700; font-size: 12px; transition: transform 0.08s ease, background 0.15s ease; }
  button:hover { background: linear-gradient(180deg, #28466b, #1b314b); }
  button:active { transform: translateY(1px); }
  button.active { border-color: #facc15; box-shadow: 0 0 0 1px rgba(250,204,21,0.35); color: #fef08a; }
  canvas { display: block; width: 100%; height: auto; background: #18231f; cursor: crosshair; }
  .banner { position: absolute; inset: 45px 0 96px 0; display: none; align-items: center; justify-content: center; background: rgba(6, 10, 16, 0.78); backdrop-filter: blur(3px); z-index: 5; }
  .banner-box { background: #0d1624; border: 2px solid #38bdf8; border-radius: 14px; padding: 26px 40px; text-align: center; box-shadow: 0 20px 50px rgba(0,0,0,0.65); }
  .banner-box h2 { font-size: 28px; margin-bottom: 14px; }
  .hint { margin-left: auto; font-size: 11px; color: #94a3b8; font-weight: 600; }
</style>
</head>
<body>
<div class="wrap">
  <div class="hud">
    <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center;">
      <span class="status" id="netStatus">🔌 Chờ kết nối...</span>
      <span class="pill" style="color:#FACC15;">💰 <span id="gold">450</span></span>
      <span class="pill" style="color:#60A5FA;">👥 Pop: <span id="pop">0</span>/50</span>
      <span class="pill" style="color:#38BDF8;">🏰 Xanh: <span id="hpBlue">2600</span></span>
      <span class="pill" style="color:#F87171;">🏴 Đỏ: <span id="hpRed">2600</span></span>
    </div>
    <div style="display:flex;gap:6px;align-items:center;">
      <button onclick="orderHold()">🛡️ Giữ vị trí (H)</button>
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
    <span class="hint">Thợ mỏ tự đào mỏ vàng & không tấn công • Chuột phải: điều quân</span>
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
let gold = CFG.mode === "practice" ? 9999 : 450;
let hpBlue = 2600, hpRed = 2600;
let gameOver = false;
let entities = [];
let turrets = [];
let projectiles = [];
let particles = [];
let floatingTexts = [];
let moveMarkers = [];
let drag = null;
let simTime = 0;
let enemySpawnTimer = 2.0;
let enemyWaveCount = 0;

const MINES = [
  { x: 185, y: 105 },
  { x: 185, y: canvas.height - 105 },
  { x: canvas.width - 185, y: 105 },
  { x: canvas.width - 185, y: canvas.height - 105 },
];

const HIDING_SPOTS = [
  { x: 350, y: 145, r: 48 },
  { x: 580, y: 405, r: 52 },
  { x: 810, y: 150, r: 46 },
  { x: 580, y: 125, r: 38 },
];

const TREES = [
  [125, 62, 16], [156, 52, 13], [248, 56, 15], [468, 62, 16], [685, 58, 14], [912, 62, 16], [1036, 58, 15],
  [128, 478, 16], [256, 484, 14], [442, 476, 16], [718, 482, 15], [902, 478, 16], [1035, 474, 14],
  [310, 205, 11], [850, 336, 11], [580, 205, 10], [580, 335, 10]
];

const terrainCache = document.createElement("canvas");
terrainCache.width = canvas.width;
terrainCache.height = canvas.height;

function drawTree(tctx, x, y, r) {
  tctx.fillStyle = "rgba(0,0,0,0.34)";
  tctx.beginPath(); tctx.arc(x + 3, y + 4, r, 0, Math.PI * 2); tctx.fill();
  const g = tctx.createRadialGradient(x - r * 0.3, y - r * 0.3, 2, x, y, r);
  g.addColorStop(0, "#5c8d58");
  g.addColorStop(0.65, "#36633b");
  g.addColorStop(1, "#1e3a25");
  tctx.fillStyle = g;
  tctx.beginPath(); tctx.arc(x, y, r, 0, Math.PI * 2); tctx.fill();
  tctx.strokeStyle = "#132618";
  tctx.lineWidth = 1.6;
  tctx.stroke();
}

function buildTerrainCache() {
  const tctx = terrainCache.getContext("2d");
  const bg = tctx.createLinearGradient(0, 0, 0, canvas.height);
  bg.addColorStop(0, "#24382a");
  bg.addColorStop(0.5, "#2d4332");
  bg.addColorStop(1, "#1d2e23");
  tctx.fillStyle = bg;
  tctx.fillRect(0, 0, canvas.width, canvas.height);

  for (let i = 0; i < 95; i++) {
    const x = ((i * 173 + 37) % (canvas.width - 40)) + 20;
    const y = ((i * 113 + 29) % (canvas.height - 40)) + 20;
    const r = 18 + (i % 5) * 10;
    tctx.fillStyle = i % 3 === 0 ? "rgba(134, 173, 118, 0.06)" : "rgba(12, 20, 15, 0.13)";
    tctx.beginPath(); tctx.arc(x, y, r, 0, Math.PI * 2); tctx.fill();
  }

  tctx.strokeStyle = "rgba(226, 232, 240, 0.045)";
  tctx.lineWidth = 1;
  for (let x = 0; x <= canvas.width; x += 58) {
    tctx.beginPath(); tctx.moveTo(x, 0); tctx.lineTo(x, canvas.height); tctx.stroke();
  }
  for (let y = 0; y <= canvas.height; y += 54) {
    tctx.beginPath(); tctx.moveTo(0, y); tctx.lineTo(canvas.width, y); tctx.stroke();
  }

  tctx.save();
  tctx.lineCap = "round";
  const drawLane = (w, color, dash = null) => {
    tctx.beginPath();
    tctx.moveTo(85, canvas.height / 2);
    tctx.bezierCurveTo(360, canvas.height / 2 - 68, 800, canvas.height / 2 + 68, canvas.width - 85, canvas.height / 2);
    tctx.strokeStyle = color;
    tctx.lineWidth = w;
    if (dash) tctx.setLineDash(dash); else tctx.setLineDash([]);
    tctx.stroke();
  };
  drawLane(68, "rgba(10, 16, 13, 0.58)");
  drawLane(58, "#5e594b");
  drawLane(46, "#736d5d");
  drawLane(2, "rgba(254, 240, 138, 0.28)", [14, 14]);
  tctx.restore();

  const drawPad = (x, strokeCol, fillCol) => {
    tctx.save();
    tctx.fillStyle = fillCol;
    tctx.strokeStyle = strokeCol;
    tctx.lineWidth = 2;
    tctx.beginPath(); tctx.roundRect(x - 62, canvas.height / 2 - 115, 124, 230, 14);
    tctx.fill(); tctx.stroke();
    tctx.restore();
  };
  drawPad(78, "rgba(56, 189, 248, 0.38)", "rgba(30, 58, 138, 0.22)");
  drawPad(canvas.width - 78, "rgba(248, 113, 113, 0.38)", "rgba(127, 29, 29, 0.22)");

  for (const s of HIDING_SPOTS) {
    const g = tctx.createRadialGradient(s.x, s.y, 4, s.x, s.y, s.r);
    g.addColorStop(0, "rgba(22, 101, 52, 0.74)");
    g.addColorStop(0.65, "rgba(21, 128, 61, 0.38)");
    g.addColorStop(1, "rgba(21, 128, 61, 0)");
    tctx.fillStyle = g;
    tctx.beginPath(); tctx.arc(s.x, s.y, s.r, 0, Math.PI * 2); tctx.fill();
    tctx.strokeStyle = "rgba(134, 239, 172, 0.45)";
    tctx.setLineDash([5, 5]);
    tctx.beginPath(); tctx.arc(s.x, s.y, s.r * 0.82, 0, Math.PI * 2); tctx.stroke();
    tctx.setLineDash([]);
  }

  for (const [tx, ty, tr] of TREES) drawTree(tctx, tx, ty, tr);

  for (const m of MINES) {
    tctx.fillStyle = "rgba(0,0,0,0.35)";
    tctx.beginPath(); tctx.ellipse(m.x + 2, m.y + 4, 24, 15, 0, 0, Math.PI * 2); tctx.fill();
    const g = tctx.createRadialGradient(m.x, m.y, 2, m.x, m.y, 28);
    g.addColorStop(0, "rgba(250, 204, 21, 0.36)");
    g.addColorStop(1, "rgba(250, 204, 21, 0)");
    tctx.fillStyle = g;
    tctx.beginPath(); tctx.arc(m.x, m.y, 28, 0, Math.PI * 2); tctx.fill();
    tctx.fillStyle = "#eab308";
    tctx.strokeStyle = "#fef08a";
    tctx.lineWidth = 1.6;
    tctx.beginPath();
    tctx.moveTo(m.x, m.y - 13);
    tctx.lineTo(m.x + 15, m.y - 2);
    tctx.lineTo(m.x + 9, m.y + 12);
    tctx.lineTo(m.x - 10, m.y + 12);
    tctx.lineTo(m.x - 15, m.y - 2);
    tctx.closePath();
    tctx.fill(); tctx.stroke();
  }

  tctx.strokeStyle = "rgba(148, 163, 184, 0.25)";
  tctx.lineWidth = 3;
  tctx.strokeRect(2, 2, canvas.width - 4, canvas.height - 4);
}
buildTerrainCache();

function initTurrets() {
  turrets = [
    { id: "t_b1", side: "blue", x: 255, y: canvas.height / 2 - 82, hp: 650, maxHp: 650, rng: 195, dmg: 22, cd: 0, angle: 0 },
    { id: "t_b2", side: "blue", x: 255, y: canvas.height / 2 + 82, hp: 650, maxHp: 650, rng: 195, dmg: 22, cd: 0, angle: 0 },
    { id: "t_r1", side: "red",  x: canvas.width - 255, y: canvas.height / 2 - 82, hp: 650, maxHp: 650, rng: 195, dmg: 22, cd: 0, angle: Math.PI },
    { id: "t_r2", side: "red",  x: canvas.width - 255, y: canvas.height / 2 + 82, hp: 650, maxHp: 650, rng: 195, dmg: 22, cd: 0, angle: Math.PI },
  ];
}
initTurrets();

const spawnBar = document.getElementById("spawnBar");
UNITS.forEach(u => {
  const b = document.createElement("button");
  b.textContent = `${u.tag} [${u.key}] ${u.name} ($${u.cost})`;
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

function setStatus(txt) { document.getElementById("netStatus").textContent = txt; }

if (CFG.mode === "practice") {
  document.getElementById("sandboxBar").style.display = "flex";
  setStatus("🧪 Luyện tập (Offline)");
  syncSandboxButtons();
} else if (CFG.mode === "pvp") {
  connectRelay();
} else {
  setStatus("⚔️ Chiến dịch (Địch tự spawn)");
}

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
  floatingTexts.push({ x, y, text, color, life: 0.95 });
}

function nearestMine(x, y) {
  let best = MINES[0], bd = Infinity;
  for (const m of MINES) {
    const d = Math.hypot(m.x - x, m.y - y);
    if (d < bd) { bd = d; best = m; }
  }
  return best;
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
    const sx = isBlue ? 128 + Math.random() * 28 : canvas.width - 128 - Math.random() * 28;
    const sy = canvas.height / 2 + (Math.random() - 0.5) * 120;
    const mine = nearestMine(sx, sy);

    entities.push({
      id: cmd.nonce || Math.random().toString(36).slice(2, 8),
      side: cmd.side,
      type: def.id,
      role: def.role || "infantry",
      name: def.name,
      pop: def.pop || 1,
      canHide: !!def.canHide,
      canAttack: !!def.canAttack && (def.dmg || 0) > 0,
      x: sx, y: sy,
      angle: isBlue ? 0 : Math.PI,
      hp: def.hp, maxHp: def.hp,
      spd: def.spd * 0.48,
      rng: def.rng || 0,
      vision: def.vision || 180,
      dmg: def.canAttack ? (def.dmg || 0) : 0,
      r: def.r,
      accent: isBlue ? def.accent : "#FCA5A5",
      tx: def.role === "miner" ? mine.x : (isBlue ? canvas.width - 135 : 135),
      ty: def.role === "miner" ? mine.y : (canvas.height / 2 + (Math.random() - 0.5) * 60),
      hold: false,
      sel: false,
      cd: 0,
      mineCd: 0,
      walkPhase: Math.random() * Math.PI * 2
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
    entities.filter(e => e.side === cmd.side && cmd.ids.includes(e.id)).forEach(e => { e.hold = true; e.tx = e.x; e.ty = e.y; });
  } else if (cmd.action === "stop") {
    entities.filter(e => e.side === cmd.side && cmd.ids.includes(e.id)).forEach(e => { e.hold = false; e.tx = e.x; e.ty = e.y; });
  } else if (cmd.action === "reset") {
    entities = []; projectiles = []; particles = []; floatingTexts = []; moveMarkers = [];
    initTurrets();
    hpBlue = 2600; hpRed = 2600;
    enemySpawnTimer = 2.0;
    enemyWaveCount = 0;
    gameOver = false;
    document.getElementById("endBanner").style.display = "none";
    gold = CFG.mode === "practice" ? 9999 : 450;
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
  if (!drag) return;
  const rect = canvas.getBoundingClientRect();
  drag.x2 = (e.clientX - rect.left) * (canvas.width / rect.width);
  drag.y2 = (e.clientY - rect.top) * (canvas.height / rect.height);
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
  const title = document.getElementById("endTitle");
  if (CFG.mode === "campaign") {
    title.textContent = winnerSide === "blue" ? "🏆 CHIẾN THẮNG CHIẾN DỊCH!" : "💀 NHÀ CHÍNH XANH BỊ PHÁ HỦY!";
  } else if (CFG.mode === "practice") {
    title.textContent = winnerSide === "blue" ? "🏆 Phe Xanh phá hủy Nhà Chính Đỏ!" : "💥 Nhà Chính Xanh bị phá hủy!";
  } else {
    title.textContent = winnerSide === CFG.side ? "🏆 CHIẾN THẮNG!" : "💀 THẤT BẠI!";
  }
  document.getElementById("endBanner").style.display = "flex";
}

function update(dt) {
  simTime += dt;
  if (!gameOver) {
    if (CFG.mode === "pvp" || CFG.mode === "campaign") gold += dt * 13;

    if (CFG.mode === "campaign") {
      enemySpawnTimer -= dt;
      if (enemySpawnTimer <= 0) {
        enemyWaveCount += 1;
        const pool = ["Bo_Binh", "Bo_Binh", "RPG", "Ban_Tia", "Phao_Binh", "Xe_Tang", "MLRS"];
        const waveSize = Math.min(4, 1 + Math.floor(enemyWaveCount / 3));
        for (let i = 0; i < waveSize; i++) {
          const pick = pool[(enemyWaveCount + i * 2) % pool.length];
          applyCmd({ action: "spawn", side: "red", typeId: pick }, true);
        }
        if (enemyWaveCount % 4 === 1) {
          applyCmd({ action: "spawn", side: "red", typeId: "Tho_Mo" }, true);
        }
        enemySpawnTimer = Math.max(3.2, 7.5 - enemyWaveCount * 0.25);
      }
    }

    for (const t of turrets) {
      if (t.hp <= 0) continue;
      if (t.cd > 0) t.cd -= dt;
      const enemy = entities.find(o => o.side !== t.side && Math.hypot(o.x - t.x, o.y - t.y) <= t.rng);
      if (enemy) {
        t.angle = Math.atan2(enemy.y - t.y, enemy.x - t.x);
        if (t.cd <= 0) {
          t.cd = 1.1;
          projectiles.push({ x: t.x, y: t.y, tx: enemy.x, ty: enemy.y, side: t.side, dmg: t.dmg, targetId: enemy.id, t: 0, color: t.side === "blue" ? "#38BDF8" : "#FB7185" });
        }
      }
    }

    for (const e of entities) {
      if (e.cd > 0) e.cd -= dt;
      if (e.role === "miner") {
        const mine = nearestMine(e.x, e.y);
        const distMine = Math.hypot(mine.x - e.x, mine.y - e.y);
        if (!e.hold && distMine > 28) {
          e.angle = Math.atan2(mine.y - e.y, mine.x - e.x);
          e.x += Math.cos(e.angle) * e.spd; e.y += Math.sin(e.angle) * e.spd;
          e.walkPhase += dt * 10;
        } else if (distMine <= 46) {
          e.mineCd -= dt;
          if (e.mineCd <= 0) {
            e.mineCd = 2.6;
            if (e.side === CFG.side) { gold += 25; addFloatText(e.x, e.y - 16, "+25", "#FACC15"); }
          }
        }
        continue;
      }
      if (e.role === "uav") {
        if (!e.hold) {
          const dist = Math.hypot(e.tx - e.x, e.ty - e.y);
          if (dist > 10) {
            e.angle = Math.atan2(e.ty - e.y, e.tx - e.x);
            e.x += Math.cos(e.angle) * e.spd; e.y += Math.sin(e.angle) * e.spd;
          }
        }
        continue;
      }
      const enemies = entities.filter(o => o.side !== e.side);
      let target = null, best = Infinity;
      for (const o of enemies) {
        const d = Math.hypot(o.x - e.x, o.y - e.y);
        if (d < best) { best = d; target = o; }
      }
      const enemyTurret = turrets.find(t => t.hp > 0 && t.side !== e.side && Math.hypot(t.x - e.x, t.y - e.y) <= e.rng);
      const baseX = e.side === "blue" ? canvas.width - 78 : 78;
      const baseY = canvas.height / 2;
      const dBase = Math.hypot(baseX - e.x, baseY - e.y);

      if (e.canAttack && target && best <= e.rng) {
        e.angle = Math.atan2(target.y - e.y, target.x - e.x);
        if (e.cd <= 0) {
          e.cd = 0.85;
          projectiles.push({ x: e.x, y: e.y, tx: target.x, ty: target.y, side: e.side, dmg: e.dmg, targetId: target.id, t: 0, color: e.accent });
        }
      } else if (e.canAttack && enemyTurret) {
        e.angle = Math.atan2(enemyTurret.y - e.y, enemyTurret.x - e.x);
        if (e.cd <= 0) {
          e.cd = 0.9;
          projectiles.push({ x: e.x, y: e.y, tx: enemyTurret.x, ty: enemyTurret.y, side: e.side, dmg: e.dmg, targetTurretId: enemyTurret.id, t: 0, color: e.accent });
        }
      } else if (e.canAttack && dBase <= e.rng) {
        e.angle = Math.atan2(baseY - e.y, baseX - e.x);
        if (e.cd <= 0) {
          e.cd = 0.95;
          projectiles.push({ x: e.x, y: e.y, tx: baseX, ty: baseY, side: e.side, dmg: e.dmg, targetBase: true, t: 0, color: e.accent });
        }
      } else if (!e.hold) {
        const gx = (e.canAttack && target && best < 250) ? target.x : e.tx;
        const gy = (e.canAttack && target && best < 250) ? target.y : e.ty;
        const dist = Math.hypot(gx - e.x, gy - e.y);
        if (dist > 6) {
          e.angle = Math.atan2(gy - e.y, gx - e.x);
          e.x += Math.cos(e.angle) * e.spd; e.y += Math.sin(e.angle) * e.spd;
          e.walkPhase += dt * 11;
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
  ctx.fillStyle = "rgba(0,0,0,0.42)";
  ctx.fillRect(x - 36, y - 38, 78, 84);
  ctx.fillStyle = isBlue ? "#1e3a8a" : "#7f1d1d";
  ctx.strokeStyle = isBlue ? "#93c5fd" : "#fca5a5";
  ctx.lineWidth = 2.5;
  ctx.beginPath(); ctx.roundRect(x - 38, y - 42, 76, 84, 8); ctx.fill(); ctx.stroke();
  ctx.fillStyle = isBlue ? "#2563eb" : "#b91c1c";
  ctx.beginPath(); ctx.roundRect(x - 24, y - 26, 48, 52, 5); ctx.fill();
  ctx.fillStyle = "#f8fafc"; ctx.font = "bold 11px system-ui"; ctx.textAlign = "center";
  ctx.fillText(isBlue ? "HQ XANH" : "HQ ĐỎ", x, y + 4);
  const pct = Math.max(0, hp / 2600);
  ctx.fillStyle = "#0b1220"; ctx.fillRect(x - 40, y - 58, 80, 9);
  ctx.fillStyle = isBlue ? "#38bdf8" : "#f87171"; ctx.fillRect(x - 40, y - 58, 80 * pct, 9);
  ctx.restore();
}

function drawTracks(r, offset) {
  ctx.fillStyle = "#111827";
  ctx.fillRect(-r * 1.05, -r * 0.96, r * 2.1, r * 0.36);
  ctx.fillRect(-r * 1.05, r * 0.60, r * 2.1, r * 0.36);
  ctx.fillStyle = "#475569";
  for (let tx = -r * 0.9 + (offset % 6); tx < r * 0.95; tx += 6) {
    ctx.fillRect(tx, -r * 0.92, 2.5, r * 0.28);
    ctx.fillRect(tx, r * 0.64, 2.5, r * 0.28);
  }
}

function drawUnitShape(e) {
  const isBlue = e.side === "blue";
  const hull = isBlue ? "#1d4ed8" : "#b91c1c";
  const trim = isBlue ? "#93c5fd" : "#fca5a5";
  const darkHull = isBlue ? "#1e3a8a" : "#7f1d1d";

  ctx.save();
  ctx.translate(e.x, e.y);
  ctx.rotate(e.angle);
  ctx.fillStyle = "rgba(0,0,0,0.38)";
  ctx.beginPath(); ctx.ellipse(2, 3.5, e.r + 2, e.r * 0.85, 0, 0, Math.PI * 2); ctx.fill();

  if (e.role === "tank") {
    drawTracks(e.r, e.walkPhase * 4);
    ctx.fillStyle = hull; ctx.strokeStyle = trim; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.roundRect(-e.r * 0.88, -e.r * 0.62, e.r * 1.76, e.r * 1.24, 4); ctx.fill(); ctx.stroke();
    ctx.fillStyle = "#cbd5e1"; ctx.fillRect(2, -3.5, e.r + 12, 7);
    ctx.fillStyle = "#334155"; ctx.fillRect(e.r + 7, -4.5, 5, 9);
    ctx.fillStyle = darkHull; ctx.beginPath(); ctx.arc(-2, 0, e.r * 0.48, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  } else if (e.role === "artillery") {
    drawTracks(e.r, e.walkPhase * 3);
    ctx.fillStyle = darkHull; ctx.strokeStyle = trim; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.roundRect(-e.r * 0.95, -e.r * 0.6, e.r * 1.9, e.r * 1.2, 4); ctx.fill(); ctx.stroke();
    ctx.fillStyle = "#fdba74"; ctx.fillRect(0, -4.5, e.r + 15, 9);
    ctx.fillStyle = hull; ctx.beginPath(); ctx.arc(-4, 0, e.r * 0.42, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  } else if (e.role === "mlrs") {
    drawTracks(e.r, e.walkPhase * 3);
    ctx.fillStyle = "#1e293b"; ctx.strokeStyle = trim; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.roundRect(-e.r * 0.95, -e.r * 0.65, e.r * 1.9, e.r * 1.3, 4); ctx.fill(); ctx.stroke();
    ctx.fillStyle = isBlue ? "#0284c7" : "#991b1b";
    ctx.fillRect(-e.r * 0.5, -e.r * 0.48, e.r * 1.35, e.r * 0.4);
    ctx.fillRect(-e.r * 0.5, e.r * 0.08, e.r * 1.35, e.r * 0.4);
    ctx.fillStyle = "#facc15";
    for (let rx = -2; rx <= e.r * 0.7; rx += 5) {
      ctx.fillRect(rx, -e.r * 0.4, 2.5, 2.5);
      ctx.fillRect(rx, e.r * 0.22, 2.5, 2.5);
    }
  } else if (e.role === "uav") {
    ctx.strokeStyle = "rgba(34, 211, 238, 0.35)"; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(-e.r * 1.4, -e.r * 0.6); ctx.lineTo(-e.r * 0.6, 0); ctx.lineTo(-e.r * 1.4, e.r * 0.6); ctx.stroke();
    ctx.fillStyle = "#0f172a"; ctx.strokeStyle = "#22d3ee"; ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(e.r + 6, 0); ctx.lineTo(-e.r, -e.r * 1.05); ctx.lineTo(-e.r * 0.4, 0); ctx.lineTo(-e.r, e.r * 1.05);
    ctx.closePath(); ctx.fill(); ctx.stroke();
  } else if (e.role === "miner") {
    const bob = Math.sin(e.walkPhase) * 1.4;
    ctx.fillStyle = hull; ctx.strokeStyle = "#facc15"; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.ellipse(0, bob * 0.4, e.r * 0.78, e.r * 1.02, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = "#facc15"; ctx.beginPath(); ctx.arc(1, bob * 0.4, e.r * 0.55, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = "#e2e8f0"; ctx.lineWidth = 2.5;
    ctx.beginPath(); ctx.moveTo(3, 0); ctx.lineTo(e.r + 5, 0); ctx.stroke();
    ctx.strokeStyle = "#facc15"; ctx.lineWidth = 2.5;
    ctx.beginPath(); ctx.arc(e.r + 4, 0, 4.5, -1.1, 1.1); ctx.stroke();
  } else {
    const bob = Math.sin(e.walkPhase) * 1.2;
    ctx.fillStyle = hull; ctx.strokeStyle = trim; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.ellipse(0, bob * 0.4, e.r * 0.75, e.r * 1.05, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    if (e.role === "rpg") {
      ctx.fillStyle = "#334155"; ctx.strokeStyle = "#f59e0b"; ctx.lineWidth = 1.5;
      ctx.fillRect(-4, -3, e.r + 12, 6); ctx.strokeRect(-4, -3, e.r + 12, 6);
    } else if (e.role === "sniper") {
      ctx.strokeStyle = "#f8fafc"; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(e.r + 14, 0); ctx.stroke();
    } else {
      ctx.strokeStyle = "#e2e8f0"; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(2, 0); ctx.lineTo(e.r + 8, 0); ctx.stroke();
    }
    ctx.fillStyle = darkHull; ctx.beginPath(); ctx.arc(0, bob * 0.4, e.r * 0.52, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  }
  ctx.restore();
}

function draw() {
  ctx.drawImage(terrainCache, 0, 0);
  for (const mm of moveMarkers) {
    const r = (1 - mm.life / 0.55) * 20 + 4;
    ctx.strokeStyle = mm.color; ctx.globalAlpha = Math.max(0, mm.life / 0.55); ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(mm.x, mm.y, r, 0, Math.PI * 2); ctx.stroke(); ctx.globalAlpha = 1;
  }
  drawBase(78, canvas.height / 2, "blue", hpBlue);
  drawBase(canvas.width - 78, canvas.height / 2, "red", hpRed);
  for (const t of turrets) {
    if (t.hp <= 0) continue;
    const isBlue = t.side === "blue";
    ctx.save(); ctx.translate(t.x, t.y);
    ctx.fillStyle = isBlue ? "#1e3a8a" : "#7f1d1d"; ctx.strokeStyle = isBlue ? "#93c5fd" : "#fca5a5"; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(0, 0, 17, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.rotate(t.angle); ctx.fillStyle = "#e2e8f0"; ctx.fillRect(0, -3.5, 22, 7); ctx.restore();
    const pct = t.hp / t.maxHp;
    ctx.fillStyle = "#0b1220"; ctx.fillRect(t.x - 18, t.y - 27, 36, 4);
    ctx.fillStyle = isBlue ? "#38bdf8" : "#f87171"; ctx.fillRect(t.x - 18, t.y - 27, 36 * pct, 4);
  }
  for (const e of entities) {
    const hidden = e.canHide && HIDING_SPOTS.some(s => Math.hypot(e.x - s.x, e.y - s.y) <= s.r * 0.85);
    ctx.save();
    if (hidden && e.side !== CFG.side) ctx.globalAlpha = 0.22;
    if (e.sel) {
      ctx.strokeStyle = "#fde047"; ctx.lineWidth = 2.4;
      ctx.beginPath(); ctx.arc(e.x, e.y, e.r + 6, 0, Math.PI * 2); ctx.stroke();
      if (e.rng > 0) {
        ctx.strokeStyle = "rgba(253, 224, 71, 0.2)"; ctx.setLineDash([4, 4]);
        ctx.beginPath(); ctx.arc(e.x, e.y, e.rng, 0, Math.PI * 2); ctx.stroke(); ctx.setLineDash([]);
      }
    }
    drawUnitShape(e);
    const hpPct = Math.max(0, e.hp / e.maxHp);
    ctx.fillStyle = "rgba(15, 23, 42, 0.9)"; ctx.fillRect(e.x - 15, e.y - e.r - 12, 30, 4);
    ctx.fillStyle = e.side === "blue" ? "#38bdf8" : "#f87171"; ctx.fillRect(e.x - 15, e.y - e.r - 12, 30 * hpPct, 4);
    ctx.restore();
  }
  for (const p of projectiles) {
    ctx.strokeStyle = p.color; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(p.tx, p.ty); ctx.stroke();
  }
  for (const pt of particles) {
    ctx.globalAlpha = Math.max(0, pt.life / 0.38); ctx.fillStyle = pt.color;
    ctx.beginPath(); ctx.arc(pt.x, pt.y, 3.2, 0, Math.PI * 2); ctx.fill(); ctx.globalAlpha = 1;
  }
  for (const ft of floatingTexts) {
    ctx.globalAlpha = Math.max(0, ft.life / 0.95); ctx.fillStyle = ft.color;
    ctx.font = "bold 12px system-ui"; ctx.textAlign = "center"; ctx.fillText(ft.text, ft.x, ft.y); ctx.globalAlpha = 1;
  }
  if (fogEnabled && CFG.mode === "pvp") {
    ctx.save();
    ctx.fillStyle = "rgba(6, 10, 16, 0.54)"; ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.globalCompositeOperation = "destination-out"; ctx.fillStyle = "#000";
    const rev = (x, y, r) => { ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill(); };
    const ownBaseX = CFG.side === "blue" ? 78 : canvas.width - 78;
    rev(ownBaseX, canvas.height / 2, 290);
    turrets.filter(t => t.hp > 0 && t.side === CFG.side).forEach(t => rev(t.x, t.y, 210));
    entities.filter(e => e.side === CFG.side).forEach(e => rev(e.x, e.y, e.vision || 190));
    ctx.restore();
  }
  if (drag) {
    ctx.fillStyle = "rgba(56, 189, 248, 0.14)"; ctx.strokeStyle = "#38bdf8"; ctx.lineWidth = 1.5;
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
