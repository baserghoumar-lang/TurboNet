from flask import Flask, render_template_string, request, jsonify
import random, string, json, os, io, base64, qrcode, qrcode.image.svg, routeros_api

app = Flask(__name__)
DB_FILE = "tickets_db.json"

def load_db():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r") as f: return json.load(f)
    return []

def save_db(data):
    with open(DB_FILE, "w") as f: json.dump(data, f)

def make_qr(code):
    img = qrcode.make(f"http://login.wifi{code}&password={code}", image_factory=qrcode.image.svg.SvgPathImage, box_size=8, border=1)
    buf = io.BytesIO()
    img.save(buf)
    return base64.b64encode(buf.getvalue()).decode()

HTML = """<!DOCTYPE html><html><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="mobile-web-app-capable" content="yes"><title>TurboNet</title>
<style>
body{font-family:sans-serif;background:#eef2f6;margin:0;padding:12px;display:flex;flex-direction:column;align-items:center}
.app{width:100%;max-width:440px}
.nav{display:flex;gap:5px;margin-bottom:12px}
.nav button{flex:1;padding:10px 4px;border:none;border-radius:8px;background:#cbd5e1;font-weight:bold;color:#1e293b;font-size:13px}
.nav button.act{background:#0f172a;color:#fff}
.card{background:#fff;padding:16px;border-radius:12px;box-shadow:0 2px 8px rgba(0,0,0,0.06);margin-bottom:12px}
input,select{width:100%;padding:10px;margin:4px 0 8px;border:1px solid #cbd5e1;border-radius:6px;box-sizing:border-box}
.row{display:flex;gap:8px}.row>div{flex:1}
.btn{width:100%;padding:12px;border:none;border-radius:8px;font-weight:bold;font-size:15px;color:#fff;cursor:pointer;margin-top:6px}
.bg{background:#16a34a}.bb{background:#2563eb}.bo{background:#ea580c}.br{background:#dc2626;padding:5px 8px;font-size:11px;width:auto}
.stats{display:flex;gap:8px;margin-bottom:12px}
.stat{flex:1;background:#0f172a;color:#fff;padding:12px;border-radius:10px;text-align:center}
.stat b{font-size:18px;color:#4ade80;display:block}
.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin-top:12px}
.ticket{background:#fff;border:2px solid #0f172a;border-radius:8px;padding:8px;text-align:center;page-break-inside:avoid}
.th{background:#0f172a;color:#fff;font-size:11px;padding:3px;border-radius:4px;font-weight:bold}
.tc{font-size:18px;font-weight:bold;color:#16a34a;letter-spacing:2px;margin:4px 0;font-family:monospace}
.tf{font-size:11px;color:#334155;display:flex;justify-content:space-between;border-top:1px dashed #cbd5e1;padding-top:4px}
.err{background:#fee2e2;color:#b91c1c;padding:8px;border-radius:6px;font-size:13px;margin-top:8px}
table{width:100%;border-collapse:collapse;font-size:13px}
td,th{padding:8px 4px;border-bottom:1px solid #e2e8f0;text-align:left}
@media print{.np{display:none!important}.grid{grid-template-columns:repeat(3,1fr)}}
</style></head><body><div class="app">

<div class="nav np">
    <button id="b1" class="act" onclick="tab(1)">Generer</button>
    <button id="b2" onclick="tab(2)">Ventes ({{db|length}})</button>
    <button id="b3" onclick="tab(3);loadActifs()">Actifs</button>
</div>

<div id="t1">
<div class="card np">
<form method="POST" onsubmit="sv()">
<div class="row">
    <div><select name="mode" id="mode"><option value="test" {% if mode=='test' %}selected{% endif %}>Mode Test</option><option value="real" {% if mode=='real' %}selected{% endif %}>MikroTik Reel</option></select></div>
    <div><input name="wifi" id="wifi" placeholder="Nom WiFi" value="{{wifi or 'TurboNet'}}" required></div>
</div>
<div class="row">
    <div><input name="ip" id="ip" placeholder="IP Routeur" value="{{ip}}" required></div>
    <div><input name="user" id="user" placeholder="User (admin)" value="{{user}}" required></div>
</div>
<div class="row">
    <div><input type="password" name="password" id="password" placeholder="Password" value="{{password}}"></div>
    <div><button type="button" class="btn bo" style="margin:4px 0;padding:10px" onclick="getProfs()">Profils</button></div>
</div>
<div class="row">
    <div><input name="profil" id="profil" list="plist" placeholder="Profil (1Heure)" value="{{profil}}" required><datalist id="plist"><option value="1Heure"><option value="24Heures"><option value="1Semaine"></datalist></div>
    <div><input type="number" name="prix" id="prix" placeholder="Prix (FCFA)" value="{{prix or 200}}" required></div>
</div>
<input type="number" name="count" min="1" max="100" value="{{count or 4}}" placeholder="Nombre de tickets" required>
<button type="submit" class="btn bg">Generer les Tickets</button>
</form>
{% if err %}<div class="err">{{err}}</div>{% endif %}
{% if tks %}<button class="btn bb" onclick="window.print()">Imprimer / PDF</button>{% endif %}
</div>

{% if tks %}
<div class="grid">
{% for t in tks %}
<div class="ticket">
    <div class="th">{{wifi}}</div>
    <img src="data:image/svg+xml;base64,{{t.qr}}" style="margin-top:5px;width:65px;height:65px">
    <div class="tc">{{t.code}}</div>
    <div class="tf"><span>{{profil}}</span><b>{{prix}} FCFA</b></div>
</div>
{% endfor %}
</div>
{% endif %}
</div>
<div id="t2" style="display:none">
<div class="stats">
    <div class="stat"><span>Total Tickets</span><b>{{db|length}}</b></div>
    <div class="stat"><span>Total Ventes</span><b>{{total}} FCFA</b></div>
</div>
<div class="card">
<table><tr><th>Code</th><th>Profil</th><th>Prix</th><th>Suppr</th></tr>
{% for item in db|reverse %}
<tr><td><b>{{item.code}}</b></td><td>{{item.profil}}</td><td>{{item.prix}} F</td>
<td><a href="/del/{{item.code}}"><button class="btn br">X</button></a></td></tr>
{% endfor %}
</table>
</div>
</div>

<div id="t3" style="display:none">
<div class="card">
    <button class="btn bb" onclick="loadActifs()" style="margin-bottom:10px">Actualiser les connectes</button>
    <div id="actList">Chargement...</div>
</div>
</div>

</div>
<script>
function tab(n){[1,2,3].forEach(i=>{document.getElementById('t'+i).style.display=n==i?'block':'none';document.getElementById('b'+i).className=n==i?'act':'';});}
window.onload=()=>{['ip','user','password','profil','mode','wifi','prix'].forEach(k=>{let v=localStorage.getItem('s_'+k),e=document.getElementById(k);if(v&&!e.value)e.value=v;})};
function sv(){['ip','user','password','profil','mode','wifi','prix'].forEach(k=>localStorage.setItem('s_'+k,document.getElementById(k).value))}
function getProfs(){
    let d={ip:document.getElementById('ip').value,user:document.getElementById('user').value,password:document.getElementById('password').value,mode:document.getElementById('mode').value};
    fetch('/profiles',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)})
    .then(r=>r.json()).then(res=>{if(res.err)alert(res.err);else{let dl=document.getElementById('plist');dl.innerHTML='';res.profs.forEach(x=>dl.innerHTML+='<option value="'+x+'">');alert('Profils: '+res.profs.join(', '));}});
}
function loadActifs(){
    let d={ip:document.getElementById('ip').value,user:document.getElementById('user').value,password:document.getElementById('password').value,mode:document.getElementById('mode').value};
    fetch('/actifs',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)})
    .then(r=>r.json()).then(res=>{
        if(res.err){document.getElementById('actList').innerHTML='<div class="err">'+res.err+'</div>';return;}
        let h='<table><tr><th>User</th><th>IP</th><th>Temps</th><th>Action</th></tr>';
        res.users.forEach(u=>{h+='<tr><td><b>'+u.user+'</b></td><td>'+u.ip+'</td><td>'+u.uptime+'</td><td><button class="btn br" onclick="kick(\''+u.id+'\')">Stop</button></td></tr>';});
        document.getElementById('actList').innerHTML=res.users.length?h+'</table>':'Aucun utilisateur actif.';
    });
}
function kick(id){
    let d={id:id,ip:document.getElementById('ip').value,user:document.getElementById('user').value,password:document.getElementById('password').value,mode:document.getElementById('mode').value};
    fetch('/kick',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)}).then(()=>loadActifs());
}
</script></body></html>"""

