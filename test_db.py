"""Test database creation"""
import sys
sys.path.insert(0, "backend")

from app.storage.persistent_store import PersistentJobStore
from app.models import VideoJob

print("Creating job store...")
try:
    store = PersistentJobStore()
    print(f"✓ Database created at: {store.db_path}")
    
    # Create a test job
    job = VideoJob(
        job_id="test-123",
        status="PENDING",
        description="Test job"
    )
    
    print("Creating test job...")
    store.create_job(job)
    print("✓ Job created")
    
    # Retrieve it
    retrieved = store.get_job("test-123")
    print(f"✓ Job retrieved: {retrieved.job_id} - {retrieved.status}")
    
    # Clean up
    store.delete_job("test-123")
    print("✓ Test completed successfully")
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
