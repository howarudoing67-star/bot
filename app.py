
import os
import random
import threading
import time
from flask import Flask, jsonify, render_template_string

app = Flask(__name__)

game = {
    "running": True,
    "health": 100,
    "kills": 0,
    "opponents": 20,
    "wins": 0,
    "phase": "Landing",
    "strategy": "Choosing landing spot",
    "storm": 100,
    "loot": 0,
    "alive": True
}

lock = threading.Lock()

def ai_loop():
    while True:
        time.sleep(2)
        with lock:
            if not game["running"]:
                continue

            if not game["alive"]:
                game["phase"] = "Match ended"
                continue

            game["storm"] = max(0, game["storm"] - 1)

            choices = [
                "Searching for weapons",
                "Moving toward safe zone",
                "Looking for opponents",
                "Collecting loot",
                "Taking cover",
                "Engaging an opponent",
                "Healing"
            ]

            game["strategy"] = random.choice(choices)

            if game["loot"] < 5 and random.random() < 0.6:
                game["loot"] += 1

            if random.random() < 0.25 and game["opponents"] > 0:
                game["kills"] += 1
                game["opponents"] -= 1

            if random.random() < 0.15:
                game["health"] = max(0, game["health"] - random.randint(2, 12))

            if game["health"] < 35 and random.random() < 0.5:
                game["health"] = min(100, game["health"] + 20)
                game["strategy"] = "Using a healing item"

            if game["health"] <= 0:
                game["alive"] = False
                game["phase"] = "Eliminated"

            elif game["opponents"] == 0:
                game["alive"] = False
                game["phase"] = "Victory Royale!"
                game["wins"] += 1

threading.Thread(target=ai_loop, daemon=True).start()

PAGE = """
<!DOCTYPE html>
<html>
<head>
<title>Battle Royale AI</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body {background:#101522;color:white;font-family:Arial;text-align:center;padding:25px}
h1 {color:#a78bfa}
.grid {display:grid;grid-template-columns:repeat(2,1fr);gap:12px;max-width:650px;margin:25px auto}
.card {background:#202b40;padding:22px;border-radius:12px}
.value {font-size:32px;font-weight:bold;margin-top:10px}
.strategy {background:#202b40;padding:20px;border-radius:12px;max-width:610px;margin:auto}
button {padding:12px 24px;background:#8b5cf6;color:white;border:0;border-radius:8px;font-size:16px}
</style>
</head>
<body>
<h1>⚔️ Battle Royale AI</h1>
<p>AI simulation dashboard</p>
<div class="grid">
<div class="card">❤️ Health<div class="value" id="health">100</div></div>
<div class="card">💀 Kills<div class="value" id="kills">0</div></div>
<div class="card">👥 Opponents<div class="value" id="opponents">20</div></div>
<div class="card">🎒 Loot<div class="value" id="loot">0</div></div>
<div class="card">🌪️ Storm<div class="value" id="storm">100</div></div>
<div class="card">🏆 Wins<div class="value" id="wins">0</div></div>
</div>
<div class="strategy">
<h2 id="phase">Landing</h2>
<p>AI decision: <strong id="strategy">Starting...</strong></p>
<button onclick="restart()">Restart simulation</button>
</div>
<script>
async function update() {
 try {
  const r = await fetch('/api/state');
  const g = await r.json();
  for (const key of ['health','kills','opponents','loot','storm','wins'])
   document.getElementById(key).textContent = g[key];
  document.getElementById('phase').textContent = g.phase;
  document.getElementById('strategy').textContent = g.strategy;
 } catch(e) {}
}
async function restart() {
 await fetch('/api/restart',{method:'POST'});
 update();
}
setInterval(update,1500);
update();
</script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(PAGE)

@app.route("/api/state")
def state():
    with lock:
        return jsonify(game.copy())

@app.route("/api/restart", methods=["POST"])
def restart():
    with lock:
        game.update({
            "running": True, "health": 100, "kills": 0,
            "opponents": 20, "phase": "Landing",
            "strategy": "Choosing landing spot", "storm": 100,
            "loot": 0, "alive": True
        })
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))