@app.route("/", methods=["GET", "POST"])
def index():
    db = load_db()
    tks, err, ip, user, password, profil, wifi, mode, count, prix = [], "", "", "", "", "", "TurboNet", "test", 4, 200
    if request.method == "POST":
        mode = request.form.get("mode")
        ip, user, password = request.form.get("ip","").strip(), request.form.get("user","").strip(), request.form.get("password","")
        profil, wifi = request.form.get("profil","").strip(), request.form.get("wifi","TurboNet").strip()
        count, prix = int(request.form.get("count", 1)), int(request.form.get("prix", 0))
        codes = []
        if mode == "test":
            codes = [''.join(random.choices(string.ascii_uppercase + string.digits, k=6)) for _ in range(count)]
        else:
            try:
                c = routeros_api.RouterOsApiPool(ip, username=user, password=password, plaintext_login=True)
                u = c.get_api().get_resource('/ip/hotspot/user')
                for _ in range(count):
                    code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
                    u.add(name=code, password=code, profile=profil)
                    codes.append(code)
                c.disconnect()
            except Exception as e:
                err = str(e)
        for c in codes:
            tks.append({"code": c, "qr": make_qr(c)})
            db.append({"code": c, "profil": profil, "prix": prix})
        save_db(db)
    total = sum(x.get("prix", 0) for x in db)
    return render_template_string(HTML, tks=tks, err=err, ip=ip, user=user, password=password, profil=profil, wifi=wifi, mode=mode, count=count, prix=prix, db=db, total=total)

