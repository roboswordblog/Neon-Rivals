
import asyncio
import json
import websockets


async def handler(websocket):
    print("Godot connected!")

    async for message in websocket:
        data = json.loads(message)

        if data["type"] == "game_state":

            blocks = data["blocks"]
            players = data["players"]

            print("\n--- GAME STATE ---")

            print("Total blocks:", len(blocks))

            print("\nBlock coordinates:")
            for block in blocks:
                print(f"X: {block['x']}, Y: {block['y']}")

            print("\nPlayer positions:")

            for name, position in players.items():
                print(
                    f"{name}: "
                    f"X={position['x']}, "
                    f"Y={position['y']}"
                )


async def main():
    async with websockets.serve(
        handler,
        "127.0.0.1",
        8765
    ):
        print("WebSocket server started!")
        await asyncio.Future()


asyncio.run(main())
