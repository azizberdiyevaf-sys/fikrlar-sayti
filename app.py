import os
import io
import csv
from flask import Flask, request, redirect, render_template_string, Response, abort
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func

app = Flask(__name__)

db_url = os.environ.get("DATABASE_URL", "sqlite:///local.db")
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql+psycopg2://", 1)
elif db_url.startswith("postgresql://"):
    db_url = db_url.replace("postgresql://", "postgresql+psycopg2://", 1)

app.config["SQLALCHEMY_DATABASE_URI"] = db_url
db = SQLAlchemy(app)


class Bolim(db.Model):
    __tablename__ = "bolimlar"
    BolimID = db.Column(db.Integer, primary_key=True)
    BolimNomi = db.Column(db.String(100), nullable=False)
    xodimlar = db.relationship("Xodim", backref="bolim")


class Xodim(db.Model):
    __tablename__ = "xodimlar"
    XodimID = db.Column(db.Integer, primary_key=True)
    FISH = db.Column(db.String(150), nullable=False)
    Lavozim = db.Column(db.String(80))
    BolimID = db.Column(db.Integer, db.ForeignKey("bolimlar.BolimID"))
    Maosh = db.Column(db.Integer)


def boshlangich_malumot():
    if Bolim.query.count() > 0:
        return
    nomlar = [
        "Axborot texnologiyalari",
        "Matematika va informatika",
        "Iqtisodiyot va boshqaruv",
        "Xorijiy tillar",
        "Kadrlar bo‘limi",
    ]
    bolimlar = {}
    for n in nomlar:
        b = Bolim(BolimNomi=n)
        db.session.add(b)
        bolimlar[n] = b
    db.session.flush()
    xodimlar = [
        ("Karimov Sardor Alisherovich", "Dotsent", "Axborot texnologiyalari", 7200000),
        ("Jo‘rayeva Madina Botirovna", "Katta o'qituvchi", "Matematika va informatika", 5800000),
        ("Qodirov Jasur Rustamovich", "Assistent", "Axborot texnologiyalari", 4200000),
        ("Nurmatova Zilola Anvarovna", "Professor", "Xorijiy tillar", 5900000),
    ]
    for fish, lavozim, bolim_nomi, maosh in xodimlar:
        db.session.add(Xodim(FISH=fish, Lavozim=lavozim,
                             BolimID=bolimlar[bolim_nomi].BolimID, Maosh=maosh))
    db.session.commit()


with app.app_context():
    db.create_all()
    boshlangich_malumot()


RANGLAR = ["#6366f1", "#ec4899", "#f59e0b", "#10b981", "#06b6d4", "#8b5cf6", "#ef4444", "#84cc16"]

XABARLAR = {
    "qoshildi": ("Xodim database'ga saqlandi.", "ok"),
    "yangilandi": ("Xodim ma'lumoti yangilandi.", "ok"),
    "ochirildi": ("Xodim o'chirildi.", "ok"),
    "xato": ("Ma'lumot to'liq emas yoki noto'g'ri kiritildi.", "xato"),
    "bolim_qoshildi": ("Yangi bo'lim saqlandi.", "ok"),
    "bolim_ochirildi": ("Bo'lim o'chirildi.", "ok"),
    "bolim_band": ("Bu bo'limda xodimlar bor, avval ularni boshqa bo'limga o'tkazing.", "xato"),
}


@app.template_filter("pul")
def pul(v):
    return "{:,.0f}".format(v or 0).replace(",", " ")


@app.template_filter("harf")
def harf(fish):
    qismlar = (fish or "").split()
    return "".join(q[0] for q in qismlar[:2]).upper() or "?"


