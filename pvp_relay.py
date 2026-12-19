import asyncio
import json
import os
import websockets

ROOMS = {}  # room_code -> set of websockets

async def handler(websocket):
    room = None
    try:
        async for raw in websocket:
            data = json.loads(raw)
            msg_type = data.get("type")
            if msg_type == "join":
                room = str(data.get("room", "default")).strip() or "default"
                ROOMS.setdefault(room, set()).add(websocket)
                await websocket.send(json.dumps({"type": "joined", "room": room, "peers": len(ROOMS[room])}))
                for peer in list(ROOMS[room]):
                    if peer is not websocket:
                        try:
                            await peer.send(json.dumps({"type": "peer_joined", "peers": len(ROOMS[room])}))
                        except Exception:
                            pass
            elif msg_type in ("cmd", "sync_state", "ping") and room in ROOMS:
                for peer in list(ROOMS[room]):
                    if peer is not websocket:
                        try:
                            await peer.send(raw)
                        except Exception:
                            pass
    finally:
        if room and room in ROOMS:
            ROOMS[room].discard(websocket)
            if not ROOMS[room]:
                ROOMS.pop(room, None)

async def main():
    port = int(os.environ.get("PORT", "8765"))
    async with websockets.serve(handler, "0.0.0.0", port):
        print(f"PvP WebSocket relay running on ws://0.0.0.0:{port}")
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
