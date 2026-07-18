"""
Communications Scheduler - Periodic email polling and processing
"""
import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime
import logging

from .manager import OrbitCommsManager

logger = logging.getLogger('orbit.comms.scheduler')


class CommsScheduler:
    """
    Scheduler for periodic communication processing
    Uses APScheduler to run OrbitCommsManager cycles at regular intervals
    """
    
    def __init__(
        self,
        manager: OrbitCommsManager,
        interval_minutes: int = 5,
        auto_start: bool = False
    ):
        """
        Initialize communications scheduler
        
        Args:
            manager: OrbitCommsManager instance to run
            interval_minutes: How often to run in minutes (default 5)
            auto_start: Whether to start scheduler immediately
        """
        self.manager = manager
        self.interval_minutes = interval_minutes
        
        # Create APScheduler
        self.scheduler = AsyncIOScheduler()
        
        # Add job
        self.scheduler.add_job(
            self._run_cycle,
            trigger=IntervalTrigger(minutes=interval_minutes),
            id='comms_cycle',
            name=f'Communications Cycle (every {interval_minutes}min)',
            replace_existing=True
        )
        
        self.is_running = False
        
        logger.info(f"CommsScheduler initialized (interval: {interval_minutes} minutes)")
        
        if auto_start:
            self.start()
    
    async def _run_cycle(self):
        """Internal wrapper for running manager cycle"""
        try:
            logger.info(f"Scheduled cycle starting at {datetime.now()}")
            results = await self.manager.run_cycle()
            logger.info(f"Scheduled cycle complete: {results}")
        except Exception as e:
            logger.error(f"Error in scheduled cycle: {e}")
    
    def start(self):
        """Start the scheduler"""
        if not self.is_running:
            self.scheduler.start()
            self.is_running = True
            logger.info(f"✅ Scheduler started (runs every {self.interval_minutes} minutes)")
        else:
            logger.warning("Scheduler already running")
    
    def stop(self):
        """Stop the scheduler"""
        if self.is_running:
            self.scheduler.shutdown(wait=True)
            self.is_running = False
            logger.info("Scheduler stopped")
        else:
            logger.warning("Scheduler not running")
    
    def pause(self):
        """Pause the scheduler"""
        if self.is_running:
            self.scheduler.pause()
            logger.info("Scheduler paused")
    
    def resume(self):
        """Resume the scheduler"""
        if self.is_running:
            self.scheduler.resume()
            logger.info("Scheduler resumed")
    
    def run_now(self):
        """Trigger immediate cycle (doesn't wait for schedule)"""
        logger.info("Triggering immediate cycle")
        asyncio.create_task(self._run_cycle())
    
    def change_interval(self, new_interval_minutes: int):
        """
        Change polling interval
        
        Args:
            new_interval_minutes: New interval in minutes
        """
        self.interval_minutes = new_interval_minutes
        
        # Reschedule job
        self.scheduler.reschedule_job(
            'comms_cycle',
            trigger=IntervalTrigger(minutes=new_interval_minutes)
        )
        logger.info(f"Interval changed to {new_interval_minutes} minutes")
    
    def get_next_run_time(self) -> datetime:
        """Get next scheduled run time"""
        job = self.scheduler.get_job('comms_cycle')
        if job:
            return job.next_run_time
        return None
    
    def get_status(self) -> dict:
        """Get scheduler status"""
        job = self.scheduler.get_job('comms_cycle')
        
        return {
            'running': self.is_running,
            'interval_minutes': self.interval_minutes,
            'next_run_time': self.get_next_run_time(),
            'job_id': job.id if job else None
        }


# Convenience function for easy setup
def create_scheduler(
    settings,
    llm_router,
    memory_store=None,
    interval_minutes: int = 5,
    auto_start: bool = False
) -> CommsScheduler:
    """
    Create and configure a complete communications scheduler
    
    Args:
        settings: Settings object
        llm_router: LLMRouter instance
        memory_store: Optional MemoryStore
        interval_minutes: Polling interval
        auto_start: Whether to start immediately
    
    Returns:
        Configured CommsScheduler instance
    """
    # Create manager
    manager = OrbitCommsManager(settings, llm_router, memory_store)
    
    # Create scheduler
    scheduler = CommsScheduler(
        manager=manager,
        interval_minutes=interval_minutes,
        auto_start=auto_start
    )
    
    logger.info("✅ Communications system fully configured and ready")
    
    return scheduler