STIL = """
<style>
 :root{--bg1:#eef2ff;--bg2:#fdf2f8;--card:#ffffff;--text:#0f172a;--muted:#64748b;--border:#e2e8f0;--soft:#eef2ff;--p:#6366f1;--navbg:rgba(255,255,255,.8)}
 [data-tema="dark"]{--bg1:#0b1020;--bg2:#141a30;--card:#171d33;--text:#e5e7eb;--muted:#94a3b8;--border:#2a3352;--soft:#232b4d;--p:#a5b4fc;--navbg:rgba(15,23,42,.85)}
 *{box-sizing:border-box}
 body{margin:0;font-family:'Segoe UI',Roboto,Arial,sans-serif;background:linear-gradient(160deg,var(--bg1),var(--bg2));color:var(--text);min-height:100vh}
 .menyu{position:sticky;top:0;z-index:20;display:flex;align-items:center;gap:6px;flex-wrap:wrap;padding:12px 24px;background:var(--navbg);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border-bottom:1px solid var(--border)}
 .brend{font-weight:800;font-size:19px;margin-right:auto;color:var(--text)}
 .menyu a{color:var(--muted);text-decoration:none;padding:8px 14px;border-radius:999px;font-weight:600;font-size:15px}
 .menyu a:hover{background:var(--soft);color:var(--p)}
 .menyu a.faol{background:linear-gradient(135deg,#6366f1,#8b5cf6);color:#fff}
 .tema{background:var(--soft);color:var(--text);border:0;border-radius:999px;padding:8px 14px;cursor:pointer;font-size:15px}
 .hero{background:radial-gradient(circle at 15% 20%,rgba(255,255,255,.28),transparent 40%),radial-gradient(circle at 85% 80%,rgba(255,255,255,.18),transparent 45%),linear-gradient(120deg,#4f46e5,#7c3aed 50%,#db2777);color:#fff;text-align:center;padding:46px 20px 96px}
 .hero h1{margin:0;font-size:34px;letter-spacing:.3px}
 .hero p{margin:10px 0 0;opacity:.9;font-size:16px}
 .wrap{max-width:1120px;margin:-60px auto 40px;padding:0 16px}
 .stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px;margin-bottom:18px}
 .stat{background:var(--card);border-radius:18px;padding:18px;display:flex;align-items:center;gap:14px;border:1px solid var(--border);box-shadow:0 10px 25px rgba(79,70,229,.15)}
 .stat .ikon{width:48px;height:48px;border-radius:14px;display:flex;align-items:center;justify-content:center;font-size:24px;background:linear-gradient(135deg,#c7d2fe,#fbcfe8)}
 .stat span{display:block;color:var(--muted);font-size:13px}
 .stat b{font-size:22px}
 .card{background:var(--card);border-radius:18px;padding:22px;margin-bottom:18px;border:1px solid var(--border);box-shadow:0 4px 14px rgba(15,23,42,.05)}
 .card h3{margin:0 0 14px}
 .ikki{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:18px}
 .donut-qutisi{display:flex;align-items:center;gap:22px;flex-wrap:wrap}
 .donut{width:150px;height:150px;border-radius:50%;position:relative;flex-shrink:0}
 .donut::after{content:"";position:absolute;inset:32px;background:var(--card);border-radius:50%}
 .legenda div{display:flex;align-items:center;gap:8px;margin-bottom:6px;font-size:14px}
 .legenda i{width:12px;height:12px;border-radius:50%;display:inline-block}
 .bar-qator{margin-bottom:12px;font-size:14px}
 .bar-qator .yuqori{display:flex;justify-content:space-between;margin-bottom:4px}
 .bar-fon{background:var(--soft);border-radius:999px;height:10px}
 .bar{height:10px;border-radius:999px;background:linear-gradient(90deg,#6366f1,#ec4899);min-width:3px}
 input[type=text],input[type=number],select{width:100%;padding:12px 14px;margin-bottom:12px;border:1px solid var(--border);border-radius:12px;font-size:16px;background:var(--card);color:var(--text)}
 input:focus,select:focus{outline:2px solid #818cf8;border-color:transparent}
 .qator{display:flex;gap:10px;flex-wrap:wrap}
 .qator>*{flex:1;min-width:150px}
 button,.tugma{background:linear-gradient(135deg,#6366f1,#8b5cf6);color:#fff;border:0;padding:12px 24px;border-radius:12px;font-size:16px;cursor:pointer;text-decoration:none;display:inline-block;font-weight:600}
 button:hover,.tugma:hover{filter:brightness(1.08);transform:translateY(-1px)}
 .kichik{padding:7px 14px;font-size:14px;border-radius:10px}
 .xavf{background:linear-gradient(135deg,#ef4444,#dc2626)}
 .oddiy{background:var(--soft);color:var(--text)}
 .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:16px;margin-bottom:18px}
 .xcard{background:var(--card);border:1px solid var(--border);border-radius:18px;padding:18px;box-shadow:0 4px 14px rgba(15,23,42,.05);transition:transform .15s,box-shadow .15s}
 .xcard:hover{transform:translateY(-4px);box-shadow:0 14px 28px rgba(99,102,241,.2)}
 .xtop{display:flex;align-items:center;gap:12px;margin-bottom:12px}
 .avatar{width:54px;height:54px;border-radius:50%;display:flex;align-items:center;justify-content:center;color:#fff;font-weight:700;font-size:18px;flex-shrink:0}
 .c0{background:linear-gradient(135deg,#6366f1,#8b5cf6)}
 .c1{background:linear-gradient(135deg,#ec4899,#f43f5e)}
 .c2{background:linear-gradient(135deg,#f59e0b,#f97316)}
 .c3{background:linear-gradient(135deg,#10b981,#14b8a6)}
 .c4{background:linear-gradient(135deg,#06b6d4,#3b82f6)}
 .c5{background:linear-gradient(135deg,#8b5cf6,#d946ef)}
 .xism{font-weight:700;font-size:16px;line-height:1.25}
 .xlav{color:var(--muted);font-size:14px;margin-top:2px}
 .chip{display:inline-block;background:var(--soft);color:var(--p);padding:4px 12px;border-radius:999px;font-size:13px;font-weight:600}
 .maosh{margin:14px 0 4px;color:var(--muted);font-size:13px}
 .maosh b{display:block;color:var(--text);font-size:21px;margin-top:2px}
 .mbar{height:8px;background:var(--soft);border-radius:999px;margin:8px 0 14px}
 .mbar i{display:block;height:8px;border-radius:999px;background:linear-gradient(90deg,#6366f1,#ec4899)}
 .amal{display:flex;gap:8px;flex-wrap:wrap}
 .amal form{display:inline}
 .katta-son{font-size:40px;font-weight:800;color:var(--p);margin:6px 0}
 .jadval{overflow-x:auto}
 table{width:100%;border-collapse:collapse}
 th,td{padding:12px 10px;border-bottom:1px solid var(--border);text-align:left;white-space:nowrap}
 th{background:var(--soft);color:var(--p);font-size:13px;text-transform:uppercase}
 .xabar{padding:14px 18px;border-radius:14px;margin-bottom:16px;font-weight:600}
 .xabar.ok{background:#dcfce7;color:#166534}
 .xabar.xato{background:#fee2e2;color:#991b1b}
 .oyoq{text-align:center;color:var(--muted);padding:10px 16px 30px;font-size:14px}
 @media(max-width:700px){.hero h1{font-size:26px}.menyu{padding:10px 12px}.brend{width:100%}}
</style>
<script>
 (function(){try{var t=localStorage.getItem('tema');if(t){document.documentElement.setAttribute('data-tema',t);}}catch(e){}})();
 function temaAlmashtir(){
  var h=document.documentElement;
  var yangi=h.getAttribute('data-tema')==='dark'?'light':'dark';
  h.setAttribute('data-tema',yangi);
  try{localStorage.setItem('tema',yangi);}catch(e){}
 }
</script>
"""

