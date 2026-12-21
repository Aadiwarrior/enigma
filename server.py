import asyncio
import json
import os
import websockets

ROOMS = {}  # room_code -> set of connected websockets


async def handler(ws):
    room = None
    try:
        async for raw in ws:
            msg = json.loads(raw)
            kind = msg.get("type")

            if kind == "join":
                room = str(msg.get("room", "ALPHA")).strip().upper()
                ROOMS.setdefault(room, set()).add(ws)
                for peer in list(ROOMS[room]):
                    if peer is not ws:
                        await peer.send(json.dumps({"type": "system", "text": "PEER JOINED"}))

            elif kind == "msg" and room:
                payload = json.dumps({"type": "msg", "cipher": msg.get("cipher", "")})
                for peer in list(ROOMS.get(room, ())):
                    if peer is not ws:
                        await peer.send(payload)
    except (websockets.ConnectionClosed, json.JSONDecodeError):
        pass
    finally:
        if room and ws in ROOMS.get(room, ()):
            ROOMS[room].remove(ws)
            if not ROOMS[room]:
                del ROOMS[room]


async def main():
    port = int(os.environ.get("PORT", "8765"))
    async with websockets.serve(handler, "0.0.0.0", port):
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
