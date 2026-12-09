from flask import Flask, request, jsonify
import jwt

app = Flask(__name__)

# VULNERABLE: Weak secret that can be brute-forced / cracked
SECRET_KEY = "123456789"
FLAG = "FLAG{jwt_w3ak_s3cret_cr4ck3d}"

STYLE = """
  body { font-family: Arial, sans-serif; margin: 40px; background: #1a1a2e; color: #eee; }
  .container { max-width: 600px; margin: auto; background: #16213e; padding: 30px; border-radius: 10px; }
  h1 { color: #e94560; }
  h2 { color: #eee; margin-top: 0; }
  button, .btn { padding: 10px 25px; background: #e94560; color: white; border: none; border-radius: 5px; cursor: pointer; text-decoration: none; display: inline-block; font-size: 1em; }
  .btn-logout { background: #555; }
  .btn-sm { padding: 6px 14px; font-size: 0.85em; }
  input { padding: 10px; width: 90%; margin: 5px 0 15px; border-radius: 5px; border: 1px solid #555; background: #0f3460; color: #eee; }
  label { font-weight: bold; }
  .card { background: #0f3460; border-radius: 8px; padding: 20px; margin-top: 15px; }
  .flag { background: #1b4332; border: 2px solid #2d6a4f; border-radius: 8px; padding: 20px; margin-top: 15px; text-align: center; }
  .flag code { font-size: 1.2em; color: #4fc3f7; }
  .info-row { display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid #1a1a2e; }
  .info-label { color: #aaa; }
  .admin-badge { background: #e94560; padding: 2px 10px; border-radius: 3px; font-size: 0.85em; }
  .guest-badge { background: #533483; padding: 2px 10px; border-radius: 3px; font-size: 0.85em; }
  .tag { display: inline-block; background: #e94560; padding: 2px 8px; border-radius: 3px; font-size: 0.8em; }
  .error { padding: 15px; background: #641220; border-radius: 5px; margin-top: 15px; }
  .token-box { background: #0a0a1a; padding: 10px; border-radius: 5px; word-break: break-all; font-family: monospace; font-size: 0.85em; margin-top: 10px; }
  code { color: #4fc3f7; }
  a { color: #4fc3f7; }
  textarea { width: 95%; height: 60px; background: #0f3460; color: #eee; border: 1px solid #555; border-radius: 5px; padding: 10px; font-family: monospace; }
"""


@app.route("/")
def index():
    return f"""<!DOCTYPE html>
<html>
<head><title>JWT Challenge - Weak Secret</title>
<style>{STYLE}</style>
</head>
<body>
  <div class="container">
    <h1>&#x1f6a9; JWT Challenge <span class="tag">Weak Secret</span></h1>
    <p>Login as guest to get your JWT token and access the dashboard.</p>
    <br>
    <button onclick="login()" style="width:100%">Login as Guest</button>
    <div id="message"></div>
  </div>
  <script>
    // Check if already logged in
    (function() {{
      const token = localStorage.getItem('jwt_weak_token');
      if (token) window.location.href = '/dashboard';
    }})();

    async function login() {{
      const res = await fetch('/api/login', {{ method: 'POST' }});
      const data = await res.json();
      localStorage.setItem('jwt_weak_token', data.token);
      window.location.href = '/dashboard';
    }}
  </script>
</body>
</html>"""


