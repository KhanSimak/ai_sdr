from apscheduler.schedulers.background import BackgroundScheduler
from app.services.followup import check_and_send_followups

scheduler = BackgroundScheduler()
is_started = False  # ✅ prevent duplicate


def start_scheduler():
    global is_started

    if is_started:
        return  # 🚨 prevents duplicate scheduler

    scheduler.add_job(
        check_and_send_followups,
        "interval",
        minutes=1,
        max_instances=1,
        coalesce=True
    )

    scheduler.start()
    is_started = True

    print("✅ Scheduler started ONLY ONCE")
    