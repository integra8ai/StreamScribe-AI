"""
Stream service for handling stream-related business logic
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from fastapi import HTTPException, BackgroundTasks
from datetime import datetime
import logging

from ..models import Stream, StreamStatus, StreamPlatform
from ..schemas.stream import StreamCreate, StreamResponse, StreamUpdate
from ..api.websocket import broadcast_to_stream

logger = logging.getLogger(__name__)

class StreamService:
    """Service for stream-related operations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def create_stream(self, stream_data: StreamCreate) -> StreamResponse:
        """
        Create a new stream entry
        """
        try:
            # Check if stream with same URL already exists
            existing_stream = self.db.query(Stream).filter(
                Stream.url == stream_data.url
            ).first()
            
            if existing_stream:
                raise HTTPException(
                    status_code=400,
                    detail=f"Stream with URL {stream_data.url} already exists"
                )
            
            # Create new stream
            stream = Stream(
                title=stream_data.title,
                description=stream_data.description,
                platform=stream_data.platform,
                url=stream_data.url,
                streamer_name=stream_data.streamer_name,
                duration_minutes=stream_data.duration_minutes,
                max_clips=stream_data.max_clips,
                clip_duration=stream_data.clip_duration,
                settings=stream_data.settings or {}
            )
            
            self.db.add(stream)
            self.db.commit()
            self.db.refresh(stream)
            
            logger.info(f"Created stream: {stream.id} - {stream.title}")
            
            return StreamResponse(
                id=stream.id,
                title=stream.title,
                description=stream.description,
                platform=stream.platform,
                url=stream.url,
                streamer_name=stream.streamer_name,
                status=stream.status,
                duration_minutes=stream.duration_minutes,
                max_clips=stream.max_clips,
                clip_duration=stream.clip_duration,
                created_at=stream.created_at,
                updated_at=stream.updated_at,
                started_at=stream.started_at,
                completed_at=stream.completed_at,
                error_message=stream.error_message,
                settings=stream.settings
            )
            
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating stream: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to create stream: {str(e)}"
            )
    
    async def list_streams(self, limit: int = 100, offset: int = 0) -> List[StreamResponse]:
        """
        List all streams with pagination
        """
        try:
            streams = self.db.query(Stream).order_by(
                Stream.created_at.desc()
            ).offset(offset).limit(limit).all()
            
            return [
                StreamResponse(
                    id=stream.id,
                    title=stream.title,
                    description=stream.description,
                    platform=stream.platform,
                    url=stream.url,
                    streamer_name=stream.streamer_name,
                    status=stream.status,
                    duration_minutes=stream.duration_minutes,
                    max_clips=stream.max_clips,
                    clip_duration=stream.clip_duration,
                    created_at=stream.created_at,
                    updated_at=stream.updated_at,
                    started_at=stream.started_at,
                    completed_at=stream.completed_at,
                    error_message=stream.error_message,
                    settings=stream.settings
                )
                for stream in streams
            ]
            
        except Exception as e:
            logger.error(f"Error listing streams: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to list streams: {str(e)}"
            )
    
    async def get_stream(self, stream_id: int) -> StreamResponse:
        """
        Get a specific stream by ID
        """
        try:
            stream = self.db.query(Stream).filter(Stream.id == stream_id).first()
            
            if not stream:
                raise HTTPException(
                    status_code=404,
                    detail=f"Stream with ID {stream_id} not found"
                )
            
            return StreamResponse(
                id=stream.id,
                title=stream.title,
                description=stream.description,
                platform=stream.platform,
                url=stream.url,
                streamer_name=stream.streamer_name,
                status=stream.status,
                duration_minutes=stream.duration_minutes,
                max_clips=stream.max_clips,
                clip_duration=stream.clip_duration,
                created_at=stream.created_at,
                updated_at=stream.updated_at,
                started_at=stream.started_at,
                completed_at=stream.completed_at,
                error_message=stream.error_message,
                settings=stream.settings
            )
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error getting stream {stream_id}: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to get stream: {str(e)}"
            )
    
    async def update_stream(self, stream_id: int, stream_update: StreamUpdate) -> StreamResponse:
        """
        Update a stream
        """
        try:
            stream = self.db.query(Stream).filter(Stream.id == stream_id).first()
            
            if not stream:
                raise HTTPException(
                    status_code=404,
                    detail=f"Stream with ID {stream_id} not found"
                )
            
            # Update fields if provided
            update_data = stream_update.dict(exclude_unset=True)
            for field, value in update_data.items():
                setattr(stream, field, value)
            
            self.db.commit()
            self.db.refresh(stream)
            
            logger.info(f"Updated stream: {stream_id}")
            
            return StreamResponse(
                id=stream.id,
                title=stream.title,
                description=stream.description,
                platform=stream.platform,
                url=stream.url,
                streamer_name=stream.streamer_name,
                status=stream.status,
                duration_minutes=stream.duration_minutes,
                max_clips=stream.max_clips,
                clip_duration=stream.clip_duration,
                created_at=stream.created_at,
                updated_at=stream.updated_at,
                started_at=stream.started_at,
                completed_at=stream.completed_at,
                error_message=stream.error_message,
                settings=stream.settings
            )
            
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating stream {stream_id}: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to update stream: {str(e)}"
            )
    
    async def delete_stream(self, stream_id: int) -> Dict[str, str]:
        """
        Delete a stream
        """
        try:
            stream = self.db.query(Stream).filter(Stream.id == stream_id).first()
            
            if not stream:
                raise HTTPException(
                    status_code=404,
                    detail=f"Stream with ID {stream_id} not found"
                )
            
            if stream.status == StreamStatus.PROCESSING:
                raise HTTPException(
                    status_code=400,
                    detail="Cannot delete stream while processing"
                )
            
            self.db.delete(stream)
            self.db.commit()
            
            logger.info(f"Deleted stream: {stream_id}")
            
            return {"message": f"Stream {stream_id} deleted successfully"}
            
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting stream {stream_id}: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to delete stream: {str(e)}"
            )
    
    async def start_processing(self, stream_id: int, background_tasks: BackgroundTasks) -> Dict[str, str]:
        """
        Start processing a stream
        """
        try:
            stream = self.db.query(Stream).filter(Stream.id == stream_id).first()
            
            if not stream:
                raise HTTPException(
                    status_code=404,
                    detail=f"Stream with ID {stream_id} not found"
                )
            
            if stream.status == StreamStatus.PROCESSING:
                return {"message": f"Stream {stream_id} is already being processed"}
            
            # Update stream status to processing
            stream.status = StreamStatus.PROCESSING
            stream.started_at = datetime.utcnow()
            stream.retry_count += 1
            self.db.commit()
            
            # Broadcast status update
            await broadcast_to_stream(stream_id, {
                "action": "stream_status_update",
                "streamId": stream_id,
                "status": "processing",
                "timestamp": stream.started_at.isoformat()
            })
            
            # Add background task for processing
            background_tasks.add_task(self._process_stream, stream_id)
            
            logger.info(f"Started processing stream: {stream_id}")
            
            return {
                "message": f"Processing started for stream {stream_id}",
                "stream_id": stream_id,
                "status": "processing"
            }
            
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error starting processing for stream {stream_id}: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to start processing: {str(e)}"
            )
    
    async def _process_stream(self, stream_id: int):
        """
        Background task to process a stream
        """
        try:
            logger.info(f"Background processing started for stream: {stream_id}")
            
            # This would be replaced with actual processing logic
            # For now, we'll simulate processing
            await self._simulate_stream_processing(stream_id)
            
        except Exception as e:
            logger.error(f"Error in background processing for stream {stream_id}: {str(e)}")
            # Update stream status to failed
            stream = self.db.query(Stream).filter(Stream.id == stream_id).first()
            if stream:
                stream.status = StreamStatus.FAILED
                stream.error_message = str(e)
                self.db.commit()
                
                # Broadcast failure
                await broadcast_to_stream(stream_id, {
                    "action": "stream_status_update",
                    "streamId": stream_id,
                    "status": "failed",
                    "error": str(e),
                    "timestamp": datetime.utcnow().isoformat()
                })
    
    async def _simulate_stream_processing(self, stream_id: int):
        """
        Simulate stream processing for demonstration
        """
        import asyncio
        
        # Simulate processing steps
        steps = [
            ("downloading", 2),
            ("transcribing", 3),
            ("analyzing", 2),
            ("generating_clips", 3),
            ("creating_summary", 1)
        ]
        
        for step_name, duration in steps:
            logger.info(f"Stream {stream_id}: Processing step '{step_name}'")
            
            # Broadcast step update
            await broadcast_to_stream(stream_id, {
                "action": "processing_step",
                "streamId": stream_id,
                "step": step_name,
                "timestamp": datetime.utcnow().isoformat()
            })
            
            # Simulate work
            await asyncio.sleep(duration)
        
        # Mark as completed
        stream = self.db.query(Stream).filter(Stream.id == stream_id).first()
        if stream:
            stream.status = StreamStatus.COMPLETED
            stream.completed_at = datetime.utcnow()
            stream.error_message = None
            self.db.commit()
            
            # Broadcast completion
            await broadcast_to_stream(stream_id, {
                "action": "stream_status_update",
                "streamId": stream_id,
                "status": "completed",
                "timestamp": stream.completed_at.isoformat()
            })
        
        logger.info(f"Stream processing completed: {stream_id}")