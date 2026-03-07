from flask import Flask, request, redirect, session, url_for

app = Flask(__name__)
app.secret_key = "idor-challenge-key-not-important"

STYLE = """
  body { font-family: Arial, sans-serif; margin: 40px; background: #1a1a2e; color: #eee; }
  .container { max-width: 650px; margin: auto; background: #16213e; padding: 30px; border-radius: 10px; }
  h1 { color: #e94560; }
  a { color: #4fc3f7; }
  code { color: #4fc3f7; background: #0f3460; padding: 2px 6px; border-radius: 3px; }
  input { padding: 10px; border-radius: 5px; border: 1px solid #555; background: #0f3460; color: #eee; margin: 5px 0; width: 250px; }
  button { padding: 10px 25px; background: #e94560; color: white; border: none; border-radius: 5px; cursor: pointer; }
  table { width: 100%; border-collapse: collapse; margin-top: 15px; }
  th, td { padding: 10px; text-align: left; border-bottom: 1px solid #333; }
  th { color: #e94560; }
  .flag { background: #2d6a4f; padding: 15px; border-radius: 5px; margin-top: 15px; font-size: 1.1em; text-align: center; }
  .error { padding: 15px; background: #641220; border-radius: 5px; margin-top: 15px; }
  .info { padding: 15px; background: #0f3460; border-radius: 5px; margin-top: 15px; }
"""

# Simulated user database
USERS = {
    1: {"username": "admin", "password": "Sup3rS3cur3P@ss!", "email": "admin@company.com",
        "role": "admin", "notes": "FLAG{1d0r_uns4f3_d1r3ct_0bj3ct_r3f}"},
    2: {"username": "guest", "password": "guest", "email": "guest@company.com",
        "role": "user", "notes": "Just a regular guest account."},
    3: {"username": "alice", "password": "alice123", "email": "alice@company.com",
        "role": "user", "notes": "Working on Q3 report."},
    4: {"username": "bob", "password": "bob456", "email": "bob@company.com",
        "role": "user", "notes": "On vacation until next week."},
}


@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("profile", user_id=session["user_id"]))

    return f"""<!DOCTYPE html>
<html>
<head><title>IDOR Challenge</title><style>{STYLE}</style></head>
<body>
  <div class="container">
    <h1>&#128100; User Portal</h1>
    <p>Login to view your profile:</p>
    <form method="POST" action="/login">
      <input type="text" name="username" placeholder="Username"><br>
      <input type="password" name="password" placeholder="Password"><br>
      <button type="submit">Login</button>
    </form>
    <div class="info" style="margin-top:20px">
      <strong>Guest credentials:</strong> <code>guest</code> / <code>guest</code>
    </div>
  </div>
</body>
</html>"""


@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username", "")
    password = request.form.get("password", "")

    for uid, user in USERS.items():
        if user["username"] == username and user["password"] == password:
            session["user_id"] = uid
            session["username"] = user["username"]
            return redirect(url_for("profile", user_id=uid))

    return f"""<!DOCTYPE html>
<html>
<head><title>IDOR Challenge</title><style>{STYLE}</style></head>
<body>
  <div class="container">
    <h1>&#128100; User Portal</h1>
    <div class="error">Invalid credentials.</div>
    <p><a href="/">&larr; Try again</a></p>
  </div>
</body>
</html>"""


@app.route("/profile/<int:user_id>")
def profile(user_id):
    if "user_id" not in session:
        return redirect("/")

    # VULNERABLE: No authorization check — any logged-in user can view any profile by ID
    user = USERS.get(user_id)
    if not user:
        return f"""<!DOCTYPE html>
<html>
<head><title>IDOR Challenge</title><style>{STYLE}</style></head>
<body>
  <div class="container">
    <h1>&#128100; User Portal</h1>
    <div class="error">User not found.</div>
    <p><a href="/profile/{session['user_id']}">&larr; Back to your profile</a></p>
  </div>
</body>
</html>"""

    flag_html = ""
    if user_id == 1 and session["user_id"] != 1:
        flag_html = f'<div class="flag">&#127937; {user["notes"]}</div>'

    return f"""<!DOCTYPE html>
<html>
<head><title>IDOR Challenge</title><style>{STYLE}</style></head>
<body>
  <div class="container">
    <h1>&#128100; User Profile</h1>
    {"<p style='color:#e94560;font-weight:bold'>&#9888; You are viewing another user's profile!</p>" if user_id != session["user_id"] else ""}
    <table>
      <tr><th>Field</th><th>Value</th></tr>
      <tr><td>User ID</td><td>{user_id}</td></tr>
      <tr><td>Username</td><td>{user["username"]}</td></tr>
      <tr><td>Email</td><td>{user["email"]}</td></tr>
      <tr><td>Role</td><td>{user["role"]}</td></tr>
      <tr><td>Notes</td><td>{user["notes"]}</td></tr>
    </table>
    {flag_html}
    <p style="margin-top:15px">
      <a href="/profile/{session['user_id']}">My Profile</a> |
      <a href="/logout">Logout</a>
    </p>
  </div>
</body>
</html>"""


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


@app.route("/hint")
def hint():
    return f"""<!DOCTYPE html>
<html>
<head><title>IDOR Challenge - Hint</title><style>{STYLE}</style></head>
<body>
  <div class="container">
    <h1>&#128161; IDOR Challenge - Hint</h1>
    <div style="background:#533483;padding:15px;border-radius:5px;margin-top:15px">
      <strong>Hint:</strong> After logging in, you're redirected to <code>/profile/2</code>. The app doesn't check if the profile belongs to you.<br><br>
      <strong>Try:</strong>
      <ul>
        <li>Change the user ID in the URL: <code>/profile/1</code></li>
        <li>The admin profile (ID 1) contains the flag in the notes field</li>
        <li>Try IDs 1 through 4 to enumerate all users</li>
      </ul>
    </div>
    <p style="margin-top:15px"><a href="/">&larr; Back to challenge</a></p>
  </div>
</body>
</html>"""


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
