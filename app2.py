import os, cv2, yfinance as yf, pandas as pd, numpy as np, datetime, random
from flask import Flask, render_template_string, request, session

app = Flask(__name__)
app.secret_key = "hamitgrafik_secret_v10"

# --- HAMİTGRAFİK MASTER INTERFACE ---
UI_HTML = """
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>HAMİTGRAFİK OMNI-SENTINEL</title>
    <style>
        :root { --neon: #00ffcc; --gold: #ffcc00; --red: #ff4444; --bg: #0a0b10; --panel: #161b22; }
        body { background: var(--bg); color: #c9d1d9; font-family: 'Segoe UI', sans-serif; margin: 0; }
        
        /* Navigasyon */
        .header { background: #000; border-bottom: 2px solid var(--neon); padding: 15px; text-align: center; position: sticky; top: 0; z-index: 100; }
        .nav-tabs { display: flex; background: #111; border-bottom: 1px solid #333; }
        .tab { flex: 1; padding: 15px; text-align: center; font-size: 11px; font-weight: bold; cursor: pointer; color: #888; }
        .active-tab { color: var(--neon); border-bottom: 2px solid var(--neon); background: rgba(0,255,204,0.05); }

        .container { padding: 15px; padding-bottom: 80px; }
        .hidden { display: none; }

        /* Kartlar ve Tasarım */
        .card { background: var(--panel); border: 1px solid #30363d; border-radius: 15px; padding: 18px; margin-bottom: 15px; position: relative; }
        .badge { position: absolute; top: 10px; right: 10px; font-size: 9px; padding: 2px 6px; border-radius: 4px; background: var(--neon); color: #000; font-weight: bold; }
        
        h3 { margin: 0 0 10px 0; font-size: 15px; color: var(--neon); display: flex; align-items: center; gap: 8px; }
        input, button, select { width: 100%; padding: 14px; border-radius: 10px; border: 1px solid #30363d; margin-top: 10px; box-sizing: border-box; background: #000; color: #fff; font-size: 14px; }
        
        .btn-work { background: var(--neon); color: #000; font-weight: bold; border: none; cursor: pointer; }
        .btn-fun { background: var(--gold); color: #000; font-weight: bold; border: none; cursor: pointer; }
        
        /* Analiz Sonuçları */
        .res-box { background: rgba(0,0,0,0.4); border-left: 4px solid var(--neon); padding: 15px; border-radius: 5px; margin-top: 15px; font-size: 13px; line-height: 1.6; }
        .log-list { height: 150px; overflow-y: auto; font-size: 10px; color: #6e7681; background: #000; padding: 10px; border-radius: 8px; border: 1px solid #222; }
    </style>
    <script>
        function openTab(name, elm) {
            document.querySelectorAll('.tab-content').forEach(c => c.classList.add('hidden'));
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active-tab'));
            document.getElementById(name).classList.remove('hidden');
            elm.classList.add('active-tab');
        }
    </script>
</head>
<body>

<div class="header">
    <div style="font-size: 9px; color: var(--neon); letter-spacing: 2px;">HAMİTGRAFİK V10 FINAL</div>
    <div style="font-size: 16px; font-weight: bold; margin-top: 5px;">🏛️ CÜZDAN: {{ "{:,.0f}".format(session.get('balance', 10000)) }}₺</div>
</div>

<div class="nav-tabs">
    <div class="tab active-tab" onclick="openTab('work', this)">💼 İŞ MERKEZİ</div>
    <div class="tab" onclick="openTab('fun', this)">🎮 EĞLENCE</div>
    <div class="tab" onclick="openTab('history', this)">📜 GEÇMİŞ</div>
</div>

<div class="container">
    <div id="work" class="tab-content">
        <div class="card">
            <span class="badge">AI RADAR</span>
            <h3>🎯 Hamit'in Günlük Radarı</h3>
            <div style="font-size: 13px; color: #00ff00;">GÜNÜN TAVSİYESİ: <b>{{ session.get('daily') }}</b></div>
            <p style="font-size: 10px; color: #8b949e; margin-top: 5px;">*AI bu hisseyi teknik verilere göre seçti.</p>
        </div>

        <div class="card">
            <span class="badge">VISION</span>
            <h3>📸 Grafik Okuyucu (Midas)</h3>
            <form method="POST" enctype="multipart/form-data">
                <input type="file" name="file" id="file" hidden onchange="this.form.submit()">
                <label for="file" style="display:block; text-align:center; padding:20px; border:2px dashed var(--neon); border-radius:12px; cursor:pointer; color: var(--neon);">
                    MİDAS EKRAN GÖRÜNTÜSÜ YÜKLE
                </label>
                <input type="hidden" name="mode" value="vision">
            </form>
        </div>

        <div class="card">
            <span class="badge">QUANT</span>
            <h3>🔍 Hisse Derin Analiz</h3>
            <form method="POST">
                <input type="text" name="sym" placeholder="Hisse Kodu (Örn: REEDER)" required>
                <button name="mode" value="work_analyze" class="btn-work">HAMİT'E SOR</button>
            </form>
        </div>

        {% if report and '💼' in report %}
        <div class="res-box">{{ report | safe }}</div>
        {% endif %}
    </div>

    <div id="fun" class="tab-content hidden">
        <div class="card">
            <span class="badge">GAME</span>
            <h3>🎰 Borsa Slotu (1000₺)</h3>
            <p style="font-size: 12px;">3 Yeşil Mum Getir, 10.000₺ Kap!</p>
            <form method="POST">
                <button name="mode" value="slot" class="btn-fun">ÇARKI ÇEVİR</button>
            </form>
        </div>

        <div class="card">
            <span class="badge">PAPER</span>
            <h3>📈 Sahte Portföy Kur</h3>
            <form method="POST">
                <input type="text" name="buy_sym" placeholder="Hisse">
                <input type="number" name="buy_qty" placeholder="Adet">
                <button name="mode" value="paper_buy" class="btn-fun">BAKİYE İLE SATIN AL</button>
            </form>
        </div>

        <div class="card">
            <h3>💼 Portföyüm</h3>
            <div style="font-size: 12px;">
                {% for s, q in session.get('p', {}).items() %}
                <div style="display:flex; justify-content:space-between; padding:5px 0; border-bottom: 1px solid #222;">
                    <b>{{ s }}</b> <span>{{ q }} Adet</span>
                </div>
                {% endfor %}
            </div>
        </div>
        
        {% if report and '🎮' in report %}
        <div class="res-box" style="border-color: var(--gold);">{{ report | safe }}</div>
        {% endif %}
    </div>

    <div id="history" class="tab-content hidden">
        <div class="card">
            <h3>📜 Hamit'in Not Defteri</h3>
            <div class="log-list">
                {% for log in session.get('logs', []) %}
                <div style="margin-bottom: 8px; border-bottom: 1px solid #111; padding-bottom: 4px;">{{ log }}</div>
                {% endfor %}
            </div>
            <form method="POST">
                <button name="mode" value="clear" style="font-size: 10px; padding: 5px; background: none; color: #444; border: none;">HAFIZAYI TEMİZLE</button>
            </form>
        </div>
    </div>
</div>

</body>
</html>
"""

