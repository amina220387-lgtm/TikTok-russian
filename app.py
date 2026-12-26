import os
from datetime import datetime
from zoneinfo import ZoneInfo
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

APP_TZ = os.getenv("APP_TZ", "Europe/Moscow")
app = FastAPI(title="TikTok Russia Companion")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")
scheduler = BackgroundScheduler(timezone=APP_TZ)
events = []

def scheduled_check(label):
    now = datetime.now(ZoneInfo(APP_TZ)).isoformat(timespec="seconds")
    events.insert(0, {"time": now, "label": label,
                      "detail": "Проверка расписания выполнена. Отправка в TikTok не производилась."})
    del events[20:]

@app.on_event("startup")
def start_scheduler():
    if not scheduler.running:
        scheduler.add_job(scheduled_check, CronTrigger(hour=12, minute=0), args=["Проверка 12:00"], id="noon", replace_existing=True)
        scheduler.add_job(scheduled_check, CronTrigger(hour=3, minute=0), args=["Проверка 03:00"], id="night", replace_existing=True)
        scheduler.start()

@app.on_event("shutdown")
def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown()

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api/status")
def status():
    now = datetime.now(ZoneInfo(APP_TZ))
    return {"status": "online", "timezone": APP_TZ, "server_time": now.isoformat(timespec="seconds"),
            "next_runs": ["12:00", "03:00"], "events": events[:10]}

@app.post("/api/test-check")
def test_check():
    scheduled_check("Ручная тестовая проверка")
    return JSONResponse({"ok": True, "message": "Тестовая проверка добавлена в журнал."})