BOSHI = """<!DOCTYPE html><html lang="uz"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ sarlavha }}</title>""" + STIL + """</head><body>
<div class="menyu">
  <span class="brend">🏢 Xodimlar boshqaruvi</span>
  <a href="/" class="{{ 'faol' if sahifa == 'x' else '' }}">👥 Xodimlar</a>
  <a href="/bolimlar" class="{{ 'faol' if sahifa == 'b' else '' }}">🏛️ Bo'limlar</a>
  <a href="/baza" class="{{ 'faol' if sahifa == 'd' else '' }}">🗄️ Database</a>
  <a href="/eksport">⬇️ Excel</a>
  <button type="button" class="tema" onclick="temaAlmashtir()">🌙 / ☀️</button>
</div>
<div class="hero"><h1>{{ sarlavha }}</h1><p>{{ tavsif }}</p></div>
<div class="wrap">
{% if xabar %}<div class="xabar {{ xabar[1] }}">{{ xabar[0] }}</div>{% endif %}"""

OXIRI = """</div>
<div class="oyoq">Flask + PostgreSQL · Render serverida joylashtirilgan</div>
</body></html>"""

XODIMLAR = BOSHI + """
  <div class="stats">
    <div class="stat"><div class="ikon">👥</div><div><span>Jami xodimlar</span><b>{{ jami }}</b></div></div>
    <div class="stat"><div class="ikon">💰</div><div><span>O'rtacha maosh</span><b>{{ ortacha|pul }}</b></div></div>
    <div class="stat"><div class="ikon">🏆</div><div><span>Eng yuqori maosh</span><b>{{ eng_yuqori|pul }}</b></div></div>
    <div class="stat"><div class="ikon">🏛️</div><div><span>Bo'limlar soni</span><b>{{ bolimlar|length }}</b></div></div>
  </div>

  <div class="ikki">
    <div class="card">
      <h3>🍩 Bo'limlar bo'yicha xodimlar</h3>
      <div class="donut-qutisi">
        <div class="donut" style="background:conic-gradient({{ donut }})"></div>
        <div class="legenda">
          {% for s in statistika %}
            <div><i style="background:{{ s.rang }}"></i>{{ s.nomi }}: <b>{{ s.soni }}</b></div>
          {% endfor %}
        </div>
      </div>
    </div>
    <div class="card">
      <h3>💵 Bo'limlar bo'yicha o'rtacha maosh</h3>
      {% for s in statistika %}
        <div class="bar-qator">
          <div class="yuqori"><span>{{ s.nomi }}</span><b>{{ s.ortacha|pul }}</b></div>
          <div class="bar-fon"><div class="bar" style="width:{{ s.foiz }}%"></div></div>
        </div>
      {% endfor %}
    </div>
  </div>

  <div class="card">
    <form method="get">
      <input type="text" name="q" value="{{ q }}" placeholder="🔍 Ism bo'yicha qidirish">
      <div class="qator">
        <select name="bolim">
          <option value="0">Barcha bo'limlar</option>
          {% for b in bolimlar %}
            <option value="{{ b.BolimID }}" {{ 'selected' if b.BolimID == tanlangan else '' }}>{{ b.BolimNomi }}</option>
          {% endfor %}
        </select>
        <select name="tartib">
          <option value="id" {{ 'selected' if tartib == 'id' else '' }}>Tartib: qo'shilgan vaqti</option>
          <option value="ism" {{ 'selected' if tartib == 'ism' else '' }}>Tartib: ism (A-Z)</option>
          <option value="maosh_kop" {{ 'selected' if tartib == 'maosh_kop' else '' }}>Tartib: maosh (ko'pdan kamga)</option>
          <option value="maosh_kam" {{ 'selected' if tartib == 'maosh_kam' else '' }}>Tartib: maosh (kamdan ko'pga)</option>
        </select>
      </div>
      <button>Ko'rsatish</button>
      <a class="tugma oddiy" href="/">Tozalash</a>
    </form>
  </div>

  <p style="color:var(--muted)">Ko'rsatilmoqda: <b>{{ royxat|length }}</b> ta xodim</p>
  <div class="grid">
    {% for x in royxat %}
      <div class="xcard">
        <div class="xtop">
          <span class="avatar c{{ x.XodimID % 6 }}">{{ x.FISH|harf }}</span>
          <div>
            <div class="xism">{{ x.FISH }}</div>
            <div class="xlav">{{ x.Lavozim }}</div>
          </div>
        </div>
        <span class="chip">{{ x.bolim.BolimNomi if x.bolim else 'Bo\\'limsiz' }}</span>
        <div class="maosh">Oylik maosh<b>{{ x.Maosh|pul }} so'm</b></div>
        <div class="mbar"><i style="width:{{ (((x.Maosh or 0) * 100 / eng)|round|int) }}%"></i></div>
        <div class="amal">
          <a class="tugma kichik" href="/tahrir/{{ x.XodimID }}">✏️ Tahrirlash</a>
          <form method="post" action="/ochirish/{{ x.XodimID }}" onsubmit="return confirm('Rostdan ham ochirasizmi?')">
            <button class="kichik xavf">🗑️ O'chirish</button>
          </form>
        </div>
      </div>
    {% else %}
      <div class="card">Hech narsa topilmadi.</div>
    {% endfor %}
  </div>

  <div class="card">
    <h3>➕ Yangi xodim qo'shish</h3>
    <form method="post">
      <div class="qator">
        <input type="text" name="fish" placeholder="F.I.SH" maxlength="150" required>
        <input type="text" name="lavozim" placeholder="Lavozim" maxlength="80" required>
      </div>
      <div class="qator">
        <select name="bolim_id" required>
          {% for b in bolimlar %}
            <option value="{{ b.BolimID }}">{{ b.BolimNomi }}</option>
          {% endfor %}
        </select>
        <input type="number" name="maosh" placeholder="Maosh (so'm)" min="0" required>
      </div>
      <button>Saqlash</button>
    </form>
  </div>
""" + OXIRI

