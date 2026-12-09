const express = require("express");
const pug = require("pug");

const app = express();

app.get("/", (req, res) => {
  const name = req.query.name || "";
  let result = "";

  if (name) {
    try {
      // VULNERABLE: renders user input directly as a Pug template
      const template = `p Hello, ${name}!`;
      result = pug.render(template);
    } catch (e) {
      result = `<p>Error: ${e.message}</p>`;
    }
  }

  res.send(`<!DOCTYPE html>
<html>
<head><title>SSTI Challenge - Pug</title>
<style>
  body { font-family: Arial, sans-serif; margin: 40px; background: #1a1a2e; color: #eee; }
  .container { max-width: 600px; margin: auto; background: #16213e; padding: 30px; border-radius: 10px; }
  h1 { color: #e94560; }
  input { padding: 10px; width: 70%; border-radius: 5px; border: 1px solid #555; background: #0f3460; color: #eee; }
  button { padding: 10px 20px; background: #e94560; color: white; border: none; border-radius: 5px; cursor: pointer; }
  .result { margin-top: 20px; padding: 15px; background: #0f3460; border-radius: 5px; word-break: break-all; }
  .tag { display: inline-block; background: #e94560; padding: 2px 8px; border-radius: 3px; font-size: 0.8em; }
</style>
</head>
<body>
  <div class="container">
    <h1>&#x1f6a9; SSTI Challenge <span class="tag">Pug</span></h1>
    <p>Enter your name to get a greeting:</p>
    <form method="GET" action="/">
      <input type="text" name="name" placeholder="Enter your name" value="">
      <button type="submit">Submit</button>
    </form>
    ${result ? `<div class="result">${result}</div>` : ""}
  </div>
</body>
</html>`);
});

app.get("/hint", (req, res) => {
  res.send(`<!DOCTYPE html>
<html>
<head><title>SSTI Pug Challenge - Hint</title>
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
    <h1>&#x1f4a1; SSTI Challenge - Hint <span class="tag">Pug</span></h1>
    <div class="hint">
      <strong>Hint:</strong> The server uses the Pug (Jade) template engine. Try injecting Pug syntax!<br>
      <strong>Try:</strong> <code>#{7*7}</code> or <code>#{process.mainModule.require('child_process').execSync('id').toString()}</code>
    </div>
    <p><a href="/">&larr; Back to challenge</a></p>
  </div>
</body>
</html>`);
});

app.listen(3000, "0.0.0.0", () => {
  console.log("SSTI Pug challenge running on port 3000");
});
