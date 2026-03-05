from flask import Flask, request
from jinja2 import Environment

app = Flask(__name__)
env = Environment()

@app.route("/")
def index():
    name = request.args.get("name", "")
    result = ""
    if name:
        try:
            # VULNERABLE: renders user input directly as a Jinja2 template
            template = env.from_string(f"Hello, {name}!")
            result = template.render()
        except Exception as e:
            result = f"Error: {e}"

    return f"""<!DOCTYPE html>
<html>
<head><title>SSTI Challenge - Jinja2</title>
<style>
  body {{ font-family: Arial, sans-serif; margin: 40px; background: #1a1a2e; color: #eee; }}
  .container {{ max-width: 600px; margin: auto; background: #16213e; padding: 30px; border-radius: 10px; }}
  h1 {{ color: #e94560; }}
  input {{ padding: 10px; width: 70%; border-radius: 5px; border: 1px solid #555; background: #0f3460; color: #eee; }}
  button {{ padding: 10px 20px; background: #e94560; color: white; border: none; border-radius: 5px; cursor: pointer; }}
  .result {{ margin-top: 20px; padding: 15px; background: #0f3460; border-radius: 5px; word-break: break-all; }}
  .tag {{ display: inline-block; background: #e94560; padding: 2px 8px; border-radius: 3px; font-size: 0.8em; }}
</style>
</head>
<body>
  <div class="container">
    <h1>&#x1f6a9; SSTI Challenge <span class="tag">Jinja2</span></h1>
    <p>Enter your name to get a greeting:</p>
    <form method="GET" action="/">
      <input type="text" name="name" placeholder="Enter your name" value="">
      <button type="submit">Submit</button>
    </form>
    {"<div class='result'>" + result + "</div>" if result else ""}
  </div>
</body>
</html>"""

@app.route("/hint")
def hint():
    return """<!DOCTYPE html>
<html>
<head><title>SSTI Jinja2 Challenge - Hint</title>
<style>
  body { font-family: Arial, sans-serif; margin: 40px; background: #1a1a2e; color: #eee; }
  .container { max-width: 600px; margin: auto; background: #16213e; padding: 30px; border-radius: 10px; }
  h1 { color: #e94560; }
  .hint { margin-top: 20px; padding: 15px; background: #533483; border-radius: 5px; font-size: 0.9em; }
  .tag { display: inline-block; background: #e94560; padding: 2px 8px; border-radius: 3px; font-size: 0.8em; }
  a { color: #4fc3f7; }
</style>
</head>
<body>
  <div class="container">
    <h1>&#x1f4a1; SSTI Challenge - Hint <span class="tag">Jinja2</span></h1>
    <div class="hint">
      <strong>Hint:</strong> The server uses Jinja2 template engine. What happens if you enter <code>{{7*7}}</code> as your name?<br>
      <strong>Goal:</strong> Try to read <code>/etc/passwd</code> or execute system commands!
    </div>
    <p><a href="/">&larr; Back to challenge</a></p>
  </div>
</body>
</html>"""

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
