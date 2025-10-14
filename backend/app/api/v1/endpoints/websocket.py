"""
WebSocket endpoints for real-time updates
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from typing import List, Dict, Any
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

router = APIRouter()

class ConnectionManager:
    """Manages WebSocket connections"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.user_connections: Dict[str, List[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, user_id: str = None):
        """Accept a new WebSocket connection"""
        await websocket.accept()
        self.active_connections.append(websocket)
        
        if user_id:
            if user_id not in self.user_connections:
                self.user_connections[user_id] = []
            self.user_connections[user_id].append(websocket)
        
        logger.info(f"WebSocket connected. Total connections: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket, user_id: str = None):
        """Remove a WebSocket connection"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        
        if user_id and user_id in self.user_connections:
            if websocket in self.user_connections[user_id]:
                self.user_connections[user_id].remove(websocket)
            if not self.user_connections[user_id]:
                del self.user_connections[user_id]
        
        logger.info(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")
    
    async def send_personal_message(self, message: str, websocket: WebSocket):
        """Send a message to a specific WebSocket"""
        try:
            await websocket.send_text(message)
        except Exception as e:
            logger.error(f"Error sending personal message: {e}")
    
    async def send_to_user(self, message: str, user_id: str):
        """Send a message to all connections for a specific user"""
        if user_id in self.user_connections:
            for websocket in self.user_connections[user_id]:
                try:
                    await websocket.send_text(message)
                except Exception as e:
                    logger.error(f"Error sending message to user {user_id}: {e}")
    
    async def broadcast(self, message: str):
        """Broadcast a message to all active connections"""
        for websocket in self.active_connections:
            try:
                await websocket.send_text(message)
            except Exception as e:
                logger.error(f"Error broadcasting message: {e}")
    
    async def send_entity_update(self, entity_type: str, entity_id: str, action: str, data: Dict[str, Any]):
        """Send an entity update to all connections"""
        message = {
            "type": "entity_update",
            "entity_type": entity_type,
            "entity_id": entity_id,
            "action": action,  # created, updated, deleted
            "data": data,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        await self.broadcast(json.dumps(message))
    
    async def send_timeline_update(self, timeline_data: Dict[str, Any]):
        """Send timeline update to all connections"""
        message = {
            "type": "timeline_update",
            "data": timeline_data,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        await self.broadcast(json.dumps(message))
    
    async def send_ai_suggestion(self, suggestion_type: str, data: Dict[str, Any], user_id: str = None):
        """Send AI suggestion to specific user or broadcast"""
        message = {
            "type": "ai_suggestion",
            "suggestion_type": suggestion_type,
            "data": data,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        if user_id:
            await self.send_to_user(json.dumps(message), user_id)
        else:
            await self.broadcast(json.dumps(message))


# Global connection manager
manager = ConnectionManager()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, user_id: str = None):
    """Main WebSocket endpoint"""
    await manager.connect(websocket, user_id)
    
    try:
        while True:
            # Receive and echo messages
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Handle different message types
            if message.get("type") == "ping":
                await manager.send_personal_message(
                    json.dumps({"type": "pong", "timestamp": datetime.utcnow().isoformat()}),
                    websocket
                )
            elif message.get("type") == "subscribe":
                # Handle subscription to specific entity types
                entity_types = message.get("entity_types", [])
                # Store subscription preferences (simplified)
                logger.info(f"User {user_id} subscribed to: {entity_types}")
            else:
                # Echo back unknown messages
                await manager.send_personal_message(data, websocket)
                
    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket, user_id)


@router.websocket("/ws/{user_id}")
async def websocket_endpoint_with_user(websocket: WebSocket, user_id: str):
    """WebSocket endpoint with user ID"""
    await websocket_endpoint(websocket, user_id)