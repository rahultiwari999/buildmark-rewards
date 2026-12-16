import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

CSS = """
* { box-sizing: border-box; }
:root { color-scheme: light; font-family: 'Noto Sans Devanagari', system-ui, -apple-system, 'Segoe UI', Arial, sans-serif; color: #102b48; background: #edf2f7; }
body { margin: 0; min-height: 100vh; display: grid; place-items: center; padding: 20px 14px; }
main { width: min(100%, 440px); background: white; border: 1px solid #dce4ed; border-radius: 24px; overflow: hidden; box-shadow: 0 16px 48px #102b4814; }
header { padding: 25px 18px; text-align: center; background: #09294e; color: #fff; border-bottom: 4px solid #f58220; }
.brand { font-size: clamp(26px, 8vw, 34px); font-weight: 850; letter-spacing: 1px; line-height: 1.1; }
.brand span { color: #ff9a40; }
header small { display: block; letter-spacing: 5px; font-size: 12px; margin-top: 7px; }
.content { padding: 28px 24px 22px; text-align: center; }
.kicker { font-size: 12px; font-weight: 750; letter-spacing: 1.3px; text-transform: uppercase; }
.dot { display: inline-block; width: 11px; height: 11px; margin-right: 7px; border-radius: 50%; background: var(--accent); }
.symbol { display: grid; place-items: center; width: 66px; height: 66px; margin: 20px auto 14px; background: #f0f4f8; border-radius: 50%; font-size: 30px; }
h1 { font-size: 27px; margin: 0 0 4px; line-height: 1.2; }
p { margin: 8px 0; line-height: 1.65; color: #465b70; font-size: 15px; }
.reward { margin: 20px 0; padding: 20px 12px; background: #f5f8fc; border: 1px solid #dce4ed; border-radius: 16px; }
.reward strong { display: block; font-size: clamp(44px, 13vw, 68px); font-weight: 850; line-height: 1.15; color: var(--accent); letter-spacing: -2px; }
.reward .gift-title { font-size: 36px; letter-spacing: 0; }
.reward small { display: block; font-size: 14px; margin-top: 8px; font-weight: 650; }
.instructions { text-align: left; padding: 16px 17px; border: 1px solid #dce4ed; border-radius: 14px; }
.instructions h2 { margin: 0 0 8px; font-size: 16px; }
.instructions p { font-size: 14px; margin: 5px 0 11px; }
.instructions p:last-child { margin-bottom: 0; }
.note { font-size: 12px; margin: 16px 0 0; }
footer { padding: 16px 14px; background: #09294e; color: white; text-align: center; font-size: 12px; line-height: 1.6; }
"""


def page(body, accent='#147d43'):
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>Buildmark Industries | Rewards</title><style>' + CSS + '</style></head>'
            '<body style="--accent:' + accent + '"><main><header>'
            '<div class="brand">BUILD<span>MARK</span></div><small>INDUSTRIES</small></header>'
            '<section class="content">' + body + '</section>'
            '<footer>BUILDMARK REWARDS<br>Build Stronger... Live Better...</footer></main></body></html>').encode('utf-8')


def reward(kind):
    if kind == 'gift':
        accent, value, label, hindi = '#1756b0', 'Special Gift', 'Gift reward / उपहार कूपन', 'आपको एक विशेष उपहार का कूपन मिला है।'
        extra = 'Gift availability and eligibility will be confirmed by our representative. / उपहार की उपलब्धता और पात्रता की पुष्टि प्रतिनिधि करेंगे।'
        klass = 'gift-title'
    else:
        accent = '#147d43' if kind == '10' else '#b94b08'
        value, label, hindi = '₹' + kind, 'Cash reward / नकद इनाम', 'आपके कूपन का इनाम मूल्य है।'
        extra = 'Scanning does not transfer money. / स्कैन करने से पैसे ट्रांसफर नहीं होते।'
        klass = ''
    body = f"""
    <div class="kicker"><span class="dot"></span>Buildmark Rewards</div>
    <div class="symbol" aria-hidden="true">🎁</div>
    <h1>Congratulations!</h1><p lang="hi">बधाई हो!</p>
    <div class="reward"><strong class="{klass}">{value}</strong><small>{label}</small></div>
    <p lang="hi">{hindi}</p>
    <div class="instructions"><h2>How to collect / इनाम कैसे प्राप्त करें?</h2>
    <p>Keep your original coupon safe and hand it to an authorised Buildmark representative to collect your reward.</p>
    <p lang="hi">अपना मूल कूपन सुरक्षित रखें और इनाम लेने के लिए अधिकृत बिल्डमार्क प्रतिनिधि को सौंपें।</p></div>
    <p class="note">Reward subject to physical coupon verification. / इनाम मूल कूपन की जाँच के बाद मिलेगा।<br>{extra}</p>
    <p>Thank you! / धन्यवाद!</p>
    """
    return page(body, accent)


class Handler(BaseHTTPRequestHandler):
    def respond(self, head_only=False):
        path = urlsplit(self.path).path.rstrip('/') or '/'
        status = 200
        if path in ('/reward/10', '/reward/20', '/reward/gift'):
            body = reward(path.rsplit('/', 1)[-1])
        elif path == '/':
            body = page('<h1>Buildmark Rewards</h1><p>Scan the QR on your original coupon to check your reward.</p><p lang="hi">अपना इनाम देखने के लिए मूल कूपन पर दिया गया QR कोड स्कैन करें।</p>')
        else:
            status = 404
            body = page('<h1>Invalid coupon link</h1><p>Please scan your original coupon.</p><p lang="hi">कृपया अपना मूल कूपन स्कैन करें।</p>')
        self.send_response(status)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        if not head_only:
            self.wfile.write(body)

    def do_GET(self):
        self.respond()

    def do_HEAD(self):
        self.respond(head_only=True)


if __name__ == '__main__':
    ThreadingHTTPServer(('0.0.0.0', int(os.getenv('PORT', '8000'))), Handler).serve_forever()
