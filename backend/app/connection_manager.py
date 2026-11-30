
from fastapi import WebSocket


class ConnectionManager:

    def __init__(self):
        self.active_connections = {}

    async def connect(self, user_id: str, websocket: WebSocket):
        await websocket.accept()

        self.active_connections[user_id] = websocket

        # Notify other connected users
        await self.broadcast_status(user_id, "online")

    async def disconnect(self, user_id: str):
        if user_id in self.active_connections:
            del self.active_connections[user_id]

            # Notify other connected users
            await self.broadcast_status(user_id, "offline")

    def is_online(self, user_id: str) -> bool:
        return user_id in self.active_connections

    def get_online_users(self):
        return list(self.active_connections.keys())

    async def broadcast_status(self, user_id: str, status: str):

        message = {
            "type": "user_status",
            "user_id": user_id,
            "status": status
        }

        for connected_user_id, websocket in list(
            self.active_connections.items()
        ):

            # Do not send status to the same user
            if connected_user_id != user_id:

                try:
                    await websocket.send_json(message)
                except Exception:
                    pass

    async def send_personal_message(
        self,
        message: str,
        user_id: str
    ):
        websocket = self.active_connections.get(user_id)

        if websocket:
            await websocket.send_text(message)
            return True

        return False


manager = ConnectionManager()

