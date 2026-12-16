import os, sqlite3, secrets, hmac, io, base64, html, json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs, urlencode
from pathlib import Path
import qrcode
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parent
BASE=(os.environ.get('PUBLIC_URL') or os.environ.get('RENDER_EXTERNAL_URL') or '').rstrip('/')
KEY=os.environ.get('ADMIN_PASSWORD','')
DB=Path(os.environ.get('COUPON_DB_PATH',str(ROOT/'coupons.sqlite3')))
DB.parent.mkdir(parents=True,exist_ok=True)
NAVY='#09294e'; ORANGE='#ef7000'
def db():
 c=sqlite3.connect(DB, timeout=10); c.execute('CREATE TABLE IF NOT EXISTS coupons (code TEXT PRIMARY KEY, amount INTEGER NOT NULL, redeemed INTEGER NOT NULL DEFAULT 0)'); return c

def coupon_image(payload, amount, code):
 qr=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,box_size=12,border=4); qr.add_data(payload); qr.make(fit=True)
 q=qr.make_image(fill_color='black',back_color='white').convert('RGB'); q=q.resize((420,420),Image.Resampling.NEAREST) if q.width>420 else q
 im=Image.new('RGB',(560,660),'white'); d=ImageDraw.Draw(im)
 try:
  f=lambda s: ImageFont.truetype('DejaVuSans-Bold.ttf',s)
 except: pass
 def center(t,y,s,fill):
  font=f(s); d.text((280,y),t,font=font,fill=fill,anchor='mt')
 d.rounded_rectangle((6,6,554,654),radius=24,outline=NAVY,width=5)
 d.rounded_rectangle((12,12,548,105),radius=14,fill=NAVY)
 center('BUILDMARK',26,36,'white'); center('INDUSTRIES  |  REWARDS',70,17,'white')
 dot='#16a34a' if amount==10 else '#f97316'; d.ellipse((36,129,78,171),fill=dot)
 center('SCAN & COLLECT',137,25,NAVY)
 im.paste(q,((560-q.width)//2,184+(420-q.height)//2))
 center('KEEP THIS COUPON',609,21,NAVY)
 center(code,638,13,'#64748b')
 b=io.BytesIO(); im.save(b,'PNG',dpi=(300,300)); return b.getvalue()

CSS='''*{box-sizing:border-box}body{margin:0;font-family:Arial,sans-serif;background:#edf2f7;color:#09294e;min-height:100vh;display:grid;place-items:center;padding:22px}.card{width:min(100%,440px);background:white;border-radius:24px;overflow:hidden;box-shadow:0 18px 60px #0a294e20;text-align:center}.head{background:#09294e;color:white;padding:25px 18px;font-size:22px;font-weight:900;letter-spacing:1px}.head span{color:#ff8318}.head small{display:block;font-size:11px;letter-spacing:4px;margin-top:6px}.body{padding:30px 25px}h1{font-size:26px;margin:14px 0}p{line-height:1.55;color:#53667a}.amount{font-size:76px;font-weight:900;letter-spacing:-5px;margin:16px 0;color:#09294e}.dot{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:8px}.status{padding:12px;border-radius:12px;background:#e9f8ee;color:#176b35;font-weight:bold}.used{background:#fff0e2;color:#a34c06}.code{font-family:monospace;color:#53667a;font-size:13px;overflow-wrap:anywhere}.foot{background:#f5f7fa;padding:16px;font-size:12px;color:#64748b}button,a.btn{display:block;width:100%;background:#09294e;color:white;padding:15px;border:0;border-radius:12px;font-weight:bold;font-size:16px;text-decoration:none;cursor:pointer;margin:10px 0}input{width:100%;padding:14px;border:1px solid #b9c8da;border-radius:10px;font-size:16px;margin:8px 0}img{max-width:100%}.note{font-size:12px}'''
def page(body): return ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Buildmark Rewards</title><style>'+CSS+'</style><main class="card"><header class="head">BUILD<span>MARK</span><small>INDUSTRIES</small></header><section class="body">'+body+'</section><footer class="foot">Build Stronger... Live Better...</footer></main></html>').encode()
def reward(amount,code,redeemed=False):
 color='#16a34a' if amount==10 else '#f97316'
 return f'<div><span class="dot" style="background:{color}"></span>BUILDMARK REWARDS</div><h1>{"Reward already redeemed" if redeemed else "Congratulations!"}</h1><p>{"This coupon has already been used." if redeemed else "You have found a reward coupon."}</p><div class="amount">₹{amount}</div><div class="status {"used" if redeemed else ""}">{"REDEEMED" if redeemed else "VALID • Ready to collect"}</div><p>Keep your original coupon safe and present it to the authorised Buildmark representative to collect your reward.</p><p>अपना असली कूपन सुरक्षित रखें और अधिकृत प्रतिनिधि से इनाम प्राप्त करें।</p><div class="code">Coupon ID: {html.escape(code)}</div><p class="note">No UPI PIN or online payment required.</p>'
class Handler(BaseHTTPRequestHandler):
 def respond(self,body,status=200,ctype='text/html; charset=utf-8'):
  self.send_response(status);self.send_header('Content-Type',ctype);self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer');self.send_header('X-Frame-Options','DENY');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
 def do_GET(self):
  u=urlparse(self.path); q=parse_qs(u.query)
  if u.path=='/admin':
   self.respond(page('<h1>Coupon administration</h1><form method="post"><input type="password" name="password" placeholder="Admin password" required><button name="action" value="10">Generate ₹10 coupon</button><button name="action" value="20">Generate ₹20 coupon</button><hr><input name="code" placeholder="Coupon ID"><button name="action" value="redeem">Confirm cash paid / redeem</button></form><p class="note">Verify original coupon before paying. Never share admin password.</p>'));return
  if u.path=='/reward':
   code=q.get('id',[''])[0];
   with db() as c: row=c.execute('SELECT amount, redeemed FROM coupons WHERE code=?',(code,)).fetchone()
   self.respond(page(reward(row[0],code,bool(row[1]))) if row else page('<h1>Invalid coupon</h1><p>This coupon could not be verified.</p>'),200 if row else 404);return
  self.respond(page('<h1>Buildmark Rewards</h1><p>Scan a valid coupon QR to check its reward value.</p>'))
 def do_POST(self):
  if self.path!='/admin': self.respond(page('Not found'),404);return
  n=int(self.headers.get('Content-Length','0'))
  if n>4096: self.respond(page('Request too large'),413);return
  fields=parse_qs(self.rfile.read(n).decode()); get=lambda k:fields.get(k,[''])[0]
  if not KEY or not hmac.compare_digest(get('password'),KEY):self.respond(page('<h1>Access denied</h1>'),403);return
  action=get('action')
  if action in ('10','20'):
   if not BASE: self.respond(page('<h1>Set PUBLIC_URL first</h1>'),400);return
   amount=int(action); code=secrets.token_urlsafe(18)
   with db() as c:c.execute('INSERT INTO coupons(code,amount) VALUES (?,?)',(code,amount))
   url=BASE+'/reward?'+urlencode({'id':code}); img=base64.b64encode(coupon_image(url,amount,code)).decode(); self.respond(page(f'<h1>₹{amount} coupon created</h1><img src="data:image/png;base64,{img}"><a class="btn" download="buildmark-{amount}-{code}.png" href="data:image/png;base64,{img}">Save printable coupon</a><a href="/admin">Back to admin</a>'));return
  if action=='redeem':
   with db() as c: r=c.execute('UPDATE coupons SET redeemed=1 WHERE code=? AND redeemed=0',(get('code').strip(),)); success=r.rowcount==1
   self.respond(page('<h1>'+('Marked redeemed' if success else 'Invalid or already redeemed')+'</h1><a href="/admin">Back to admin</a>'));return
  self.respond(page('Invalid action'),400)
if __name__=='__main__':
 if len(KEY)<20: raise SystemExit('Set ADMIN_PASSWORD to a random password of at least 20 characters.')
 if os.environ.get('RENDER') and not os.environ.get('COUPON_DB_PATH'): raise SystemExit('Configure COUPON_DB_PATH on a persistent disk before deployment.')
 ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT','8000'))),Handler).serve_forever()
