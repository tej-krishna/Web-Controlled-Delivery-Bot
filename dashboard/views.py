# dashboard/views.py
from django.http import JsonResponse, HttpResponseNotAllowed
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render
import subprocess
import json
import os

def home(request):
    return render(request, "dashboard/home.html")

# Global state
latest_path = []
esp_ready = False
python_process = None  # NEW

@csrf_exempt
def store_latest_path(request):
    global latest_path, esp_ready, python_process

    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    body = json.loads(request.body.decode("utf-8"))
    latest_path = body.get("path", [])
    esp_ready = False

    # Kill previous bot_control script if running
    if python_process:
        python_process.kill()
        python_process = None

    return JsonResponse({"status": "ok", "stored": latest_path})


def esp_get_path(request):
    return JsonResponse({"path": latest_path})


@csrf_exempt
def esp_confirm_ready(request):
    global esp_ready, python_process

    esp_ready = True

    # Start bot_control.py if not already running
    if python_process is None:
        script_path = os.path.join(
            os.path.dirname(__file__),
            "..",
            "RobotBrain",
            "bot_control.py"
        )
        python_process = subprocess.Popen(["python", script_path])
        print("🚀 bot_control.py started!")

    return JsonResponse({"status": "started"})


def esp_check_ready(request):
    return JsonResponse({"ready": esp_ready})


def bot_control(request):
    return render(request, "dashboard/bot-control.html")
