from flask import Flask, request

app = Flask(__name__)

STYLE = """
  body { font-family: Arial, sans-serif; margin: 40px; background: #1a1a2e; color: #eee; }
  .container { max-width: 650px; margin: auto; background: #16213e; padding: 30px; border-radius: 10px; }
  h1 { color: #e94560; }
  a { color: #4fc3f7; }
  code { color: #4fc3f7; background: #0f3460; padding: 2px 6px; border-radius: 3px; }
  .file-list { list-style: none; padding: 0; }
  .file-list li { margin: 8px 0; }
  .file-list a { text-decoration: none; font-size: 1.1em; }
  .result { margin-top: 20px; padding: 15px; background: #0f3460; border-radius: 5px; white-space: pre-wrap; font-family: monospace; font-size: 0.9em; max-height: 400px; overflow-y: auto; word-break: break-all; }
  .error { padding: 15px; background: #641220; border-radius: 5px; margin-top: 15px; }
"""


@app.route("/")
def index():
    return f"""<!DOCTYPE html>
<html>
<head><title>Path Traversal Challenge</title><style>{STYLE}</style></head>
<body>
  <div class="container">
    <h1>&#128194; File Viewer</h1>
    <p>Browse our public documents:</p>
    <ul class="file-list">
      <li><a href="/view?file=welcome.txt">welcome.txt</a></li>
      <li><a href="/view?file=about.txt">about.txt</a></li>
      <li><a href="/view?file=changelog.txt">changelog.txt</a></li>
    </ul>
  </div>
</body>
</html>"""


@app.route("/view")
def view():
    filename = request.args.get("file", "")
    content = ""
    error = ""

    if not filename:
        error = "No file specified."
    else:
        try:
            # VULNERABLE: No path sanitization — allows ../ traversal
            filepath = f"/app/public/{filename}"
            with open(filepath, "r") as f:
                content = f.read()
        except FileNotFoundError:
            error = f"File not found: {filename}"
        except PermissionError:
            error = "Permission denied."
        except Exception as e:
            error = str(e)

    result_html = ""
    if error:
        result_html = f'<div class="error">{error}</div>'
    elif content:
        result_html = f'<div class="result">{content}</div>'

    return f"""<!DOCTYPE html>
<html>
<head><title>Path Traversal Challenge</title><style>{STYLE}</style></head>
<body>
  <div class="container">
    <h1>&#128194; File Viewer</h1>
    <p>Viewing: <code>{filename}</code></p>
    {result_html}
    <p style="margin-top:15px"><a href="/">&larr; Back to file list</a></p>
  </div>
</body>
</html>"""


@app.route("/hint")
def hint():
    return f"""<!DOCTYPE html>
<html>
<head><title>Path Traversal - Hint</title><style>{STYLE}</style></head>
<body>
  <div class="container">
    <h1>&#128161; Path Traversal - Hint</h1>
    <div style="background:#533483;padding:15px;border-radius:5px;margin-top:15px">
      <strong>Hint:</strong> The <code>file</code> parameter is used directly in a file path without sanitization.<br><br>
      <strong>Try:</strong>
      <ul>
        <li><code>/view?file=../flag.txt</code> — traverse one level up</li>
        <li><code>/view?file=../../etc/passwd</code> — read system files</li>
      </ul>
      <br>
      <strong>Flag location:</strong> The flag is in <code>/app/flag.txt</code> (one directory above <code>/app/public/</code>).
    </div>
    <p style="margin-top:15px"><a href="/">&larr; Back to challenge</a></p>
  </div>
</body>
</html>"""


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
