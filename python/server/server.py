
import asyncio
import websockets


async def handler(websocket):
    print("Godot connected!")

    async for message in websocket:
        print("Godot:", message)

        await websocket.send("Hello from Python!")


async def main():
    async with websockets.serve(
        handler,
        "127.0.0.1",
        8765
    ):
        print("WebSocket server started!")
        await asyncio.Future()


asyncio.run(main())