@app.route("/dashboard")
def dashboard():
    return f"""<!DOCTYPE html>
<html>
<head><title>JWT Challenge - Dashboard</title>
<style>{STYLE}</style>
</head>
<body>
  <div class="container" id="app">
    <p>Loading...</p>
  </div>
  <script>
    const token = localStorage.getItem('jwt_weak_token');
    if (!token) {{ window.location.href = '/'; }}

    async function loadDashboard() {{
      const res = await fetch('/api/me', {{ headers: {{ 'Authorization': 'Bearer ' + token }} }});
      const data = await res.json();
      const app = document.getElementById('app');

      if (data.error) {{
        app.innerHTML = '<div class="error">' + data.error + '</div><br><a href="/" class="btn" onclick="localStorage.clear()">Back to Login</a>';
        return;
      }}

      const isAdmin = data.role === 'admin';
      const badge = isAdmin ? '<span class="admin-badge">ADMIN</span>' : '<span class="guest-badge">GUEST</span>';

      let html = '<h2>&#x1f464; Welcome, ' + data.user + '! ' + badge + '</h2>';
      html += '<div class="card">';
      html += '<div class="info-row"><span class="info-label">Username</span><span>' + data.user + '</span></div>';
      html += '<div class="info-row"><span class="info-label">Role</span><span>' + data.role + '</span></div>';
      html += '</div>';

      if (isAdmin) {{
        html += '<div class="flag"><p>&#x1f389; You accessed the admin panel!</p><code>' + data.flag + '</code></div>';
        html += '<div class="card" style="margin-top:15px"><h3 style="margin-top:0">&#x1f5c4; Admin Tools</h3>';
        html += '<p>&#x2022; User management</p><p>&#x2022; System configuration</p><p>&#x2022; Secret files</p></div>';
      }} else {{
        html += '<div class="card" style="margin-top:15px">';
        html += '<p>&#x1f512; You are logged in as a guest.</p>';
        html += '<p style="color:#aaa;">The admin panel contains a secret flag. Can you crack the JWT secret and forge an admin token?</p>';
        html += '</div>';
      }}

      html += '<div class="card" style="margin-top:15px"><strong>Your JWT Token:</strong>';
      html += '<div class="token-box">' + token + '</div>';
      html += '<button class="btn-sm" style="margin-top:8px;background:#533483" onclick="navigator.clipboard.writeText(\\'' + token + '\\')">Copy Token</button>';
      html += '</div>';

      html += '<div style="margin-top:15px">';
      html += '<button class="btn btn-logout" onclick="localStorage.clear();window.location.href=\\'/\\'">Logout</button> ';
      html += '<button class="btn" style="background:#533483" onclick="document.getElementById(\\'override\\').style.display=\\'block\\'">Use Custom Token</button>';
      html += '</div>';

      html += '<div id="override" style="display:none;margin-top:15px">';
      html += '<textarea id="custom-token" placeholder="Paste a forged JWT token here...">' + token + '</textarea><br>';
      html += '<button class="btn" style="margin-top:8px" onclick="applyToken()">Apply Token</button>';
      html += '</div>';

      app.innerHTML = html;
    }}

    function applyToken() {{
      const t = document.getElementById('custom-token').value.trim();
      if (t) {{
        localStorage.setItem('jwt_weak_token', t);
        window.location.reload();
      }}
    }}

    loadDashboard();
  </script>
</body>
</html>"""


@app.route("/api/login", methods=["POST"])
def api_login():
    token = jwt.encode({"user": "guest", "role": "guest"}, SECRET_KEY, algorithm="HS256")
    return jsonify({"token": token})


@app.route("/api/me")
def api_me():
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return jsonify({"error": "Missing token"}), 401

    token = auth.split(" ")[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    except jwt.InvalidTokenError as e:
        return jsonify({"error": f"Invalid token: {e}"}), 401

    user = payload.get("user") or payload.get("sub") or "?"
    result = {"user": user, "role": payload.get("role", "?")}
    if payload.get("role") == "admin":
        result["flag"] = FLAG

    return jsonify(result)


@app.route("/hint")
def hint():
    return """<!DOCTYPE html>
<html>
<head><title>JWT Weak Secret - Hint</title>
<style>
  body { font-family: Arial, sans-serif; margin: 40px; background: #1a1a2e; color: #eee; }
  .container { max-width: 650px; margin: auto; background: #16213e; padding: 30px; border-radius: 10px; }
  h1 { color: #e94560; }
  .hint { margin-top: 20px; padding: 15px; background: #533483; border-radius: 5px; font-size: 0.9em; }
  .tag { display: inline-block; background: #e94560; padding: 2px 8px; border-radius: 3px; font-size: 0.8em; }
  a { color: #4fc3f7; }
  code { color: #4fc3f7; }
</style>
</head>
<body>
  <div class="container">
    <h1>&#x1f4a1; JWT Challenge - Hint <span class="tag">Weak Secret</span></h1>
    <div class="hint">
      <strong>Hint:</strong> The JWT is signed with HS256 using a very weak secret. Try cracking it with tools like:<br>
      <code>hashcat -a 0 -m 16500 jwt.txt rockyou.txt</code><br>
      or <code>john --wordlist=rockyou.txt --format=HMAC-SHA256 jwt.txt</code><br><br>
      Once you find the secret, forge a token with <code>role: "admin"</code> and sign it!
    </div>
    <p><a href="/">&larr; Back to challenge</a></p>
  </div>
</body>
</html>"""


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
