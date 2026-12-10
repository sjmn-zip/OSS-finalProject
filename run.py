"""Set up and run JoopGo in one step: python run.py

1. Create .venv if it is missing
2. Install requirements.txt
3. Get the latest data from the data branch into data/
4. Pass KAKAO_REST_API from .env to the server (for map markers)
5. Start the server and open http://localhost:8000/
"""
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
PYTHON = VENV / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
URL = "http://localhost:8000/"

sys.path.insert(0, str(ROOT / "parsing"))
from lost_client import load_env 


def step(message, *command, cwd=ROOT):
    print(f"\n== {message}")
    subprocess.run(command, cwd=cwd, check=True)


def get_data():
    data = ROOT / "data"
    if not data.exists():
        step("Get data", "git", "fetch", "origin", "data")
        step("Put the data branch in data/", "git", "worktree", "add", "data", "data")
    elif (data / ".git").exists():
        step("Update data", "git", "fetch", "origin", "data", cwd=data)
        # The data branch is replaced on every collection, so reset instead of pull.
        step("Use the latest data", "git", "reset", "--hard", "origin/data", cwd=data)
    else:
        print("\n== data/ is not a git worktree, so it is used as is")


def main():
    if not PYTHON.exists():
        step("Create .venv", sys.executable, "-m", "venv", str(VENV))
    step("Install packages", str(PYTHON), "-m", "pip", "install", "-q", "-r", "requirements.txt")
    get_data()
    load_env() 

    print(f"\n== Start the server at {URL} (stop with Ctrl+C)")
    threading.Timer(2, webbrowser.open, [URL]).start()
    try:
        subprocess.run([str(PYTHON), "-m", "uvicorn", "app.main:app", "--port", "8000"], cwd=ROOT)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as e:
        print(f"\nFailed: {' '.join(map(str, e.cmd))}")
        sys.exit(1)
