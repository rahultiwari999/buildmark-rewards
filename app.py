import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

CSS='''
*{box-sizing:border-box}
body{margin:0;background:#eef3f8;color:#09294e;font-family:Arial,sans-serif;min-height:100vh;display:grid;place-items:center;padding:20px}
.card{width:min(100%,440px);background:white;border-radius:24px;overflow:hidden;box-shadow:0 18px 60px #09294e22;text-align:center}
.head{background:#09294e;color:white;padding:27px 15px;font-size:28px;font-weight:900;letter-spacing:1px}
.head span{color:#ff8318}
.head small{display:block;font-size:12px;letter-spacing:5px;margin-top:8px}
.body{padding:30px 23px}
h1{font-size:26px;margin:16px 0 10px}
p{color:#53667a;line-height:1.6;margin:12px 0}
.dot{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:6px}
.eyebrow{font-size:12px;font-weight:bold;letter-spacing:1.7px}
.amount{font-size:76px;font-weight:900;letter-spacing:-4px;margin:15px 0;color:#09294e}
.status{padding:13px;border-radius:12px;background:#e9f8ee;color:#176b35;font-weight:bold}
.gift{width:70px;height:70px;border-radius:50%;background:#fff3e8;margin:20px auto 0;display:grid;place-items:center;font-size:34px}
.foot{background:#f5f7fa;padding:19px;font-size:12px;color:#64748b}
.note{font-size:12px;border-top:1px solid #e1e7ee;padding-top:13px}
'''
def page(body):
 return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Buildmark Rewards</title><style>'+CSS+'</style></head><body><main class="card"><header class="head">BUILD<span>MARK</span><small>INDUSTRIES</small></header><section class="body">'+body+'</section><footer class="foot">Build Stronger... Live Better...</footer></main></body></html>').encode('utf-8')
def reward(amount):
 color='#16a34a' if amount==10 else '#f97316'
 return page(f'<div class="eyebrow"><span class="dot" style="background:{color}"></span>BUILDMARK REWARDS</div><div class="gift">🎁</div><h1>Congratulations!</h1><p>Your coupon reward value is</p><div class="amount">₹{amount}</div><div class="status">Present original coupon to collect</div><p>अपना असली कूपन सुरक्षित रखें और अधिकृत प्रतिनिधि से अपना इनाम प्राप्त करें।</p><p class="note">Reward is subject to verification of the original physical coupon. Scanning alone does not transfer money.</p>')
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  path=urlsplit(self.path).path.rstrip('/') or '/'
  status=200
  if path=='/reward/10': body=reward(10)
  elif path=='/reward/20': body=reward(20)
  elif path=='/': body=page('<h1>Buildmark Rewards</h1><p>Scan your original coupon QR to check its reward value.</p>')
  else: status=404; body=page('<h1>Page not found</h1><p>Please scan your original coupon QR.</p>')
  self.send_response(status); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.end_headers(); self.wfile.write(body)
if __name__=='__main__':
 ThreadingHTTPServer(('0.0.0.0',int(os.getenv('PORT','8000'))),Handler).serve_forever()
