from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from typing import List, Optional
from sqlalchemy.orm import Session
from app.dependencies import get_db
from app.schemas.stream import StreamCreate, StreamResponse, StreamUpdate
from app.schemas.clip import ClipCreate, ClipResponse, ClipUpdate
from app.schemas.summary import SummaryResponse, SummaryCreate
from app.services.stream_service import StreamService
from app.services.clip_service import ClipService
from app.services.summary_service import SummaryService

router = APIRouter()

@router.post("/streams", response_model=StreamResponse)
async def create_stream(stream: StreamCreate, db: Session = Depends(get_db)):
    """Create a new stream for processing"""
    stream_service = StreamService(db)
    return await stream_service.create_stream(stream)

@router.get("/streams", response_model=List[StreamResponse])
async def list_streams(db: Session = Depends(get_db)):
    """List all streams"""
    stream_service = StreamService(db)
    return await stream_service.list_streams()

@router.get("/streams/{stream_id}", response_model=StreamResponse)
async def get_stream(stream_id: int, db: Session = Depends(get_db)):
    """Get a specific stream by ID"""
    stream_service = StreamService(db)
    return await stream_service.get_stream(stream_id)

@router.put("/streams/{stream_id}", response_model=StreamResponse)
async def update_stream(stream_id: int, stream_update: StreamUpdate, db: Session = Depends(get_db)):
    """Update a stream"""
    stream_service = StreamService(db)
    return await stream_service.update_stream(stream_id, stream_update)

@router.delete("/streams/{stream_id}")
async def delete_stream(stream_id: int, db: Session = Depends(get_db)):
    """Delete a stream"""
    stream_service = StreamService(db)
    return await stream_service.delete_stream(stream_id)

@router.post("/streams/{stream_id}/process")
async def process_stream(stream_id: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """Start processing a stream"""
    stream_service = StreamService(db)
    return await stream_service.start_processing(stream_id, background_tasks)

@router.get("/streams/{stream_id}/clips", response_model=List[ClipResponse])
async def list_clips(stream_id: int, db: Session = Depends(get_db)):
    """List clips for a stream"""
    clip_service = ClipService(db)
    return await clip_service.list_clips(stream_id)

@router.put("/clips/{clip_id}", response_model=ClipResponse)
async def update_clip(clip_id: int, clip_update: ClipUpdate, db: Session = Depends(get_db)):
    """Update a clip"""
    clip_service = ClipService(db)
    return await clip_service.update_clip(clip_id, clip_update)

@router.get("/streams/{stream_id}/summary", response_model=SummaryResponse)
async def get_summary(stream_id: int, db: Session = Depends(get_db)):
    """Get the summary for a stream"""
    summary_service = SummaryService(db)
    return await summary_service.get_summary(stream_id)

@router.post("/streams/{stream_id}/summary")
async def create_summary(stream_id: int, summary_data: SummaryCreate, db: Session = Depends(get_db)):
    """Create or update the summary for a stream"""
    summary_service = SummaryService(db)
    return await summary_service.create_summary(stream_id, summary_data)

@router.post("/export/clip/{clip_id}")
async def export_clip(clip_id: int, db: Session = Depends(get_db)):
    """Export a clip as MP4 with SRT captions"""
    clip_service = ClipService(db)
    return await clip_service.export_clip(clip_id)

@router.post("/notify/discord/{stream_id}")
async def notify_discord(stream_id: int, db: Session = Depends(get_db)):
    """Send a summary notification to Discord"""
    summary_service = SummaryService(db)
    return await summary_service.send_to_discord(stream_id)