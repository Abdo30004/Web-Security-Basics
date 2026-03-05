from flask import Flask, request

app = Flask(__name__)

@app.route("/")
def index():
    name = request.args.get("name", "")
    return f"""<!DOCTYPE html>
<html>
<head><title>XSS Challenge</title>
<style>
  body {{ font-family: Arial, sans-serif; margin: 40px; background: #1a1a2e; color: #eee; }}
  .container {{ max-width: 600px; margin: auto; background: #16213e; padding: 30px; border-radius: 10px; }}
  h1 {{ color: #e94560; }}
  input {{ padding: 10px; width: 70%; border-radius: 5px; border: 1px solid #555; background: #0f3460; color: #eee; }}
  button {{ padding: 10px 20px; background: #e94560; color: white; border: none; border-radius: 5px; cursor: pointer; }}
  .greeting {{ margin-top: 20px; padding: 15px; background: #0f3460; border-radius: 5px; }}
</style>
</head>
<body>
  <div class="container">
    <h1>&#x1f6a9; XSS Challenge</h1>
    <p>Welcome to the greeting page! Enter your name below:</p>
    <form method="GET" action="/">
      <input type="text" name="name" placeholder="Enter your name" value="">
      <button type="submit">Greet Me</button>
    </form>
    <div class="greeting">
      <p>Hello, {name if name else 'stranger'}!</p>
    </div>
  </div>
</body>
</html>"""

@app.route("/hint")
def hint():
    return """<!DOCTYPE html>
<html>
<head><title>XSS Challenge - Hint</title>
<style>
  body { font-family: Arial, sans-serif; margin: 40px; background: #1a1a2e; color: #eee; }
  .container { max-width: 600px; margin: auto; background: #16213e; padding: 30px; border-radius: 10px; }
  h1 { color: #e94560; }
  .hint { margin-top: 20px; padding: 15px; background: #533483; border-radius: 5px; font-size: 0.9em; }
  a { color: #4fc3f7; }
</style>
</head>
<body>
  <div class="container">
    <h1>&#x1f4a1; XSS Challenge - Hint</h1>
    <div class="hint">
      <strong>Hint:</strong> Can you make the page show an alert box? Try injecting something in the <code>name</code> parameter...
    </div>
    <p><a href="/">&larr; Back to challenge</a></p>
  </div>
</body>
</html>"""

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
