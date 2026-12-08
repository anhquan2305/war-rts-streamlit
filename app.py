import json
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Chiến Tranh Hiện Đại RTS - Phe Xanh Dương",
    page_icon="⚔️",
    layout="wide",
)

UNIT_CONFIG = [
    {"key": "1", "id": "Bo_Binh", "name": "Bộ Binh", "cost": 50, "cd": 1.0, "hp": 100, "spd": 1.8, "rng": 125, "dmg": 15, "rate": 0.6, "r": 11, "color": "#2B6CB0", "accent": "#63B3ED"},
    {"key": "2", "id": "UAV", "name": "UAV Trinh Sát", "cost": 70, "cd": 1.5, "hp": 50, "spd": 3.4, "rng": 0, "dmg": 0, "rate": 99, "r": 12, "color": "#1A365D", "accent": "#00E5FF"},
    {"key": "3", "id": "RPG", "name": "Chống Tăng", "cost": 80, "cd": 2.0, "hp": 85, "spd": 1.5, "rng": 165, "dmg": 25, "rate": 2.4, "r": 11, "color": "#2C5282", "accent": "#4299E1"},
    {"key": "4", "id": "Ban_Tia", "name": "Bắn Tỉa", "cost": 100, "cd": 2.5, "hp": 60, "spd": 1.6, "rng": 250, "dmg": 75, "rate": 2.8, "r": 11, "color": "#2B6CB0", "accent": "#90CDF4"},
    {"key": "5", "id": "Xe_Tang", "name": "Xe Tăng", "cost": 200, "cd": 4.0, "hp": 400, "spd": 1.1, "rng": 190, "dmg": 60, "rate": 2.1, "r": 19, "color": "#1D4ED8", "accent": "#60A5FA"},
    {"key": "6", "id": "MLRS", "name": "Pháo MLRS", "cost": 250, "cd": 5.0, "hp": 140, "spd": 1.0, "rng": 340, "dmg": 35, "rate": 4.5, "r": 17, "color": "#1E3A8A", "accent": "#38BDF8"},
]

if "matches" not in st.session_state:
    st.session_state.matches = []

with st.sidebar:
    st.title("🎖️ Bộ Tư Lệnh Phe Xanh")
    st.caption("Quân ta màu XANH DƯƠNG • Địch màu ĐỎ")
    max_pop = st.slider("Giới hạn quân số ta", min_value=10, max_value=40, value=20, step=5)
    income_per_sec = st.slider("Tiền cộng mỗi giây ($)", min_value=5, max_value=40, value=15, step=5)

    st.divider()
    st.subheader("🔥 Điều chỉnh mật độ địch")
    enemy_spawn_interval = st.slider("Giãn cách mỗi đợt địch (giây)", min_value=1.5, max_value=8.0, value=3.2, step=0.5)
    max_enemies = st.slider("Số quân địch tối đa trên sân", min_value=10, max_value=35, value=22, step=2)

    st.divider()
    st.subheader("Ghi nhận kết quả ván")
    kills_input = st.number_input("Số địch đã hạ", min_value=0, max_value=999, value=0)
    if st.button("Lưu lượt chơi", use_container_width=True):
        st.session_state.matches.append({"kills": int(kills_input)})
        st.success("Đã lưu kết quả!")

    if st.session_state.matches:
        st.write("**Lịch sử diệt địch:**")
        for idx, m in enumerate(reversed(st.session_state.matches[-5:]), start=1):
            st.write(f"- Lượt gần đây #{idx}: **{m['kills']}** mục tiêu")

st.markdown("### ⚔️ Chiến Tranh Hiện Đại — Phe Ta Màu Xanh Dương (Blue Faction)")

unit_json = json.dumps(UNIT_CONFIG)

