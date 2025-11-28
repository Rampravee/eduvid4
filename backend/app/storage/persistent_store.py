"""
Persistent SQLite-based job store for video generation jobs.

This replaces the in-memory store to fix the issue where jobs disappear
between API requests. Uses SQLite for simple, file-based persistence.
"""

import sqlite3
import json
import threading
from typing import Optional
from pathlib import Path
from datetime import datetime

from app.models import VideoJob
from app.config import get_settings


class PersistentJobStore:
    """SQLite-based persistent job store"""
    
    def __init__(self, db_path: Optional[str] = None):
        """Initialize the persistent store"""
        if db_path is None:
            settings = get_settings()
            db_path = Path(settings.OUTPUT_DIR) / "jobs.db"
        
        self.db_path = str(db_path)
        self._lock = threading.Lock()
        self._init_database()
    
    def _init_database(self):
        """Create the database schema if it doesn't exist"""
        with self._lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS jobs (
                    job_id TEXT PRIMARY KEY,
                    status TEXT NOT NULL,
                    progress REAL DEFAULT 0.0,
                    message TEXT,
                    description TEXT,
                    duration_seconds INTEGER,
                    difficulty TEXT,
                    language TEXT,
                    topic TEXT,
                    animation_plan TEXT,
                    output_video_path TEXT,
                    output_url TEXT,
                    error_details TEXT,
                    created_at TEXT,
                    updated_at TEXT
                )
            """)
            
            conn.commit()
            conn.close()
    
    def _job_to_dict(self, job: VideoJob) -> dict:
        """Convert VideoJob to dictionary for storage"""
        # Convert animation_plan to dict if it's a Pydantic model
        animation_plan_json = None
        if job.animation_plan:
            if hasattr(job.animation_plan, 'model_dump'):
                animation_plan_json = json.dumps(job.animation_plan.model_dump())
            else:
                animation_plan_json = json.dumps(job.animation_plan)
        
        return {
            "job_id": job.job_id,
            "status": job.status,  # Already a string
            "progress": job.progress,
            "message": job.message,
            "description": job.description,
            "duration_seconds": job.duration_seconds,
            "difficulty": job.difficulty,
            "language": job.language,
            "topic": job.topic,
            "animation_plan": animation_plan_json,
            "output_video_path": job.output_video_path,
            "output_url": job.output_url,
            "error_details": job.error_details,
            "created_at": job.created_at.isoformat() if job.created_at else None,
            "updated_at": datetime.utcnow().isoformat()
        }
    
    def _dict_to_job(self, row: tuple) -> VideoJob:
        """Convert database row to VideoJob"""
        return VideoJob(
            job_id=row[0],
            status=row[1],  # Already a string, no need for JobStatus enum
            progress=row[2] or 0.0,
            message=row[3] or "",
            description=row[4] or "",
            duration_seconds=row[5] or 60,
            difficulty=row[6] or "basic",
            language=row[7] or "en",
            topic=row[8] or "",
            animation_plan=json.loads(row[9]) if row[9] else None,
            output_video_path=row[10],
            output_url=row[11],
            error_details=row[12],
            created_at=datetime.fromisoformat(row[13]) if row[13] else None,
            updated_at=datetime.fromisoformat(row[14]) if row[14] else None
        )
    
    def create_job(self, job: VideoJob) -> None:
        """Create a new job"""
        with self._lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            job_dict = self._job_to_dict(job)
            
            cursor.execute("""
                INSERT INTO jobs (
                    job_id, status, progress, message, description,
                    duration_seconds, difficulty, language, topic,
                    animation_plan, output_video_path, output_url,
                    error_details, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                job_dict["job_id"], job_dict["status"], job_dict["progress"],
                job_dict["message"], job_dict["description"], job_dict["duration_seconds"],
                job_dict["difficulty"], job_dict["language"], job_dict["topic"],
                job_dict["animation_plan"], job_dict["output_video_path"],
                job_dict["output_url"], job_dict["error_details"],
                job_dict["created_at"], job_dict["updated_at"]
            ))
            
            conn.commit()
            conn.close()
    
    def get_job(self, job_id: str) -> Optional[VideoJob]:
        """Get a job by ID"""
        with self._lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM jobs WHERE job_id = ?", (job_id,))
            row = cursor.fetchone()
            
            conn.close()
            
            if row:
                return self._dict_to_job(row)
            return None
    
    def update_job(self, job_id: str, **fields) -> Optional[VideoJob]:
        """Update a job's fields"""
        with self._lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get current job
            cursor.execute("SELECT * FROM jobs WHERE job_id = ?", (job_id,))
            row = cursor.fetchone()
            
            if not row:
                conn.close()
                return None
            
            job = self._dict_to_job(row)
            
            # Update fields
            for field_name, field_value in fields.items():
                if hasattr(job, field_name):
                    setattr(job, field_name, field_value)
            
            # Save back to database
            job_dict = self._job_to_dict(job)
            
            cursor.execute("""
                UPDATE jobs SET
                    status = ?, progress = ?, message = ?,
                    animation_plan = ?, output_video_path = ?,
                    output_url = ?, error_details = ?, updated_at = ?
                WHERE job_id = ?
            """, (
                job_dict["status"], job_dict["progress"], job_dict["message"],
                job_dict["animation_plan"], job_dict["output_video_path"],
                job_dict["output_url"], job_dict["error_details"],
                job_dict["updated_at"], job_id
            ))
            
            conn.commit()
            conn.close()
            
            return job
    
    def delete_job(self, job_id: str) -> bool:
        """Delete a job"""
        with self._lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("DELETE FROM jobs WHERE job_id = ?", (job_id,))
            deleted = cursor.rowcount > 0
            
            conn.commit()
            conn.close()
            
            return deleted
    
    def list_all_jobs(self) -> list[VideoJob]:
        """List all jobs"""
        with self._lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM jobs ORDER BY created_at DESC")
            rows = cursor.fetchall()
            
            conn.close()
            
            return [self._dict_to_job(row) for row in rows]
    
    def get_job_count(self) -> int:
        """Get total job count"""
        with self._lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*) FROM jobs")
            count = cursor.fetchone()[0]
            
            conn.close()
            
            return count
    
    def clear_all_jobs(self) -> None:
        """Clear all jobs (for testing)"""
        with self._lock:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("DELETE FROM jobs")
            
            conn.commit()
            conn.close()


# Global persistent store instance
_persistent_store = PersistentJobStore()


# Public API functions (same interface as jobs_store.py)
def create_job(job: VideoJob) -> None:
    """Create a new job in the persistent store"""
    _persistent_store.create_job(job)


def get_job(job_id: str) -> Optional[VideoJob]:
    """Get a job by ID from the persistent store"""
    return _persistent_store.get_job(job_id)


def update_job(job_id: str, **fields) -> Optional[VideoJob]:
    """Update a job in the persistent store"""
    return _persistent_store.update_job(job_id, **fields)


def delete_job(job_id: str) -> bool:
    """Delete a job from the persistent store"""
    return _persistent_store.delete_job(job_id)


def list_all_jobs() -> list[VideoJob]:
    """List all jobs from the persistent store"""
    return _persistent_store.list_all_jobs()


def get_job_count() -> int:
    """Get job count from the persistent store"""
    return _persistent_store.get_job_count()


def clear_all_jobs() -> None:
    """Clear all jobs from the persistent store"""
    _persistent_store.clear_all_jobs()