TAHRIR = BOSHI + """
  <div class="card">
    <form method="post">
      <input type="text" name="fish" value="{{ x.FISH }}" maxlength="150" required>
      <input type="text" name="lavozim" value="{{ x.Lavozim }}" maxlength="80" required>
      <select name="bolim_id" required>
        {% for b in bolimlar %}
          <option value="{{ b.BolimID }}" {{ 'selected' if b.BolimID == x.BolimID else '' }}>{{ b.BolimNomi }}</option>
        {% endfor %}
      </select>
      <input type="number" name="maosh" value="{{ x.Maosh }}" min="0" required>
      <button>Yangilash</button>
      <a class="tugma oddiy" href="/">Bekor qilish</a>
    </form>
  </div>
""" + OXIRI

BOLIMLAR = BOSHI + """
  <div class="grid">
    {% for s in statistika %}
      <div class="xcard">
        <span class="chip">ID: {{ s.id }}</span>
        <div class="xism" style="margin-top:12px;font-size:18px">{{ s.nomi }}</div>
        <div class="katta-son">{{ s.soni }}</div>
        <div class="xlav">xodim ishlaydi</div>
        <div class="maosh">O'rtacha maosh<b>{{ s.ortacha|pul }} so'm</b></div>
        <form method="post" action="/bolim-ochirish/{{ s.id }}" onsubmit="return confirm('Bolim ochirilsinmi?')">
          <button class="kichik xavf">🗑️ O'chirish</button>
        </form>
      </div>
    {% endfor %}
  </div>
  <div class="card">
    <h3>➕ Yangi bo'lim qo'shish</h3>
    <form method="post">
      <input type="text" name="nomi" placeholder="Bo'lim nomi" maxlength="100" required>
      <button>Saqlash</button>
    </form>
  </div>
""" + OXIRI

