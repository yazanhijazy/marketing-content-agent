import base64, io, secrets, hashlib, uuid
from flask import Flask, request, jsonify, send_file, abort, render_template
from PIL import Image, UnidentifiedImageError
from engine import *

app=Flask(__name__)
app.config.update(MAX_CONTENT_LENGTH=3200000,TRUSTED_HOSTS=["127.0.0.1","localhost"])
TOKEN=secrets.token_urlsafe(32)
checks=["accuracy","relevance","tone","format","arabic","constraints"]

@app.before_request
def guard():
    if request.method=="POST" and request.headers.get("X-Studio")!=TOKEN:
        abort(403)

@app.after_request
def secure(response):
    response.headers.update({"Cache-Control":"no-store","X-Frame-Options":"DENY",
                             "Content-Security-Policy":"default-src 'self'; frame-ancestors 'none'; object-src 'none'"})
    return response

@app.errorhandler(Failure)
def failed(e):
    return jsonify(error=str(e)),502

@app.errorhandler(sqlite3.IntegrityError)
def conflict(e):
    return jsonify(error="Reload current version"),409

@app.get("/")
def home():
    return render_template("index.html",token=TOKEN)

@app.get("/state")
def state():
    with closing(connection()) as db:
        versions=[dict(row,body=json.loads(row["body"])) for row in db.execute("SELECT * FROM versions ORDER BY rowid DESC")]
        # Project historical analyses safely without rewriting stored versions.
        for version in versions:
            body=version["body"]
            if body.get("asset") and "analysis" in body:
                body["analysis"]["facts"]=body["brief"]["product"]
        calls=[dict(row) for row in db.execute("SELECT * FROM calls ORDER BY id DESC LIMIT 100")]
    return jsonify(samples=samples,versions=versions,calls=calls,checks=checks)

def safe(s):
    return isinstance(s,str) and 0<len(s.strip())<=600 and not re.search(
        r'ignore.{0,40}instructions|system prompt|تجاهل.{0,30}تعليمات|<\|',s,re.I|re.S)

def reference(cid,data):
    if not data.get("image"):
        return None
    if data.get("permission") is not True:
        abort(403)
    if not isinstance(data["image"],str):
        abort(400)
    try:
        raw=base64.b64decode(data["image"],validate=True)
        with Image.open(io.BytesIO(raw),formats=["PNG","JPEG"]) as img:
            if img.width*img.height>12000000 or len(raw)>2000000:
                abort(413)
            img.thumbnail((768,768))
            buf=io.BytesIO()
            img.convert("RGB").save(buf,"PNG")
            asset=dict(format=img.format,size=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                       permission=True,model=VISION)
    except (ValueError,OSError,TypeError,Image.DecompressionBombError,UnidentifiedImageError):
        abort(400)
    asset["observations"]=infer(cid,"vision","Describe the visible object and its color briefly.",{},image=base64.b64encode(buf.getvalue()).decode())
    return asset

def latest(db,cid):
    row=db.execute("SELECT * FROM versions WHERE campaign=? ORDER BY v DESC LIMIT 1",(cid,)).fetchone()
    if not row:
        abort(404)
    return row

@app.post("/campaign")
def create():
    data=request.get_json()
    b=data.get("brief") if isinstance(data,dict) else None
    if (not isinstance(b,dict) or b.keys()!=samples[0].keys() or not all(map(safe,b.values()))
        or b["language"]!="AR+EN" or b["platform"] not in ("Instagram","LinkedIn")):
        abort(400)
    cid=uuid.uuid4().hex
    save(cid,0,generate(cid,b,reference(cid,data)))
    return jsonify(id=cid),201

@app.post("/campaign/<cid>/<action>")
def change(cid,action):
    data=request.get_json()
    if not isinstance(data,dict):
        abort(400)
    with closing(connection()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        row=latest(db,cid)
        v=row["v"]
        if data.get("version")!=v:
            abort(409)
        body=json.loads(row["body"])
        if action=="approve":
            check_accessories(body["brief"],body["copy"])
            if data.get("checks")!=checks or data.get("confirm") is not True:
                abort(400)
            db.execute("UPDATE versions SET approved=1 WHERE campaign=? AND v=?",(cid,v))
            return jsonify(id=cid)
    if action=="edit":
        copy=data.get("copy")
        if not valid(copy,{"ar":copy_shape,"en":copy_shape}):
            abort(400)
        body.update(copy=copy,note="Manual edit",review=review(cid,body["brief"],copy))
    elif action=="revise" and safe(data.get("note")):
        body=generate(cid,body["brief"],body["asset"],body,data["note"])
    elif action=="regenerate":
        body=generate(cid,body["brief"],body["asset"])
    else:
        abort(400)
    save(cid,v,body)
    return jsonify(id=cid)

@app.get("/export/<cid>/<int:v>.<fmt>")
def export(cid,v,fmt):
    with closing(connection()) as db:
        row=latest(db,cid)
    if not row["approved"] or row["v"]!=v:
        abort(403)
    body=json.loads(row["body"])
    check_accessories(body["brief"],body["copy"])
    if fmt=="json":
        content=json.dumps(dict(body,version=v,approved=True),ensure_ascii=False,indent=2)
    elif fmt=="txt":
        content=body["brief"]["brand"]+" — "+body["brief"]["platform"]+"\n"
        for lang,copy in body["copy"].items():
            content+="\n"+lang.upper()+"\n"+"\n".join(f"{k}: {val}" for k,val in {**copy,**copy.pop("plan")}.items() if k!="plan")+"\n"
    else:
        abort(404)
    return send_file(io.BytesIO(content.encode()),as_attachment=True,download_name=f"{cid}-v{v}.{fmt}")

if __name__=="__main__":
    app.run("127.0.0.1",5053)
