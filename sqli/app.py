from flask import Flask, request, redirect, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "ctf-session-key-not-important"
DB_PATH = "/tmp/users.db"

STYLE = """
  body { font-family: Arial, sans-serif; margin: 40px; background: #1a1a2e; color: #eee; }
  .container { max-width: 550px; margin: auto; background: #16213e; padding: 30px; border-radius: 10px; }
  h1 { color: #e94560; }
  h2 { color: #eee; margin-top: 0; }
  input { padding: 10px; width: 90%; margin: 5px 0 15px; border-radius: 5px; border: 1px solid #555; background: #0f3460; color: #eee; }
  button, .btn { padding: 10px 30px; background: #e94560; color: white; border: none; border-radius: 5px; cursor: pointer; text-decoration: none; display: inline-block; }
  .btn-logout { background: #555; margin-top: 15px; }
  .success { padding: 15px; background: #1b4332; border-radius: 5px; margin-top: 15px; }
  .error { padding: 15px; background: #641220; border-radius: 5px; margin-top: 15px; }
  .query { padding: 10px; background: #0f3460; border-radius: 5px; margin-top: 10px; font-size: 0.85em; word-break: break-all; }
  label { font-weight: bold; }
  .card { background: #0f3460; border-radius: 8px; padding: 20px; margin-top: 15px; }
  .flag { background: #1b4332; border: 2px solid #2d6a4f; border-radius: 8px; padding: 20px; margin-top: 15px; text-align: center; }
  .flag code { font-size: 1.2em; color: #4fc3f7; }
  .info-row { display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid #1a1a2e; }
  .info-label { color: #aaa; }
  .admin-badge { background: #e94560; padding: 2px 10px; border-radius: 3px; font-size: 0.85em; }
  .user-badge { background: #533483; padding: 2px 10px; border-radius: 3px; font-size: 0.85em; }
"""

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT, role TEXT)")
    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] == 0:
        c.execute("INSERT INTO users (username, password, role) VALUES ('admin', 'sup3r_s3cur3_p@ssw0rd_2026!', 'admin')")
        c.execute("INSERT INTO users (username, password, role) VALUES ('guest', 'guest', 'user')")
    conn.commit()
    conn.close()

@app.route("/", methods=["GET", "POST"])
def login():
    # If already logged in, redirect to dashboard
    if "user" in session:
        return redirect("/dashboard")

    message = ""
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        # VULNERABLE: SQL Injection - string concatenation
        query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
        try:
            c.execute(query)
            user = c.fetchone()
            if user and user[1] == username:
                session["user"] = user[1]
                session["role"] = user[3]
                session["query"] = query
                conn.close()
                return redirect("/dashboard")
            else:
                message = f'<div class="error">&#x274c; Invalid credentials!</div>'
                message += f'<div class="query">Query executed: <code>{query}</code></div>'
        except Exception as e:
            message = f'<div class="error">&#x274c; SQL Error: {e}</div>'
            message += f'<div class="query">Query attempted: <code>{query}</code></div>'
        conn.close()

    return f"""<!DOCTYPE html>
<html>
<head><title>SQLi Challenge - Login</title>
<style>{STYLE}</style>
</head>
<body>
  <div class="container">
    <h1>&#x1f6a9; SQL Injection Challenge</h1>
    <p>Login to access the dashboard:</p>
    <p style="color:#aaa; font-size:0.9em;">Guest credentials: <code>guest / guest</code></p>
    <p style="color:#aaa; font-size:0.9em;">Admin username: <code>admin</code> (password unknown)</p>
    <form method="POST">
      <label>Username</label>
      <input type="text" name="username" placeholder="Enter username">
      <label>Password</label>
      <input type="text" name="password" placeholder="Enter password">
      <button type="submit" style="width:96%">Login</button>
    </form>
    {message}
  </div>
</body>
</html>"""


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")

    username = session["user"]
    role = session["role"]
    query = session.get("query", "")
    badge = '<span class="admin-badge">ADMIN</span>' if role == "admin" else '<span class="user-badge">USER</span>'

    admin_section = ""
    if role == "admin":
        admin_section = """
        <div class="flag">
          <p>&#x1f389; You accessed the admin panel!</p>
          <code>FLAG{sql_1nj3ct10n_byp4ss}</code>
        </div>
        <div class="card" style="margin-top:15px">
          <h3 style="margin-top:0">&#x1f5c4; Admin Tools</h3>
          <p>&#x2022; User management</p>
          <p>&#x2022; Database backups</p>
          <p>&#x2022; System configuration</p>
        </div>"""
    else:
        admin_section = """
        <div class="card" style="margin-top:15px">
          <p>&#x1f512; You are logged in as a regular user.</p>
          <p style="color:#aaa;">The admin panel contains a secret flag. Can you login as admin?</p>
        </div>"""

    return f"""<!DOCTYPE html>
<html>
<head><title>SQLi Challenge - Dashboard</title>
<style>{STYLE}</style>
</head>
<body>
  <div class="container">
    <h2>&#x1f464; Welcome, {username}! {badge}</h2>
    <div class="card">
      <div class="info-row"><span class="info-label">Username</span><span>{username}</span></div>
      <div class="info-row"><span class="info-label">Role</span><span>{role}</span></div>
    </div>
    {admin_section}
    <div class="query" style="margin-top:15px">
      <strong>SQL Query used:</strong><br><code>{query}</code>
    </div>
    <a href="/logout" class="btn btn-logout" style="margin-top:15px">Logout</a>
  </div>
</body>
</html>"""


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


@app.route("/hint")
def hint():
    return """<!DOCTYPE html>
<html>
<head><title>SQLi Challenge - Hint</title>
<style>
  body { font-family: Arial, sans-serif; margin: 40px; background: #1a1a2e; color: #eee; }
  .container { max-width: 500px; margin: auto; background: #16213e; padding: 30px; border-radius: 10px; }
  h1 { color: #e94560; }
  .hint { margin-top: 20px; padding: 15px; background: #533483; border-radius: 5px; font-size: 0.9em; }
  a { color: #4fc3f7; }
</style>
</head>
<body>
  <div class="container">
    <h1>&#x1f4a1; SQLi Challenge - Hint</h1>
    <div class="hint">
      <strong>Hint:</strong> The login form uses string concatenation to build the SQL query. Can you bypass authentication without knowing the password?
    </div>
    <p><a href="/">&larr; Back to challenge</a></p>
  </div>
</body>
</html>"""

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