BAZA = BOSHI + """
  <div class="card jadval">
    <h3>Jadval: bolimlar</h3>
    <table>
      <tr><th>BolimID</th><th>BolimNomi</th></tr>
      {% for b in bolimlar %}
        <tr><td>{{ b.BolimID }}</td><td>{{ b.BolimNomi }}</td></tr>
      {% endfor %}
    </table>
    <p>Jami yozuvlar: {{ bolimlar|length }}</p>
  </div>
  <div class="card jadval">
    <h3>Jadval: xodimlar</h3>
    <table>
      <tr><th>XodimID</th><th>FISH</th><th>Lavozim</th><th>BolimID</th><th>Maosh</th></tr>
      {% for x in xodimlar %}
        <tr><td>{{ x.XodimID }}</td><td>{{ x.FISH }}</td><td>{{ x.Lavozim }}</td><td>{{ x.BolimID }}</td><td>{{ x.Maosh }}</td></tr>
      {% endfor %}
    </table>
    <p>Jami yozuvlar: {{ xodimlar|length }}</p>
  </div>
""" + OXIRI


def forma_maydonlari():
    fish = request.form.get("fish", "").strip()[:150]
    lavozim = request.form.get("lavozim", "").strip()[:80]
    bolim_id = request.form.get("bolim_id", type=int)
    maosh = request.form.get("maosh", type=int)
    togri = bool(fish) and bolim_id is not None and maosh is not None \
        and maosh >= 0 and db.session.get(Bolim, bolim_id) is not None
    return togri, fish, lavozim, bolim_id, maosh


