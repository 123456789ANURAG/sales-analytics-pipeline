"""
scheduler.py
Schedules the ETL pipeline to run automatically every day at 06:00 AM.
Uses APScheduler (pip install apscheduler).
"""

from apscheduler.schedulers.blocking import BlockingScheduler
from etl_pipeline import run_pipeline
import logging

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

scheduler = BlockingScheduler()

@scheduler.scheduled_job("cron", hour=6, minute=0)
def scheduled_run():
    log.info("⏰  Scheduled ETL job triggered")
    run_pipeline()

if __name__ == "__main__":
    log.info("🚀  Scheduler started — pipeline will run daily at 06:00 AM")
    log.info("    Press Ctrl+C to stop.")
    scheduler.start()
