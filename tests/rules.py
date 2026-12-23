"""Данные для статического анализа. Функции не вызываются."""
import json
import os
import pickle
import subprocess
from flask import request


def patterns(app, data):
    # ruleid: no-eval
    eval(data)
    # ok: no-eval
    json.loads(data)
    # ruleid: no-os-system
    os.system("true")
    # ok: no-os-system
    os.getcwd()
    # ruleid: hardcoded-token-pattern
    DEMO_KEY = "fixture"
    # ok: hardcoded-token-pattern
    DEMO_KEY = os.getenv("DEMO_KEY")
    # ruleid: no-pickle
    pickle.loads(data)
    # ok: no-pickle
    json.loads(data)
    # ruleid: no-debug-mode
    app.run(debug=True)
    # ok: no-debug-mode
    app.run(debug=False)


def flow():
    value = request.args.get("q")
    # ruleid: taint-flask-code-injection
    subprocess.check_output(["echo", value])
    # ok: taint-flask-code-injection
    subprocess.check_output(["echo", "fixed"])