def bolim_statistikasi():
    satrlar = db.session.query(
        Bolim.BolimID, Bolim.BolimNomi,
        func.count(Xodim.XodimID), func.avg(Xodim.Maosh)
    ).outerjoin(Xodim, Xodim.BolimID == Bolim.BolimID) \
     .group_by(Bolim.BolimID, Bolim.BolimNomi).order_by(Bolim.BolimID).all()
    eng_katta = max([float(s[3] or 0) for s in satrlar] + [1])
    natija = []
    for i, s in enumerate(satrlar):
        ort = float(s[3] or 0)
        natija.append({"id": s[0], "nomi": s[1], "soni": s[2], "ortacha": ort,
                       "foiz": round(ort / eng_katta * 100),
                       "rang": RANGLAR[i % len(RANGLAR)]})
    return natija


def donut_qatori(statistika):
    jami = sum(s["soni"] for s in statistika)
    if jami == 0:
        return "#e5e7eb 0% 100%"
    boshi = 0.0
    qismlar = []
    for s in statistika:
        if s["soni"] == 0:
            continue
        oxiri = boshi + s["soni"] / jami * 100
        qismlar.append("{} {:.2f}% {:.2f}%".format(s["rang"], boshi, oxiri))
        boshi = oxiri
    return ", ".join(qismlar)


@app.route("/", methods=["GET", "POST"])
def xodimlar_sahifasi():
    if request.method == "POST":
        togri, fish, lavozim, bolim_id, maosh = forma_maydonlari()
        if togri:
            db.session.add(Xodim(FISH=fish, Lavozim=lavozim,
                                 BolimID=bolim_id, Maosh=maosh))
            db.session.commit()
            return redirect("/?xabar=qoshildi")
        return redirect("/?xabar=xato")

    q = request.args.get("q", "").strip()
    tanlangan = request.args.get("bolim", 0, type=int)
    tartib = request.args.get("tartib", "id")
    tartiblar = {
        "id": Xodim.XodimID,
        "ism": Xodim.FISH,
        "maosh_kop": Xodim.Maosh.desc(),
        "maosh_kam": Xodim.Maosh.asc(),
    }
    so = Xodim.query
    if q:
        so = so.filter(Xodim.FISH.ilike("%" + q + "%"))
    if tanlangan:
        so = so.filter(Xodim.BolimID == tanlangan)
    royxat = so.order_by(tartiblar.get(tartib, Xodim.XodimID)).all()

    ortacha = db.session.query(func.avg(Xodim.Maosh)).scalar() or 0
    eng_yuqori = db.session.query(func.max(Xodim.Maosh)).scalar() or 0
    statistika = bolim_statistikasi()

    return render_template_string(
        XODIMLAR, sarlavha="Xodimlar ro'yxati", sahifa="x",
        tavsif="Access jadvallari asosida yaratilgan, ma'lumotlar PostgreSQL'da saqlanadi",
        royxat=royxat, q=q, tanlangan=tanlangan, tartib=tartib,
        jami=Xodim.query.count(), ortacha=ortacha, eng_yuqori=eng_yuqori,
        eng=max(eng_yuqori, 1), statistika=statistika,
        donut=donut_qatori(statistika),
        bolimlar=Bolim.query.order_by(Bolim.BolimID).all(),
        xabar=XABARLAR.get(request.args.get("xabar", "")))


