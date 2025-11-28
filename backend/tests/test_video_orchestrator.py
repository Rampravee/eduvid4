"""
Tests for the video orchestrator.

Tests the complete pipeline from request to rendered video.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
import tempfile

from app.models import VideoRequest, AnimationPlan, SceneInstruction, AnimationObject, AnimationAction
from app.services.video_orchestrator import process_video_job, estimate_render_time
from app.storage import jobs_store
from app.config import Settings


class TestVideoOrchestrator:
    """Test suite for video orchestrator."""
    
    def setup_method(self):
        """Clear job store before each test."""
        jobs_store.clear_all_jobs()
    
    def teardown_method(self):
        """Clear job store after each test."""
        jobs_store.clear_all_jobs()
    
    @patch('app.services.video_orchestrator.LLMClient')
    @patch('app.services.video_orchestrator.render_animation_plan')
    def test_process_video_job_success(self, mock_render, mock_llm_class):
        """Test successful video job processing."""
        # Setup mocks
        job_id = "test_job_123"
        
        # Create a simple plan to return
        obj = AnimationObject(id="obj1", type="circle", params={})
        action = AnimationAction(
            id="act1",
            target_object_id="obj1",
            action_type="create",
            params={},
            start_time=0.0,
            end_time=2.0
        )
        scene = SceneInstruction(
            scene_id="s1",
            title="Test Scene",
            description="Test",
            start_time=0.0,
            end_time=10.0,
            objects=[obj],
            actions=[action]
        )
        test_plan = AnimationPlan(
            plan_id="plan1",
            description="Test plan",
            total_duration=10.0,
            scenes=[scene]
        )
        
        # Mock LLM client
        mock_llm_instance = Mock()
        mock_llm_instance.generate_plan_outline.return_value = '''
        {
            "scenes": [{
                "scene_id": "s1",
                "title": "Test",
                "description": "Test",
                "start_time": 0.0,
                "end_time": 10.0,
                "objects": [{"id": "obj1", "type": "circle", "params": {}}],
                "actions": [{
                    "id": "act1",
                    "target_object_id": "obj1",
                    "action_type": "create",
                    "params": {},
                    "start_time": 0.0,
                    "end_time": 2.0
                }]
            }]
        }
        '''
        mock_llm_class.return_value = mock_llm_instance
        
        # Mock render function to create a dummy file
        with tempfile.TemporaryDirectory() as tmpdir:
            output_file = Path(tmpdir) / "output.mp4"
            output_file.write_text("fake video content")
            mock_render.return_value = str(output_file)
            
            # Create request and settings
            request = VideoRequest(
                description="Test animation",
                duration_seconds=10
            )
            
            settings = Settings(OUTPUT_DIR=tmpdir)
            settings.ensure_directories()
            
            # Create initial job
            from app.models import VideoJob
            job = VideoJob(
                job_id=job_id,
                status="PENDING",
                progress=0.0,
                message="Job created"
            )
            jobs_store.create_job(job)
            
            # Process the job
            process_video_job(job_id, request, settings)
            
            # Verify job was completed
            final_job = jobs_store.get_job(job_id)
            
            assert final_job is not None
            assert final_job.status == "COMPLETED"
            assert final_job.progress == 1.0
            assert final_job.output_video_path is not None
            assert final_job.animation_plan is not None
    
    @patch('app.services.video_orchestrator.LLMClient')
    @patch('app.services.video_orchestrator.render_animation_plan')
    def test_process_video_job_render_failure(self, mock_render, mock_llm_class):
        """Test video job when rendering fails."""
        job_id = "test_job_fail"
        
        # Mock LLM to return valid plan
        mock_llm_instance = Mock()
        mock_llm_instance.generate_plan_outline.return_value = '''
        {
            "scenes": [{
                "scene_id": "s1",
                "title": "Test",
                "description": "Test",
                "start_time": 0.0,
                "end_time": 10.0,
                "objects": [{"id": "obj1", "type": "circle", "params": {}}],
                "actions": [{
                    "id": "act1",
                    "target_object_id": "obj1",
                    "action_type": "create",
                    "params": {},
                    "start_time": 0.0,
                    "end_time": 2.0
                }]
            }]
        }
        '''
        mock_llm_class.return_value = mock_llm_instance
        
        # Mock render to raise an error
        mock_render.side_effect = RuntimeError("Manim rendering failed")
        
        request = VideoRequest(
            description="Test animation",
            duration_seconds=10
        )
        
        with tempfile.TemporaryDirectory() as tmpdir:
            settings = Settings(OUTPUT_DIR=tmpdir)
            settings.ensure_directories()
            
            # Create initial job
            from app.models import VideoJob
            job = VideoJob(
                job_id=job_id,
                status="PENDING",
                progress=0.0,
                message="Job created"
            )
            jobs_store.create_job(job)
            
            # Process the job (should handle error)
            process_video_job(job_id, request, settings)
            
            # Verify job failed gracefully
            final_job = jobs_store.get_job(job_id)
            
            assert final_job is not None
            assert final_job.status == "FAILED"
            assert final_job.error_details is not None
            assert "Manim rendering failed" in final_job.error_details
    
    def test_estimate_render_time(self):
        """Test render time estimation."""
        # Create a simple plan
        scene = SceneInstruction(
            scene_id="s1",
            title="Test",
            description="Test",
            start_time=0.0,
            end_time=30.0,
            objects=[],
            actions=[]
        )
        plan = AnimationPlan(
            plan_id="plan1",
            description="Test",
            total_duration=30.0,
            scenes=[scene]
        )
        
        settings = Settings(MANIM_QUALITY="medium_quality")
        
        estimated_time = estimate_render_time(plan, settings)
        
        # Should be roughly 2x the duration for medium quality
        assert estimated_time > 0
        assert estimated_time > plan.total_duration  # At least longer than video
    
    def test_estimate_render_time_varies_by_quality(self):
        """Test that render time estimation varies by quality."""
        scene = SceneInstruction(
            scene_id="s1",
            title="Test",
            description="Test",
            start_time=0.0,
            end_time=30.0,
            objects=[],
            actions=[]
        )
        plan = AnimationPlan(
            plan_id="plan1",
            description="Test",
            total_duration=30.0,
            scenes=[scene]
        )
        
        low_settings = Settings(MANIM_QUALITY="low_quality")
        high_settings = Settings(MANIM_QUALITY="high_quality")
        
        low_time = estimate_render_time(plan, low_settings)
        high_time = estimate_render_time(plan, high_settings)
        
        # High quality should take longer
        assert high_time > low_time


class TestJobStoreIntegration:
    """Test job store integration with orchestrator."""
    
    def setup_method(self):
        """Clear job store before each test."""
        jobs_store.clear_all_jobs()
    
    def teardown_method(self):
        """Clear job store after each test."""
        jobs_store.clear_all_jobs()
    
    def test_job_progress_updates(self):
        """Test that job progress is updated throughout processing."""
        from app.models import VideoJob
        
        job_id = "progress_test"
        job = VideoJob(
            job_id=job_id,
            status="PENDING",
            progress=0.0,
            message="Initial"
        )
        jobs_store.create_job(job)
        
        # Simulate progress updates
        jobs_store.update_job(job_id, progress=0.25, message="Parsing")
        job = jobs_store.get_job(job_id)
        assert job.progress == 0.25
        
        jobs_store.update_job(job_id, progress=0.50, message="Rendering")
        job = jobs_store.get_job(job_id)
        assert job.progress == 0.50
        
        jobs_store.update_job(job_id, status="COMPLETED", progress=1.0)
        job = jobs_store.get_job(job_id)
        assert job.status == "COMPLETED"
        assert job.progress == 1.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
