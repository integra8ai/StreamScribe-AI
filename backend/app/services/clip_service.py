"""
Clip service for handling clip-related business logic
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc
from fastapi import HTTPException
from datetime import datetime
import logging
import os
import uuid

from ..models import Clip, ClipStatus, Stream
from ..schemas.clip import ClipCreate, ClipResponse, ClipUpdate, ClipExportRequest

logger = logging.getLogger(__name__)

class ClipService:
    """Service for clip-related operations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def list_clips(self, stream_id: int, limit: int = 100, offset: int = 0) -> List[ClipResponse]:
        """
        List clips for a specific stream
        """
        try:
            # Verify stream exists
            stream = self.db.query(Stream).filter(Stream.id == stream_id).first()
            if not stream:
                raise HTTPException(
                    status_code=404,
                    detail=f"Stream with ID {stream_id} not found"
                )
            
            clips = self.db.query(Clip).filter(
                Clip.stream_id == stream_id
            ).order_by(desc(Clip.score), desc(Clip.created_at)).offset(offset).limit(limit).all()
            
            return [
                self._clip_to_response(clip)
                for clip in clips
            ]
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error listing clips for stream {stream_id}: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to list clips: {str(e)}"
            )
    
    async def get_clip(self, clip_id: int) -> ClipResponse:
        """
        Get a specific clip by ID
        """
        try:
            clip = self.db.query(Clip).filter(Clip.id == clip_id).first()
            
            if not clip:
                raise HTTPException(
                    status_code=404,
                    detail=f"Clip with ID {clip_id} not found"
                )
            
            return self._clip_to_response(clip)
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error getting clip {clip_id}: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to get clip: {str(e)}"
            )
    
    async def create_clip(self, clip_data: ClipCreate) -> ClipResponse:
        """
        Create a new clip
        """
        try:
            # Verify stream exists
            stream = self.db.query(Stream).filter(Stream.id == clip_data.stream_id).first()
            if not stream:
                raise HTTPException(
                    status_code=404,
                    detail=f"Stream with ID {clip_data.stream_id} not found"
                )
            
            # Calculate duration
            duration = clip_data.end_time - clip_data.start_time
            
            if duration <= 0:
                raise HTTPException(
                    status_code=400,
                    detail="End time must be greater than start time"
                )
            
            # Create clip
            clip = Clip(
                stream_id=clip_data.stream_id,
                start_time=clip_data.start_time,
                end_time=clip_data.end_time,
                duration=duration,
                title=clip_data.title,
                description=clip_data.description,
                score=clip_data.score,
                metadata=clip_data.metadata or {}
            )
            
            self.db.add(clip)
            self.db.commit()
            self.db.refresh(clip)
            
            logger.info(f"Created clip: {clip.id} for stream {clip_data.stream_id}")
            
            return self._clip_to_response(clip)
            
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating clip: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to create clip: {str(e)}"
            )
    
    async def update_clip(self, clip_id: int, clip_update: ClipUpdate) -> ClipResponse:
        """
        Update a clip
        """
        try:
            clip = self.db.query(Clip).filter(Clip.id == clip_id).first()
            
            if not clip:
                raise HTTPException(
                    status_code=404,
                    detail=f"Clip with ID {clip_id} not found"
                )
            
            # Update fields if provided
            update_data = clip_update.dict(exclude_unset=True)
            for field, value in update_data.items():
                setattr(clip, field, value)
            
            self.db.commit()
            self.db.refresh(clip)
            
            logger.info(f"Updated clip: {clip_id}")
            
            return self._clip_to_response(clip)
            
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating clip {clip_id}: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to update clip: {str(e)}"
            )
    
    async def delete_clip(self, clip_id: int) -> Dict[str, str]:
        """
        Delete a clip
        """
        try:
            clip = self.db.query(Clip).filter(Clip.id == clip_id).first()
            
            if not clip:
                raise HTTPException(
                    status_code=404,
                    detail=f"Clip with ID {clip_id} not found"
                )
            
            # Clean up files if they exist
            if clip.video_path and os.path.exists(clip.video_path):
                try:
                    os.remove(clip.video_path)
                except Exception as e:
                    logger.warning(f"Could not delete video file {clip.video_path}: {str(e)}")
            
            if clip.thumbnail_path and os.path.exists(clip.thumbnail_path):
                try:
                    os.remove(clip.thumbnail_path)
                except Exception as e:
                    logger.warning(f"Could not delete thumbnail file {clip.thumbnail_path}: {str(e)}")
            
            if clip.subtitle_path and os.path.exists(clip.subtitle_path):
                try:
                    os.remove(clip.subtitle_path)
                except Exception as e:
                    logger.warning(f"Could not delete subtitle file {clip.subtitle_path}: {str(e)}")
            
            self.db.delete(clip)
            self.db.commit()
            
            logger.info(f"Deleted clip: {clip_id}")
            
            return {"message": f"Clip {clip_id} deleted successfully"}
            
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting clip {clip_id}: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to delete clip: {str(e)}"
            )
    
    async def export_clip(self, clip_id: int, export_request: ClipExportRequest = None) -> Dict[str, Any]:
        """
        Export a clip as MP4 with optional SRT subtitles
        """
        try:
            if export_request is None:
                export_request = ClipExportRequest()
            
            clip = self.db.query(Clip).filter(Clip.id == clip_id).first()
            
            if not clip:
                raise HTTPException(
                    status_code=404,
                    detail=f"Clip with ID {clip_id} not found"
                )
            
            if clip.status != ClipStatus.COMPLETED:
                raise HTTPException(
                    status_code=400,
                    detail="Clip must be completed before export"
                )
            
            # Generate export paths
            clip_uuid = str(uuid.uuid4())
            export_dir = f"/storage/exports/{clip_id}"
            os.makedirs(export_dir, exist_ok=True)
            
            video_filename = f"clip_{clip_uuid}.{export_request.format}"
            subtitle_filename = f"clip_{clip_uuid}.srt" if export_request.include_subtitles else None
            
            export_info = {
                "clip_id": clip_id,
                "export_id": clip_uuid,
                "video_path": f"{export_dir}/{video_filename}",
                "subtitle_path": f"{export_dir}/{subtitle_filename}" if subtitle_filename else None,
                "format": export_request.format,
                "quality": export_request.quality,
                "include_transcript": export_request.include_transcript,
                "include_subtitles": export_request.include_subtitles,
                "created_at": datetime.utcnow().isoformat()
            }
            
            # In a real implementation, this would trigger the actual export process
            # For now, we'll simulate the export
            logger.info(f"Export initiated for clip {clip_id}: {export_info}")
            
            # Update clip status
            clip.status = ClipStatus.EXPORTED
            self.db.commit()
            
            return {
                "message": "Export initiated successfully",
                "export_info": export_info
            }
            
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error exporting clip {clip_id}: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to export clip: {str(e)}"
            )
    
    def _clip_to_response(self, clip: Clip) -> ClipResponse:
        """
        Convert Clip model to ClipResponse
        """
        return ClipResponse(
            id=clip.id,
            stream_id=clip.stream_id,
            start_time=clip.start_time,
            end_time=clip.end_time,
            duration=clip.duration,
            title=clip.title,
            description=clip.description,
            status=clip.status,
            score=clip.score,
            video_path=clip.video_path,
            thumbnail_path=clip.thumbnail_path,
            transcript=clip.transcript,
            created_at=clip.created_at,
            updated_at=clip.updated_at,
            metadata=clip.metadata
        )
    
    async def generate_clips_for_stream(self, stream_id: int, num_clips: int = 5) -> List[ClipResponse]:
        """
        Generate clips for a stream (placeholder for actual AI processing)
        """
        try:
            stream = self.db.query(Stream).filter(Stream.id == stream_id).first()
            if not stream:
                raise HTTPException(
                    status_code=404,
                    detail=f"Stream with ID {stream_id} not found"
                )
            
            # This is a placeholder for actual AI-powered clip generation
            # In the real implementation, this would use the AI models to:
            # 1. Analyze the stream for highlight moments
            # 2. Score segments based on excitement, chat activity, etc.
            # 3. Generate optimal clip boundaries
            
            generated_clips = []
            
            for i in range(num_clips):
                # Simulate different highlight moments
                start_time = 60 + (i * 300)  # Every 5 minutes
                end_time = start_time + stream.clip_duration
                
                clip = Clip(
                    stream_id=stream_id,
                    start_time=start_time,
                    end_time=end_time,
                    duration=stream.clip_duration,
                    title=f"Highlight {i+1}",
                    description=f"Auto-generated highlight moment {i+1}",
                    score=70 + (i * 5),  # Varying scores
                    status=ClipStatus.COMPLETED,
                    metadata={
                        "generated": True,
                        "ai_score": 70 + (i * 5),
                        "processing_time": 2.5
                    }
                )
                
                self.db.add(clip)
                generated_clips.append(clip)
            
            self.db.commit()
            for clip in generated_clips:
                self.db.refresh(clip)
            
            logger.info(f"Generated {len(generated_clips)} clips for stream {stream_id}")
            
            return [self._clip_to_response(clip) for clip in generated_clips]
            
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error generating clips for stream {stream_id}: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to generate clips: {str(e)}"
            )