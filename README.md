# Buildmark Rewards — Render deployment

1. Extract this archive and upload its files into a private GitHub repository (repository root).
2. At https://dashboard.render.com/ select New > Web Service and connect the repository. Select Python runtime.
3. Build command: `pip install -r requirements.txt`. Start command: `python app.py`.
4. Select a paid instance with a persistent disk. Add a disk at `/var/data` and set environment variable `COUPON_DB_PATH` to `/var/data/coupons.sqlite3`. Do not use an ephemeral filesystem for real coupons.
5. Set secret environment variable `ADMIN_PASSWORD` to a unique random password of at least 20 characters. Never commit it to Git. The public HTTPS origin is read from RENDER_EXTERNAL_URL automatically; optionally override with PUBLIC_URL.
6. Deploy. Open your assigned HTTPS URL followed by `/admin`. Enter your password and generate a ₹10 or ₹20 coupon. Save the generated PNG and test it on a phone. Each generated coupon has a unique ID and real URL.
7. After physically checking the original coupon and paying cash, enter the ID in admin and mark it redeemed. Repeat scans show the redeemed status. Do not print duplicate IDs.

Green dot = ₹10. Orange dot = ₹20. No UPI transfer is implemented. Backup the database regularly. This is a pilot implementation, not a security-audited commercial system. Add rate limiting, stronger administrator authentication, redemption audit logs and review before bulk circulation. A copied QR can be presented first, so verify original physical coupons.