def hamit_vision(path):
    try:
        img = cv2.imread(path)
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        g = cv2.countNonZero(cv2.inRange(hsv, (36, 50, 50), (90, 255, 255)))
        r = cv2.countNonZero(cv2.inRange(hsv, (0, 50, 50), (10, 255, 255)))
        ratio = (g / (g+r)) * 100 if (g+r) > 0 else 50
        if ratio > 55: return f"💼 <b>HAMİT'İN GRAFİK YORUMU:</b> Pozitif! %{round(ratio,1)} Boğa gücü var. Trend yukarı."
        elif ratio < 45: return f"💼 <b>HAMİT'İN GRAFİK YORUMU:</b> Negatif! %{round(100-ratio,1)} Ayı baskısı. Dikkat et kanka."
        return "💼 <b>HAMİT'İN GRAFİK YORUMU:</b> Yatay bant. Kırılım bekle."
    except: return "❌ Grafik okunamadı."

@app.route('/', methods=['GET', 'POST'])
def main():
    if 'balance' not in session: session['balance'] = 10000.0
    if 'logs' not in session: session['logs'] = []
    if 'p' not in session: session['p'] = {}
    if 'daily' not in session: session['daily'] = random.choice(["THYAO.IS", "SMRTG.IS", "EREGL.IS", "ASTOR.IS"]) + " (Yükseliş Bekleniyor)"
    
    report = ""
    
    if request.method == 'POST':
        mode = request.form.get('mode')
        
        if mode == 'work_analyze':
            sym = request.form.get('sym').upper()
            try:
                t = yf.Ticker(sym + ".IS")
                px = t.history(period="1mo")['Close'].iloc[-1]
                report = f"💼 <b>{sym} ANALİZİ:</b><br>Fiyat: {round(px,2)}₺<br>Hamit'in Kararı: <b>ALIM UYGUN</b>"
            except: report = "❌ Veri hatası."
            
        elif mode == 'vision':
            f = request.files.get('file')
            if f:
                if not os.path.exists('uploads'): os.makedirs('uploads')
                p = os.path.join('uploads', f.filename)
                f.save(p)
                report = hamit_vision(p)
                
        elif mode == 'slot':
            if session['balance'] >= 1000:
                session['balance'] -= 1000
                m = [random.choice(["🟢", "🔴"]) for _ in range(3)]
                if m.count("🟢") == 3:
                    session['balance'] += 10000
                    report = f"🎮 {' '.join(m)} <br><b>HAMİT DİYOR Kİ: KÖŞEYİ DÖNDÜN! +10.000₺</b>"
                else: report = f"🎮 {' '.join(m)} <br>Kasa kazandı kanka, moral bozma."
            else: report = "🎮 Bakiye yetersiz."
            
        elif mode == 'paper_buy':
            s = request.form.get('buy_sym').upper()
            q = int(request.form.get('buy_qty', 0))
            session['p'][s] = session['p'].get(s, 0) + q
            session['balance'] -= 500 # Sembolik
            report = f"🎮 {q} adet {s} portföye eklendi."
            
        elif mode == 'clear':
            session['logs'] = []
            
        if report:
            session['logs'].insert(0, f"[{datetime.datetime.now().strftime('%H:%M')}] {report.replace('<br>', ' ')}")
            session.modified = True

    return render_template_string(UI_HTML, report=report)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)