@app.route("/profiles", methods=["POST"])
def profiles():
    d = request.json
    if d.get("mode") == "test": return jsonify({"profs": ["1Heure", "5Heures", "24Heures", "1Semaine", "1Mois"]})
    try:
        c = routeros_api.RouterOsApiPool(d["ip"], username=d["user"], password=d["password"], plaintext_login=True)
        p = [x["name"] for x in c.get_api().get_resource('/ip/hotspot/user/profile').get()]
        c.disconnect()
        return jsonify({"profs": p})
    except Exception as e: return jsonify({"err": str(e)})

@app.route("/actifs", methods=["POST"])
def actifs():
    d = request.json
    if d.get("mode") == "test": return jsonify({"users": [{"id":"1","user":"92GT92","ip":"192.168.88.15","uptime":"12m"},{"id":"2","user":"EGNVFZ","ip":"192.168.88.22","uptime":"45m"}]})
    try:
        c = routeros_api.RouterOsApiPool(d["ip"], username=d["user"], password=d["password"], plaintext_login=True)
        a = [{"id":x["id"],"user":x.get("user",""),"ip":x.get("address",""),"uptime":x.get("uptime","")} for x in c.get_api().get_resource('/ip/hotspot/active').get()]
        c.disconnect()
        return jsonify({"users": a})
    except Exception as e: return jsonify({"err": str(e)})

@app.route("/kick", methods=["POST"])
def kick():
    d = request.json
    if d.get("mode") != "test":
        c = routeros_api.RouterOsApiPool(d["ip"], username=d["user"], password=d["password"], plaintext_login=True)
        c.get_api().get_resource('/ip/hotspot/active').remove(id=d["id"])
        c.disconnect()
    return jsonify({"ok": True})

@app.route("/del/<code>")
def delete_ticket(code):
    save_db([x for x in load_db() if x["code"] != code])
    return '<script>window.location="/";</script>'

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, threaded=True)