@app.route("/tahrir/<int:xid>", methods=["GET", "POST"])
def tahrir(xid):
    x = db.session.get(Xodim, xid)
    if x is None:
        abort(404)
    if request.method == "POST":
        togri, fish, lavozim, bolim_id, maosh = forma_maydonlari()
        if togri:
            x.FISH, x.Lavozim, x.BolimID, x.Maosh = fish, lavozim, bolim_id, maosh
            db.session.commit()
            return redirect("/?xabar=yangilandi")
        return redirect("/?xabar=xato")
    return render_template_string(
        TAHRIR, sarlavha="Xodimni tahrirlash", sahifa="x",
        tavsif="O'zgartirib, Yangilash tugmasini bosing",
        x=x, bolimlar=Bolim.query.order_by(Bolim.BolimID).all(), xabar=None)


@app.route("/ochirish/<int:xid>", methods=["POST"])
def ochirish(xid):
    x = db.session.get(Xodim, xid)
    if x is not None:
        db.session.delete(x)
        db.session.commit()
    return redirect("/?xabar=ochirildi")


@app.route("/bolimlar", methods=["GET", "POST"])
def bolimlar_sahifasi():
    if request.method == "POST":
        nomi = request.form.get("nomi", "").strip()[:100]
        if nomi:
            db.session.add(Bolim(BolimNomi=nomi))
            db.session.commit()
            return redirect("/bolimlar?xabar=bolim_qoshildi")
        return redirect("/bolimlar?xabar=xato")
    return render_template_string(
        BOLIMLAR, sarlavha="Bo'limlar", sahifa="b",
        tavsif="Har bir bo'limdagi xodimlar soni va o'rtacha maosh",
        statistika=bolim_statistikasi(),
        xabar=XABARLAR.get(request.args.get("xabar", "")))


@app.route("/bolim-ochirish/<int:bid>", methods=["POST"])
def bolim_ochirish(bid):
    b = db.session.get(Bolim, bid)
    if b is not None:
        if b.xodimlar:
            return redirect("/bolimlar?xabar=bolim_band")
        db.session.delete(b)
        db.session.commit()
    return redirect("/bolimlar?xabar=bolim_ochirildi")


@app.route("/baza")
def baza():
    return render_template_string(
        BAZA, sarlavha="Database jadvallari", sahifa="d",
        tavsif="PostgreSQL: bolimlar va xodimlar jadvallari",
        bolimlar=Bolim.query.order_by(Bolim.BolimID).all(),
        xodimlar=Xodim.query.order_by(Xodim.XodimID).all(), xabar=None)


@app.route("/eksport")
def eksport():
    chiqish = io.StringIO()
    yozuvchi = csv.writer(chiqish)
    yozuvchi.writerow(["XodimID", "FISH", "Lavozim", "Bolim", "Maosh"])
    for x in Xodim.query.order_by(Xodim.XodimID).all():
        yozuvchi.writerow([x.XodimID, x.FISH, x.Lavozim,
                           x.bolim.BolimNomi if x.bolim else "", x.Maosh])
    malumot = "\ufeff" + chiqish.getvalue()
    return Response(
        malumot, mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=xodimlar.csv"})
    
