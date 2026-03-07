from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import subprocess
import os

# VULNERABLE: Swagger/OpenAPI docs left enabled in "production"
app = FastAPI(
    title="Internal API",
    description="Internal microservice API - NOT FOR PUBLIC USE",
    version="1.0.0",
    docs_url="/docs",       # Swagger UI - should be disabled in prod!
    redoc_url="/redoc",     # ReDoc - should be disabled in prod!
    openapi_url="/openapi.json"
)

FLAG = "FLAG{sw4gg3r_d0cs_l3ak_rc3}"


class HealthResponse(BaseModel):
    status: str
    version: str

class UserResponse(BaseModel):
    id: int
    username: str
    role: str

class DebugRequest(BaseModel):
    cmd: str

class DebugResponse(BaseModel):
    output: str


@app.get("/", response_model=dict)
def index():
    return {
        "message": "Internal API is running.",
        "hint": "There's nothing here... or is there? Try discovering the API endpoints."
    }


@app.get("/hint", response_class=HTMLResponse, include_in_schema=False)
def hint():
    return """<!DOCTYPE html>
<html>
<head><title>Misconfig Challenge - Hint</title>
<style>
  body { font-family: Arial, sans-serif; margin: 40px; background: #1a1a2e; color: #eee; }
  .container { max-width: 600px; margin: auto; background: #16213e; padding: 30px; border-radius: 10px; }
  h1 { color: #e94560; }
  .hint { margin-top: 20px; padding: 15px; background: #533483; border-radius: 5px; font-size: 0.9em; }
  a { color: #4fc3f7; }
  code { color: #4fc3f7; }
</style>
</head>
<body>
  <div class="container">
    <h1>&#x1f4a1; Misconfig Challenge - Hint</h1>
    <div class="hint">
      <strong>Hint:</strong> This API is built with FastAPI. What endpoints does FastAPI auto-generate by default?<br><br>
      <strong>Try:</strong> <code>/docs</code>, <code>/redoc</code>, <code>/openapi.json</code><br><br>
      <strong>Goal:</strong> Find the hidden debug endpoint and read <code>/flag.txt</code>
    </div>
    <p><a href="/">&larr; Back to challenge</a></p>
  </div>
</body>
</html>"""


@app.get("/api/health", response_model=HealthResponse, tags=["Public"])
def health():
    """Health check endpoint."""
    return {"status": "ok", "version": "1.0.0"}


@app.get("/api/users", response_model=list[UserResponse], tags=["Public"])
def list_users():
    """List all users (public endpoint)."""
    return [
        {"id": 1, "username": "admin", "role": "admin"},
        {"id": 2, "username": "guest", "role": "user"},
    ]


@app.post("/api/debug/exec", response_model=DebugResponse, tags=["Debug - INTERNAL ONLY"])
def debug_exec(body: DebugRequest):
    """
    ⚠️ INTERNAL DEBUG ENDPOINT - Execute system commands.
    
    This endpoint is meant for internal testing only.
    It should NEVER be exposed in production!

    Try: {"cmd": "cat /flag.txt"}
    """
    try:
        result = subprocess.run(
            body.cmd, shell=True, capture_output=True, text=True, timeout=5
        )
        output = result.stdout + result.stderr
        return {"output": output if output else "(no output)"}
    except subprocess.TimeoutExpired:
        return {"output": "Command timed out"}
    except Exception as e:
        return {"output": f"Error: {e}"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