html_game = f"""
<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; user-select: none; }}
  body {{
    background: transparent;
    color: #eef2f6;
    font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
  }}
  .wrap {{
    width: 960px;
    max-width: 100%;
    background: #141b24;
    border: 2px solid #253344;
    border-radius: 10px;
    overflow: hidden;
    box-shadow: 0 8px 32px rgba(0,0,0,0.5);
  }}
  .hud {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 9px 14px;
    background: #0f1620;
    border-bottom: 1px solid #1e293b;
    font-weight: 700;
    font-size: 14px;
  }}
  .hud-left {{ display: flex; gap: 18px; flex-wrap: wrap; }}
  .money {{ color: #60A5FA; }}
  .pop {{ color: #93C5FD; }}
  .enemy-cnt {{ color: #F87171; }}
  .kills {{ color: #F59E0B; }}
  button.reset {{
    background: #1e293b;
    color: #fff;
    border: 1px solid #334155;
    padding: 4px 10px;
    border-radius: 6px;
    cursor: pointer;
    font-weight: 600;
  }}
  button.reset:hover {{ background: #2b3a50; }}
  canvas {{ display: block; width: 100%; height: auto; background: #2d3b45; cursor: crosshair; }}
  .bar {{
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 8px;
    padding: 9px;
    background: #0f1620;
    border-top: 1px solid #1e293b;
  }}
  .ubtn {{
    position: relative;
    background: #152232;
    border: 1.5px solid #254163;
    border-radius: 8px;
    padding: 7px;
    color: #fff;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 3px;
    overflow: hidden;
    transition: all 0.1s;
  }}
  .ubtn:hover {{ background: #1c334e; border-color: #3b82f6; }}
  .ubtn.disabled {{ opacity: 0.4; cursor: not-allowed; border-color: #1a2a3a; }}
  .utop {{ width: 100%; display: flex; justify-content: space-between; font-size: 11px; color: #94a3b8; }}
  .uname {{ font-size: 13px; font-weight: 700; color: #93C5FD; }}
  .ucost {{ font-size: 13px; font-weight: 700; color: #60A5FA; }}
  .cd {{
    position: absolute; inset: 0; background: rgba(10,18,30,0.78);
    display: none; align-items: center; justify-content: center;
    font-weight: 800; font-size: 14px; color: #60A5FA;
  }}
</style>
</head>
<body>
<div class="wrap">
  <div class="hud">
    <div class="hud-left">
      <div class="money">TÀI NGUYÊN: $<span id="money">150</span> (+${income_per_sec}/s)</div>
      <div class="pop">QUÂN SỐ BLUE: <span id="pop">0</span> / {max_pop}</div>
      <div class="enemy-cnt">ĐỊCH TRÊN SÂN: <span id="enemyCount">0</span> / {max_enemies}</div>
      <div class="kills">ĐÃ DIỆT ĐỊCH: <span id="kills">0</span></div>
    </div>
    <button class="reset" onclick="resetGame()">Chơi lại</button>
  </div>
  <canvas id="c" width="960" height="490"></canvas>
  <div class="bar" id="bar"></div>
</div>

<script>
const UNIT_DEFS = {unit_json};
const MAX_POP = {max_pop};
const INCOME_PER_SEC = {income_per_sec};
const ENEMY_SPAWN_INTERVAL = {enemy_spawn_interval};
const MAX_ENEMIES = {max_enemies};

const canvas = document.getElementById("c");
const ctx = canvas.getContext("2d");

let money = 150, kills = 0, incomeTimer = 0, enemyTimer = 0;
let units = [], enemies = [], bullets = [], explosions = [];
let cooldowns = {{}}, dragBox = null;

const bar = document.getElementById("bar");
UNIT_DEFS.forEach(def => {{
  cooldowns[def.id] = 0;
  const btn = document.createElement("button");
  btn.className = "ubtn";
  btn.id = "btn_" + def.id;
  btn.innerHTML = `
    <div class="utop"><span>[${{def.key}}]</span><span>${{def.cd}}s</span></div>
    <div class="uname">${{def.name}}</div>
    <div class="ucost">$${{def.cost}}</div>
    <div class="cd" id="cd_${{def.id}}"></div>
  `;
  btn.onclick = () => buyUnit(def.id);
  bar.appendChild(btn);
}});

function buyUnit(id) {{
  const def = UNIT_DEFS.find(u => u.id === id);
  if (!def || cooldowns[id] > 0 || money < def.cost || units.length >= MAX_POP) return;
  money -= def.cost;
  cooldowns[id] = def.cd;
  units.push({{
    ...def, maxHp: def.hp,
    x: 105 + (Math.random() - 0.5) * 60,
    y: canvas.height / 2 + (Math.random() - 0.5) * 90,
    angle: 0, selected: false, targetX: null, targetY: null, fireCd: 0, idleTime: 0
  }});
}}

function spawnEnemy(type = "Bo_Binh") {{
  if (enemies.length >= MAX_ENEMIES) return;
  const isTank = type === "Xe_Tang";
  const isArtillery = type === "MLRS";
  const isRpg = type === "RPG";

  enemies.push({{
    id: type,
    x: canvas.width - 65 - Math.random() * 55,
    y: 65 + Math.random() * (canvas.height - 130),
    angle: Math.PI,
    hp: isTank ? 320 : (isArtillery ? 130 : (isRpg ? 80 : 85)),
    maxHp: isTank ? 320 : (isArtillery ? 130 : (isRpg ? 80 : 85)),
    spd: isTank ? 0.9 : (isArtillery ? 0.95 : 1.45),
    rng: isArtillery ? 310 : (isTank ? 180 : (isRpg ? 160 : 125)),
    dmg: isTank ? 45 : (isArtillery ? 30 : (isRpg ? 35 : 12)),
    rate: isTank ? 2.3 : (isArtillery ? 4.2 : (isRpg ? 2.5 : 0.95)),
    r: isTank ? 17 : (isArtillery ? 15 : 11),
    fireCd: 0.4 + Math.random() * 0.6
  }});
}}

function spawnEnemyWave() {{
  const available = MAX_ENEMIES - enemies.length;
  if (available <= 0) return;

  // Sinh theo cụm 2-4 quân mỗi đợt để tạo sức ép rõ rệt
  const desiredBatch = 2 + Math.floor(Math.random() * 3);
  const batchSize = Math.min(available, desiredBatch);

  for (let i = 0; i < batchSize; i++) {{
    const roll = Math.random();
    if (roll < 0.45) {{
      spawnEnemy("Bo_Binh");
    }} else if (roll < 0.72) {{
      spawnEnemy("RPG");
    }} else if (roll < 0.90) {{
      spawnEnemy("Xe_Tang");
    }} else {{
      spawnEnemy("MLRS");
    }}
  }}
}}

function resetGame() {{
  money = 150; kills = 0; incomeTimer = 0; enemyTimer = 0;
  units = []; enemies = []; bullets = []; explosions = []; dragBox = null;
  UNIT_DEFS.forEach(d => cooldowns[d.id] = 0);

  for (let i = 0; i < 2; i++) {{
    const def = UNIT_DEFS[0];
    units.push({{ ...def, maxHp: def.hp, x: 110, y: canvas.height/2 - 20 + i*40, angle: 0, selected: false, targetX: null, targetY: null, fireCd: 0, idleTime: 0 }});
  }}

  // Khởi đầu có sẵn một đội hình địch dàn trận để giao tranh ngay
  spawnEnemy("Bo_Binh");
  spawnEnemy("Bo_Binh");
  spawnEnemy("RPG");
  spawnEnemy("Xe_Tang");
}}

window.addEventListener("keydown", e => {{
  const def = UNIT_DEFS.find(u => u.key === e.key);
  if (def) buyUnit(def.id);
}});

canvas.addEventListener("contextmenu", e => e.preventDefault());
canvas.addEventListener("mousedown", e => {{
  const rect = canvas.getBoundingClientRect();
  const scaleX = canvas.width / rect.width;
  const scaleY = canvas.height / rect.height;
  const mx = (e.clientX - rect.left) * scaleX;
  const my = (e.clientY - rect.top) * scaleY;
  if (e.button === 2) {{ issueMove(mx, my); return; }}
  if (e.button === 0) dragBox = {{ startX: mx, startY: my, curX: mx, curY: my }};
}});
canvas.addEventListener("mousemove", e => {{
  if (!dragBox) return;
  const rect = canvas.getBoundingClientRect();
  const scaleX = canvas.width / rect.width;
  const scaleY = canvas.height / rect.height;
  dragBox.curX = (e.clientX - rect.left) * scaleX;
  dragBox.curY = (e.clientY - rect.top) * scaleY;
}});
canvas.addEventListener("mouseup", e => {{
  if (!dragBox || e.button !== 0) return;
  const x1 = Math.min(dragBox.startX, dragBox.curX), y1 = Math.min(dragBox.startY, dragBox.curY);
  const x2 = Math.max(dragBox.startX, dragBox.curX), y2 = Math.max(dragBox.startY, dragBox.curY);
  if (Math.hypot(x2 - x1, y2 - y1) > 8) {{
    if (!e.shiftKey) units.forEach(u => u.selected = false);
    units.forEach(u => {{ if (u.x >= x1 && u.x <= x2 && u.y >= y1 && u.y <= y2) u.selected = true; }});
  }} else {{
    const clicked = [...units].reverse().find(u => Math.hypot(u.x - x1, u.y - y1) <= u.r + 6);
    if (clicked) {{
      if (!e.shiftKey) units.forEach(u => u.selected = false);
      clicked.selected = true;
    }} else if (units.some(u => u.selected)) {{
      issueMove(x1, y1);
    }} else {{
      units.forEach(u => u.selected = false);
    }}
  }}
  dragBox = null;
}});

function issueMove(tx, ty) {{
  const sel = units.filter(u => u.selected);
  sel.forEach((u, i) => {{
    const ang = i * 1.1, rad = Math.min(28, sel.length * 4);
    u.targetX = tx + Math.cos(ang) * rad;
    u.targetY = ty + Math.sin(ang) * rad;
  }});
}}

function dist(a, b) {{ return Math.hypot(a.x - b.x, a.y - b.y); }}

function update(dt) {{
  incomeTimer += dt;
  if (incomeTimer >= 1) {{ incomeTimer -= 1; money += INCOME_PER_SEC; }}

  enemyTimer += dt;
  if (enemyTimer >= ENEMY_SPAWN_INTERVAL) {{
    enemyTimer = 0;
    spawnEnemyWave();
  }}

  for (const k in cooldowns) if (cooldowns[k] > 0) cooldowns[k] = Math.max(0, cooldowns[k] - dt);

  units.forEach(u => {{
    if (u.fireCd > 0) u.fireCd -= dt;
    if (u.targetX !== null) {{
      const dx = u.targetX - u.x, dy = u.targetY - u.y, d = Math.hypot(dx, dy);
      if (d > 4) {{
        u.angle = Math.atan2(dy, dx);
        u.x += Math.cos(u.angle) * u.spd;
        u.y += Math.sin(u.angle) * u.spd;
        u.idleTime = 0;
      }} else {{ u.targetX = null; u.targetY = null; }}
    }} else {{
      u.idleTime += dt;
      if (u.rng > 0 && enemies.length > 0) {{
        let nearest = null, bestD = Infinity;
        for (const en of enemies) {{ const d = dist(u, en); if (d < bestD) {{ bestD = d; nearest = en; }} }}
        if (nearest && bestD <= u.rng && !(u.id === "MLRS" && bestD < 110)) {{
          u.angle = Math.atan2(nearest.y - u.y, nearest.x - u.x);
          if (u.fireCd <= 0) {{
            u.fireCd = u.rate; u.idleTime = 0;
            if (u.id === "MLRS") {{
              for (let i = 0; i < 4; i++) {{
                const jx = nearest.x + (Math.random() - 0.5) * 55;
                const jy = nearest.y + (Math.random() - 0.5) * 55;
                bullets.push({{ team: "player", ownerId: u.id, x: u.x, y: u.y, angle: Math.atan2(jy - u.y, jx - u.x), dmg: u.dmg, speed: 6.5, splash: 42, targetX: jx, targetY: jy, life: 65 }});
              }}
            }} else {{
              bullets.push({{ team: "player", ownerId: u.id, x: u.x, y: u.y, angle: u.angle, dmg: u.dmg, speed: 9.5, splash: u.id === "RPG" ? 28 : 0, targetX: null, targetY: null, life: 65 }});
            }}
          }}
        }}
      }}
    }}
  }});

  enemies.forEach(en => {{
    if (en.fireCd > 0) en.fireCd -= dt;
    let nearest = null, bestD = Infinity;
    for (const u of units) {{ const d = dist(en, u); if (d < bestD) {{ bestD = d; nearest = u; }} }}
    if (nearest && bestD <= en.rng) {{
      en.angle = Math.atan2(nearest.y - en.y, nearest.x - en.x);
      if (en.fireCd <= 0) {{
        en.fireCd = en.rate;
        bullets.push({{ team: "enemy", ownerId: en.id, x: en.x, y: en.y, angle: en.angle, dmg: en.dmg, speed: 7.5, splash: en.id === "MLRS" ? 30 : 0, targetX: null, targetY: null, life: 65 }});
      }}
    }} else {{
      const gx = nearest ? nearest.x : canvas.width / 2, gy = nearest ? nearest.y : canvas.height / 2;
      en.angle = Math.atan2(gy - en.y, gx - en.x);
      en.x += Math.cos(en.angle) * en.spd;
      en.y += Math.sin(en.angle) * en.spd;
    }}
  }});

  for (let i = bullets.length - 1; i >= 0; i--) {{
    const b = bullets[i];
    b.life--;
    b.x += Math.cos(b.angle) * b.speed;
    b.y += Math.sin(b.angle) * b.speed;

    let hit = (b.targetX !== null && Math.hypot(b.x - b.targetX, b.y - b.targetY) < 10);
    if (!hit) {{
      const pool = b.team === "player" ? enemies : units;
      hit = pool.some(t => Math.hypot(b.x - t.x, b.y - t.y) <= t.r + 4);
    }}

    if (hit) {{
      if (b.splash > 0) explosions.push({{ x: b.x, y: b.y, r: b.splash, alpha: 0.85 }});
      if (b.team === "player") {{
        enemies.forEach(en => {{
          if (Math.hypot(en.x - b.x, en.y - b.y) <= (b.splash || en.r + 8)) {{
            en.hp -= (b.ownerId === "RPG" && en.id === "Xe_Tang") ? b.dmg * 4 : b.dmg;
          }}
        }});
      }} else {{
        units.forEach(u => {{
          if (Math.hypot(u.x - b.x, u.y - b.y) <= u.r + 8) {{
            u.hp -= (u.id === "Xe_Tang" && b.ownerId === "Bo_Binh") ? 1 : b.dmg;
          }}
        }});
      }}
      bullets.splice(i, 1);
      continue;
    }}
    if (b.life <= 0 || b.x < 0 || b.x > canvas.width || b.y < 0 || b.y > canvas.height) bullets.splice(i, 1);
  }}

  units = units.filter(u => u.hp > 0);
  enemies = enemies.filter(en => {{
    if (en.hp <= 0) {{ kills++; money += en.id === "Xe_Tang" ? 40 : 15; return false; }}
    return true;
  }});
  explosions = explosions.filter(ex => {{ ex.alpha -= dt * 2.5; return ex.alpha > 0; }});

  document.getElementById("money").textContent = money;
  document.getElementById("pop").textContent = units.length;
  document.getElementById("enemyCount").textContent = enemies.length;
  document.getElementById("kills").textContent = kills;

  UNIT_DEFS.forEach(def => {{
    const btn = document.getElementById("btn_" + def.id);
    const cdEl = document.getElementById("cd_" + def.id);
    const cd = cooldowns[def.id];
    cdEl.style.display = cd > 0 ? "flex" : "none";
    if (cd > 0) cdEl.textContent = cd.toFixed(1) + "s";
    btn.classList.toggle("disabled", money < def.cost || units.length >= MAX_POP || cd > 0);
  }});
}}

function drawUnit(u, isEnemy) {{
  ctx.save();
  ctx.translate(u.x, u.y);

  if (!isEnemy && u.id === "Ban_Tia" && u.idleTime > 2) ctx.globalAlpha = 0.35;

  if (!isEnemy && u.selected) {{
    ctx.beginPath(); ctx.arc(0, 0, u.r + 6, 0, Math.PI * 2);
    ctx.strokeStyle = "#38BDF8"; ctx.lineWidth = 2; ctx.stroke();
  }}

  ctx.rotate(u.angle);

  if (isEnemy) {{
    ctx.fillStyle = u.id === "Xe_Tang" ? "#991B1B" : "#DC2626";
    ctx.strokeStyle = "#450A0A"; ctx.lineWidth = 2;
    if (u.id === "Xe_Tang") {{
      ctx.fillRect(-u.r, -u.r*0.85, u.r*2, u.r*1.7); ctx.strokeRect(-u.r, -u.r*0.85, u.r*2, u.r*1.7);
      ctx.fillRect(0, -3, u.r+9, 6);
      ctx.beginPath(); ctx.arc(0, 0, u.r*0.55, 0, Math.PI*2); ctx.fill(); ctx.stroke();
    }} else if (u.id === "MLRS") {{
      ctx.fillRect(-u.r, -u.r*0.75, u.r*2, u.r*1.5); ctx.strokeRect(-u.r, -u.r*0.75, u.r*2, u.r*1.5);
      ctx.fillStyle = "#7F1D1D"; ctx.fillRect(-u.r+3, -u.r*0.55, u.r*1.1, u.r*1.1);
    }} else {{
      ctx.beginPath(); ctx.arc(0, 0, u.r, 0, Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#22272c"; ctx.fillRect(0, -2, u.id === "RPG" ? u.r+10 : u.r+6, 4);
    }}
  }} else {{
    ctx.fillStyle = u.color;
    ctx.strokeStyle = "#0F172A";
    ctx.lineWidth = 2;

    if (u.id === "Bo_Binh") {{
      ctx.beginPath(); ctx.arc(-3, 0, u.r - 2, 0, Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = u.accent;
      ctx.beginPath(); ctx.arc(1, 0, u.r - 2, 0, Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#1E293B"; ctx.fillRect(4, -1.5, u.r + 5, 3);
    }}
    else if (u.id === "UAV") {{
      ctx.lineWidth = 2.5;
      ctx.strokeStyle = u.accent;
      ctx.beginPath();
      ctx.moveTo(-u.r, -u.r); ctx.lineTo(u.r, u.r);
      ctx.moveTo(u.r, -u.r); ctx.lineTo(-u.r, u.r);
      ctx.stroke();
      ctx.strokeStyle = "rgba(147, 197, 253, 0.4)";
      [-u.r, u.r].forEach(cx => {{
        [-u.r, u.r].forEach(cy => {{
          ctx.beginPath(); ctx.arc(cx, cy, 5, 0, Math.PI * 2); ctx.stroke();
        }});
      }});
      ctx.fillStyle = u.color;
      ctx.beginPath(); ctx.arc(0, 0, 5, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#00E5FF";
      ctx.beginPath(); ctx.arc(3, 0, 2, 0, Math.PI * 2); ctx.fill();
    }}
    else if (u.id === "RPG") {{
      ctx.beginPath(); ctx.arc(-2, 0, u.r - 1, 0, Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#1E3A8A";
      ctx.fillRect(-2, 2.5, u.r + 4, 4);
      ctx.strokeRect(-2, 2.5, u.r + 4, 4);
      ctx.fillStyle = u.accent;
      ctx.beginPath();
      ctx.moveTo(u.r + 2, 1); ctx.lineTo(u.r + 8, 4.5); ctx.lineTo(u.r + 2, 8); ctx.closePath();
      ctx.fill(); ctx.stroke();
    }}
    else if (u.id === "Ban_Tia") {{
      ctx.strokeStyle = "#1E293B";
      ctx.fillStyle = "#1D4ED8";
      ctx.beginPath(); ctx.arc(-2, 0, u.r - 1, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#0F172A";
      ctx.fillRect(0, -1.5, u.r + 14, 3);
      ctx.fillStyle = u.accent;
      ctx.fillRect(4, -3.5, 6, 2.5);
    }}
    else if (u.id === "Xe_Tang") {{
      ctx.fillStyle = "#0F172A";
      ctx.fillRect(-u.r, -u.r*0.85, u.r*2, 4);
      ctx.fillRect(-u.r, u.r*0.85 - 4, u.r*2, 4);
      ctx.fillStyle = u.color;
      ctx.fillRect(-u.r + 2, -u.r*0.7, u.r*2 - 4, u.r*1.4);
      ctx.strokeRect(-u.r + 2, -u.r*0.7, u.r*2 - 4, u.r*1.4);
      ctx.fillStyle = u.accent;
      ctx.beginPath(); ctx.arc(0, 0, u.r*0.55, 0, Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#1E3A8A";
      ctx.fillRect(0, -3.5, u.r + 11, 7);
      ctx.strokeRect(0, -3.5, u.r + 11, 7);
    }}
    else if (u.id === "MLRS") {{
      ctx.fillStyle = "#0F172A";
      ctx.fillRect(-u.r, -u.r*0.75, u.r*2, u.r*1.5);
      ctx.strokeRect(-u.r, -u.r*0.75, u.r*2, u.r*1.5);
      ctx.fillStyle = u.accent;
      ctx.fillRect(u.r - 8, -u.r*0.6, 7, u.r*1.2);
      ctx.strokeRect(u.r - 8, -u.r*0.6, 7, u.r*1.2);
      ctx.fillStyle = u.color;
      ctx.fillRect(-u.r + 3, -u.r*0.55, u.r*1.2, u.r*1.1);
      ctx.strokeRect(-u.r + 3, -u.r*0.55, u.r*1.2, u.r*1.1);
      ctx.fillStyle = "#0F172A";
      for (let ox = -u.r + 5; ox <= -u.r + 14; ox += 4) {{
        for (let oy = -u.r * 0.35; oy <= u.r * 0.35; oy += 5) {{
          ctx.beginPath(); ctx.arc(ox, oy, 1.2, 0, Math.PI*2); ctx.fill();
        }}
      }}
    }}
  }}

  ctx.restore();

  const w = u.r * 2.2, pct = Math.max(0, u.hp / u.maxHp);
  ctx.fillStyle = "rgba(0,0,0,0.6)"; ctx.fillRect(u.x - w/2, u.y - u.r - 10, w, 4);
  ctx.fillStyle = isEnemy ? "#EF4444" : "#38BDF8"; ctx.fillRect(u.x - w/2, u.y - u.r - 10, w * pct, 4);
}}

function render() {{
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.strokeStyle = "rgba(255,255,255,0.08)"; ctx.setLineDash([8, 8]);
  ctx.beginPath(); ctx.moveTo(canvas.width/2, 0); ctx.lineTo(canvas.width/2, canvas.height); ctx.stroke();
  ctx.setLineDash([]);

  units.forEach(u => {{
    if (u.selected && u.targetX !== null) {{
      ctx.beginPath(); ctx.arc(u.targetX, u.targetY, 4, 0, Math.PI*2);
      ctx.fillStyle = "#60A5FA"; ctx.fill();
    }}
  }});

  units.forEach(u => drawUnit(u, false));
  enemies.forEach(en => drawUnit(en, true));

  bullets.forEach(b => {{
    ctx.beginPath(); ctx.arc(b.x, b.y, b.splash > 0 ? 4.5 : 3, 0, Math.PI*2);
    ctx.fillStyle = b.team === "player" ? "#60A5FA" : "#F87171"; ctx.fill();
  }});

  explosions.forEach(ex => {{
    ctx.beginPath(); ctx.arc(ex.x, ex.y, ex.r, 0, Math.PI*2);
    ctx.fillStyle = `rgba(56, 189, 248, ${{ex.alpha * 0.4}})`; ctx.fill();
    ctx.strokeStyle = `rgba(147, 197, 253, ${{ex.alpha}})`; ctx.lineWidth = 2; ctx.stroke();
  }});

  if (dragBox) {{
    const x = Math.min(dragBox.startX, dragBox.curX), y = Math.min(dragBox.startY, dragBox.curY);
    const w = Math.abs(dragBox.curX - dragBox.startX), h = Math.abs(dragBox.curY - dragBox.startY);
    ctx.fillStyle = "rgba(56, 189, 248, 0.15)"; ctx.strokeStyle = "#38BDF8"; ctx.lineWidth = 1.5;
    ctx.fillRect(x, y, w, h); ctx.strokeRect(x, y, w, h);
  }}
}}

let last = performance.now();
function loop(now) {{
  const dt = Math.min(0.05, (now - last) / 1000);
  last = now;
  update(dt); render();
  requestAnimationFrame(loop);
}}
resetGame();
requestAnimationFrame(loop);
</script>
</body>
</html>
"""

components.html(html_game, height=620, scrolling=False)
