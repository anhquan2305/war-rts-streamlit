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
  .wrap { width: 1160px; max-width: 100%; margin: 0 auto; background: #141b24; border: 2px solid #253344; border-radius: 10px; overflow: hidden; }
  .hud { display: flex; justify-content: space-between; align-items: center; padding: 8px 12px; background: #0f1620; border-bottom: 1px solid #1e293b; gap: 8px; flex-wrap: wrap; font-size: 13px; font-weight: 700; }
  .status { padding: 3px 9px; border-radius: 6px; background: #1e293b; color: #93c5fd; }
  .tools { display: flex; gap: 6px; padding: 6px 10px; background: #111822; border-top: 1px solid #1e293b; flex-wrap: wrap; }
  button { background: #1b2c44; color: #fff; border: 1px solid #33527a; border-radius: 6px; padding: 6px 10px; cursor: pointer; font-weight: 700; font-size: 12px; }
  button:hover { background: #263f61; }
  canvas { display: block; width: 100%; height: auto; background: #1c2a33; cursor: crosshair; }
</style>
</head>
<body>
<div class="wrap">
  <div class="hud">
    <div style="display:flex;gap:12px;flex-wrap:wrap;">
      <span class="status" id="netStatus">🔌 Chờ kết nối...</span>
      <span style="color:#FACC15;">💰 <span id="gold">500</span></span>
      <span style="color:#38BDF8;">🏰 Xanh: <span id="hpBlue">2600</span></span>
      <span style="color:#F87171;">🏴 Đỏ: <span id="hpRed">2600</span></span>
    </div>
    <button onclick="resetMatch()">🔄 Ván mới</button>
  </div>
  <canvas id="c" width="1160" height="520"></canvas>
  <div class="tools" id="spawnBar"></div>
  <div class="tools" id="sandboxBar" style="display:none;">
    <button onclick="toggleFog()">👁️ Bật/Tắt Fog</button>
    <button onclick="addGold(5000)">💰 +5000 Vàng</button>
    <button onclick="healBases()">❤️ Hồi đầy Nhà Chính</button>
    <button onclick="toggleFreeSpawn()">⚡ Free Spawn: <span id="freeLabel">TẮT</span></button>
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
let entities = []; // {id, side, type, x, y, hp, maxHp, spd, rng, dmg, r, tx, ty, sel, cd}
let drag = null;

const spawnBar = document.getElementById("spawnBar");
UNITS.forEach(u => {
  const b = document.createElement("button");
  b.textContent = `[${u.key}] ${u.name} ($${u.cost})`;
  b.onclick = () => sendOrSpawnUnit(CFG.side, u.id);
  spawnBar.appendChild(b);
});

if (CFG.mode === "practice") {
  document.getElementById("sandboxBar").style.display = "flex";
  document.getElementById("netStatus").textContent = "🧪 Luyện tập (Offline)";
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
      x: isBlue ? 140 + Math.random() * 40 : canvas.width - 140 - Math.random() * 40,
      y: canvas.height / 2 + (Math.random() - 0.5) * 140,
      hp: def.hp, maxHp: def.hp,
      spd: def.spd * 0.45,
      rng: def.rng || 110,
      dmg: def.dmg || 8,
      r: def.r,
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
    entities = []; hpBlue = 2600; hpRed = 2600;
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
function healBases() { hpBlue = 2600; hpRed = 2600; }
function toggleFreeSpawn() { freeSpawn = !freeSpawn; document.getElementById("freeLabel").textContent = freeSpawn ? "BẬT" : "TẮT"; }
function clearEnemies() { entities = entities.filter(e => e.side === CFG.side); }

canvas.addEventListener("contextmenu", e => e.preventDefault());
canvas.addEventListener("mousedown", e => {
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

function update(dt) {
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

    if (target && best <= e.rng) {
      if (e.cd <= 0) { e.cd = 0.8; target.hp -= e.dmg; }
    } else if (dBase <= e.rng) {
      if (e.cd <= 0) {
        e.cd = 0.9;
        if (e.side === "blue") hpRed = Math.max(0, hpRed - e.dmg);
        else hpBlue = Math.max(0, hpBlue - e.dmg);
      }
    } else {
      const gx = target ? target.x : e.tx;
      const gy = target ? target.y : e.ty;
      const ang = Math.atan2(gy - e.y, gx - e.x);
      e.x += Math.cos(ang) * e.spd;
      e.y += Math.sin(ang) * e.spd;
    }
  }
  entities = entities.filter(e => e.hp > 0);
  document.getElementById("gold").textContent = Math.floor(gold);
  document.getElementById("hpBlue").textContent = Math.ceil(hpBlue);
  document.getElementById("hpRed").textContent = Math.ceil(hpRed);
}

function draw() {
  ctx.fillStyle = "#1c2a33";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  // Bases
  ctx.fillStyle = "#1d4ed8"; ctx.fillRect(45, canvas.height / 2 - 30, 50, 60);
  ctx.fillStyle = "#dc2626"; ctx.fillRect(canvas.width - 95, canvas.height / 2 - 30, 50, 60);

  for (const e of entities) {
    ctx.beginPath();
    ctx.arc(e.x, e.y, e.r, 0, Math.PI * 2);
    ctx.fillStyle = e.side === "blue" ? "#38bdf8" : "#f87171";
    ctx.fill();
    if (e.sel) { ctx.strokeStyle = "#fde047"; ctx.lineWidth = 2.5; ctx.stroke(); }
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

html_out = html_code.replace("__CFG_JSON__", json.dumps(cfg)).replace("__UNITS_JSON__", json.dumps(UNIT_CONFIG))
components.html(html_out, height=690, scrolling=False)
