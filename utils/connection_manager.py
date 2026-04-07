from fastapi import WebSocket
from typing import DefaultDict
from collections import defaultdict


class ConnectionManager:
    """
    Manages WebSocket connections grouped by groupId (rooms).
    One singleton instance is shared across the app.
    """

    def __init__(self):
        # groupId -> list of active WebSocket connections
        self.rooms: DefaultDict[int, list[WebSocket]] = defaultdict(list)

    async def connect(self, groupId: int, websocket: WebSocket):
        await websocket.accept()
        self.rooms[groupId].append(websocket)

    def disconnect(self, groupId: int, websocket: WebSocket):
        self.rooms[groupId].remove(websocket)
        if not self.rooms[groupId]:
            del self.rooms[groupId]

    async def broadcast(self, groupId: int, data: dict):
        """Send a JSON payload to every connected socket in the room."""
        for connection in self.rooms.get(groupId, []):
            await connection.send_json(data)

    async def send_personal(self, websocket: WebSocket, data: dict):
        """Send a JSON payload to a single socket (e.g. for error feedback)."""
        await websocket.send_json(data)


# App-wide singleton — imported by router and service
manager = ConnectionManager()
