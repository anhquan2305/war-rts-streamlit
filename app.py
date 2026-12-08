import json
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Chiến Tranh Hiện Đại RTS",
    page_icon="⚔️",
    layout="wide",
)

UNIT_CONFIG = [
    {"key": "1", "id": "Bo_Binh", "name": "Bộ Binh", "cost": 50, "cd": 1.0, "hp": 100, "spd": 1.8, "rng": 125, "dmg": 15, "rate": 0.6, "r": 11, "color": "#4e79a7"},
    {"key": "2", "id": "UAV", "name": "UAV Trinh Sát", "cost": 70, "cd": 1.5, "hp": 50, "spd": 3.4, "rng": 0, "dmg": 0, "rate": 99, "r": 10, "color": "#76b7b2"},
    {"key": "3", "id": "RPG", "name": "Chống Tăng", "cost": 80, "cd": 2.0, "hp": 85, "spd": 1.5, "rng": 165, "dmg": 25, "rate": 2.4, "r": 11, "color": "#e15759"},
    {"key": "4", "id": "Ban_Tia", "name": "Bắn Tỉa", "cost": 100, "cd": 2.5, "hp": 60, "spd": 1.6, "rng": 250, "dmg": 75, "rate": 2.8, "r": 11, "color": "#59a14f"},
    {"key": "5", "id": "Xe_Tang", "name": "Xe Tăng", "cost": 200, "cd": 4.0, "hp": 400, "spd": 1.1, "rng": 190, "dmg": 60, "rate": 2.1, "r": 18, "color": "#3b6e4c"},
    {"key": "6", "id": "MLRS", "name": "Pháo MLRS", "cost": 250, "cd": 5.0, "hp": 140, "spd": 1.0, "rng": 340, "dmg": 35, "rate": 4.5, "r": 16, "color": "#8c6d1f"},
]

if "matches" not in st.session_state:
    st.session_state.matches = []

with st.sidebar:
    st.title("🎖️ Chỉ Huy RTS")
    st.caption("6 binh chủng: Bộ Binh, UAV, RPG, Bắn Tỉa, Xe Tăng, MLRS.")
    max_pop = st.slider("Giới hạn quân số", min_value=10, max_value=40, value=20, step=5)
    income_per_sec = st.slider("Tiền cộng mỗi giây ($)", min_value=5, max_value=30, value=10, step=5)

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

