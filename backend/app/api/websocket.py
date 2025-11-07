import asyncio
import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, List
import uuid

# Store active connections
connections: Dict[str, WebSocket] = {}
# Store subscribers by stream ID
stream_subscribers: Dict[int, List[str]] = {}

router = APIRouter()

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    # Generate a unique connection ID
    connection_id = str(uuid.uuid4())
    
    # Accept connection
    await websocket.accept()
    
    # Store the connection
    connections[connection_id] = websocket
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Handle subscription to stream updates
            if message.get("action") == "subscribe":
                stream_id = message.get("streamId")
                if stream_id:
                    # Add connection to stream subscribers
                    if stream_id not in stream_subscribers:
                        stream_subscribers[stream_id] = []
                    
                    stream_subscribers[stream_id].append(connection_id)
                    
                    # Confirm subscription
                    await websocket.send_text(json.dumps({
                        "action": "subscribed",
                        "streamId": stream_id
                    }))
            
            # Handle unsubscription
            elif message.get("action") == "unsubscribe":
                stream_id = message.get("streamId")
                if stream_id and stream_id in stream_subscribers:
                    if connection_id in stream_subscribers[stream_id]:
                        stream_subscribers[stream_id].remove(connection_id)
                    
                    # Confirm unsubscription
                    await websocket.send_text(json.dumps({
                        "action": "unsubscribed",
                        "streamId": stream_id
                    }))
    
    except WebSocketDisconnect:
        # Remove connection when disconnected
        if connection_id in connections:
            del connections[connection_id]
        
        # Remove from all stream subscribers
        for stream_id, subscribers in stream_subscribers.items():
            if connection_id in subscribers:
                subscribers.remove(connection_id)
    
    except Exception as e:
        print(f"WebSocket error: {e}")
        # Clean up on error
        if connection_id in connections:
            del connections[connection_id]

async def broadcast_to_stream(stream_id: int, message: dict):
    """Broadcast a message to all subscribers of a stream"""
    if stream_id in stream_subscribers:
        message_str = json.dumps(message)
        
        for connection_id in stream_subscribers[stream_id]:
            if connection_id in connections:
                try:
                    await connections[connection_id].send_text(message_str)
                except Exception as e:
                    print(f"Error sending to connection {connection_id}: {e}")
                    # Remove dead connection
                    del connections[connection_id]
                    stream_subscribers[stream_id].remove(connection_id)