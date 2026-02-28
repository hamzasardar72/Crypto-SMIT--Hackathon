import time
import logging
import json
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

from config.config import Config
from database.database import init_db
from etl.etl_pipeline import run_pipeline

logger = Config.get_logger("orchestrator")

def scheduled_etl_job():
    """
    Wrapper around the ETL pipeline to add structured logging,
    track execution time, and ensure exceptions don't crash the scheduler.
    """
    job_id = f"job_{int(time.time())}"
    start_time = time.time()
    logger.info(json.dumps({
        "event": "ETL_START",
        "job_id": job_id,
        "timestamp": datetime.utcnow().isoformat()
    }))
    
    status = "success"
    error_message = None
    
    try:
        success = run_pipeline()
        if not success:
            status = "failed"
            error_message = "Pipeline returned failure status."
    except Exception as e:
        status = "error"
        error_message = str(e)
        logger.exception(f"Unhandled exception during ETL job {job_id}")
        
    execution_time = time.time() - start_time
    event_type = "ETL_SUCCESS" if status == "success" else "ETL_FAILED"
    
    # Structured logging for job completion
    log_data = {
        "event": event_type,
        "job_id": job_id,
        "status": status,
        "execution_time_seconds": round(execution_time, 3),
        "timestamp": datetime.utcnow().isoformat()
    }
    
    if error_message:
        log_data["error"] = error_message
        logger.error(json.dumps(log_data))
    else:
        logger.info(json.dumps(log_data))

def start_scheduler():
    """
    Initializes and starts the APScheduler to run the ETL pipeline periodically.
    """
    scheduler = BackgroundScheduler()
    
    logger.info("Running initial ETL pipeline execution...")
    try:
        scheduled_etl_job()
    except Exception as e:
        logger.error(f"Initial ETL run failed, but scheduler will continue. Error: {e}")
    
    interval_minutes = Config.ETL_INTERVAL_MINUTES
    logger.info(f"Scheduling ETL pipeline to run every {interval_minutes} minutes.")
    
    scheduler.add_job(
        func=scheduled_etl_job,
        trigger=IntervalTrigger(minutes=interval_minutes),
        id='crypto_etl_job',
        name='Crypto Data ETL Pipeline',
        replace_existing=True,
        max_instances=1,
        coalesce=True  # If multiple runs overlap, skip to the latest
    )
    
    scheduler.start()
    return scheduler

if __name__ == "__main__":
    logger.info("Initializing Real-Time Crypto Analytics Platform Orchestrator...")
    
    try:
        init_db()
        scheduler = start_scheduler()
        
        logger.info("Orchestrator initialized successfully. Scheduler is running.")
        logger.info("Press Ctrl+C to exit.")
        
        while True:
            time.sleep(2)
            
    except (KeyboardInterrupt, SystemExit):
        logger.info("Shutting down gracefully...")
        if 'scheduler' in locals():
            scheduler.shutdown()
        logger.info("Shutdown complete.")
    except Exception as e:
        logger.critical(f"Fatal orchestrator error encountered: {e}")
        if 'scheduler' in locals() and scheduler.running:
            scheduler.shutdown()