st.markdown("### ⚔️ Chiến Tranh Hiện Đại — Real-Time Strategy")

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
    background: #1c2228;
    border: 2px solid #2e3740;
    border-radius: 10px;
    overflow: hidden;
  }}
  .hud {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 9px 14px;
    background: #161b20;
    border-bottom: 1px solid #2c353f;
    font-weight: 700;
    font-size: 14px;
  }}
  .hud-left {{ display: flex; gap: 18px; }}
  .money {{ color: #5ce68a; }}
  .pop {{ color: #7cc4ff; }}
  .kills {{ color: #ffd166; }}
  button.reset {{
    background: #2b343e;
    color: #fff;
    border: 1px solid #44515f;
    padding: 4px 10px;
    border-radius: 6px;
    cursor: pointer;
    font-weight: 600;
  }}
  button.reset:hover {{ background: #384552; }}
  canvas {{ display: block; width: 100%; height: auto; background: #6c8a4b; cursor: crosshair; }}
  .bar {{
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 8px;
    padding: 9px;
    background: #161b20;
    border-top: 1px solid #2c353f;
  }}
  .ubtn {{
    position: relative;
    background: #232b33;
    border: 1.5px solid #3a4654;
    border-radius: 8px;
    padding: 7px;
    color: #fff;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 3px;
    overflow: hidden;
  }}
  .ubtn.disabled {{ opacity: 0.45; cursor: not-allowed; }}
  .utop {{ width: 100%; display: flex; justify-content: space-between; font-size: 11px; color: #9fb0c2; }}
  .uname {{ font-size: 13px; font-weight: 700; }}
  .ucost {{ font-size: 13px; font-weight: 700; color: #5ce68a; }}
  .cd {{
    position: absolute; inset: 0; background: rgba(10,14,18,0.72);
    display: none; align-items: center; justify-content: center;
    font-weight: 800; font-size: 14px; color: #ffd166;
  }}
</style>
</head>
<body>
<div class="wrap">
  <div class="hud">
    <div class="hud-left">
      <div class="money">TIỀN: $<span id="money">150</span> (+${income_per_sec}/s)</div>
      <div class="pop">QUÂN SỐ: <span id="pop">0</span> / {max_pop}</div>
      <div class="kills">ĐÃ HẠ: <span id="kills">0</span></div>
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
  const isTank = type === "Xe_Tang";
  enemies.push({{
    id: type,
    x: canvas.width - 85 + (Math.random() - 0.5) * 40,
    y: canvas.height / 2 + (Math.random() - 0.5) * 150,
    angle: Math.PI,
    hp: isTank ? 320 : 85, maxHp: isTank ? 320 : 85,
    spd: isTank ? 0.85 : 1.35, rng: isTank ? 175 : 120,
    dmg: isTank ? 45 : 12, rate: isTank ? 2.4 : 0.9,
    r: isTank ? 17 : 11, fireCd: 0
  }});
}}

function resetGame() {{
  money = 150; kills = 0; incomeTimer = 0; enemyTimer = 0;
  units = []; enemies = []; bullets = []; explosions = []; dragBox = null;
  UNIT_DEFS.forEach(d => cooldowns[d.id] = 0);
  for (let i = 0; i < 2; i++) {{
    const def = UNIT_DEFS[0];
    units.push({{ ...def, maxHp: def.hp, x: 110, y: canvas.height/2 - 20 + i*40, angle: 0, selected: false, targetX: null, targetY: null, fireCd: 0, idleTime: 0 }});
    spawnEnemy("Bo_Binh");
  }}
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
  if (enemyTimer >= 7 && enemies.length < 10) {{
    enemyTimer = 0;
    spawnEnemy(Math.random() < 0.25 ? "Xe_Tang" : "Bo_Binh");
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
        bullets.push({{ team: "enemy", ownerId: en.id, x: en.x, y: en.y, angle: en.angle, dmg: en.dmg, speed: 7.5, splash: 0, targetX: null, targetY: null, life: 65 }});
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
    ctx.beginPath(); ctx.arc(0, 0, u.r + 5, 0, Math.PI * 2);
    ctx.strokeStyle = "#5ce68a"; ctx.lineWidth = 2; ctx.stroke();
  }}
  ctx.rotate(u.angle);
  ctx.fillStyle = isEnemy ? (u.id === "Xe_Tang" ? "#9e2a2b" : "#d64545") : u.color;
  ctx.strokeStyle = "#14181c"; ctx.lineWidth = 2;

  if (u.id === "Xe_Tang") {{
    ctx.fillRect(-u.r, -u.r*0.85, u.r*2, u.r*1.7); ctx.strokeRect(-u.r, -u.r*0.85, u.r*2, u.r*1.7);
    ctx.fillRect(0, -3, u.r+9, 6);
    ctx.beginPath(); ctx.arc(0, 0, u.r*0.55, 0, Math.PI*2); ctx.fill(); ctx.stroke();
  }} else if (u.id === "MLRS") {{
    ctx.fillRect(-u.r, -u.r*0.75, u.r*2, u.r*1.5); ctx.strokeRect(-u.r, -u.r*0.75, u.r*2, u.r*1.5);
    ctx.fillStyle = "#2b3036"; ctx.fillRect(-u.r+3, -u.r*0.55, u.r*1.1, u.r*1.1);
  }} else if (u.id === "UAV") {{
    ctx.beginPath(); ctx.moveTo(-u.r, -u.r); ctx.lineTo(u.r, u.r); ctx.moveTo(u.r, -u.r); ctx.lineTo(-u.r, u.r); ctx.stroke();
    ctx.beginPath(); ctx.arc(0, 0, 6, 0, Math.PI*2); ctx.fill();
  }} else {{
    ctx.beginPath(); ctx.arc(0, 0, u.r, 0, Math.PI*2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = "#22272c"; ctx.fillRect(0, -2, u.id === "Ban_Tia" ? u.r+12 : u.r+6, 4);
  }}
  ctx.restore();

  const w = u.r * 2.2, pct = Math.max(0, u.hp / u.maxHp);
  ctx.fillStyle = "rgba(0,0,0,0.6)"; ctx.fillRect(u.x - w/2, u.y - u.r - 10, w, 4);
  ctx.fillStyle = isEnemy ? "#ff6b6b" : "#5ce68a"; ctx.fillRect(u.x - w/2, u.y - u.r - 10, w * pct, 4);
}}

function render() {{
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.strokeStyle = "rgba(255,255,255,0.12)"; ctx.setLineDash([8, 8]);
  ctx.beginPath(); ctx.moveTo(canvas.width/2, 0); ctx.lineTo(canvas.width/2, canvas.height); ctx.stroke();
  ctx.setLineDash([]);

  units.forEach(u => {{
    if (u.selected && u.targetX !== null) {{
      ctx.beginPath(); ctx.arc(u.targetX, u.targetY, 4, 0, Math.PI*2);
      ctx.fillStyle = "#ffd166"; ctx.fill();
    }}
  }});
  units.forEach(u => drawUnit(u, false));
  enemies.forEach(en => drawUnit(en, true));

  bullets.forEach(b => {{
    ctx.beginPath(); ctx.arc(b.x, b.y, b.splash > 0 ? 4.5 : 3, 0, Math.PI*2);
    ctx.fillStyle = b.team === "player" ? "#ffe66d" : "#ff9f1c"; ctx.fill();
  }});
  explosions.forEach(ex => {{
    ctx.beginPath(); ctx.arc(ex.x, ex.y, ex.r, 0, Math.PI*2);
    ctx.fillStyle = `rgba(255, 130, 50, ${{ex.alpha * 0.45}})`; ctx.fill();
    ctx.strokeStyle = `rgba(255, 210, 90, ${{ex.alpha}})`; ctx.lineWidth = 2; ctx.stroke();
  }});
  if (dragBox) {{
    const x = Math.min(dragBox.startX, dragBox.curX), y = Math.min(dragBox.startY, dragBox.curY);
    const w = Math.abs(dragBox.curX - dragBox.startX), h = Math.abs(dragBox.curY - dragBox.startY);
    ctx.fillStyle = "rgba(92, 230, 138, 0.16)"; ctx.strokeStyle = "#5ce68a"; ctx.lineWidth = 1.5;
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
