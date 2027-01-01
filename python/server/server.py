
import asyncio
import json
import random
import time
import websockets


ACTIONS = ["left", "right", "stop", "jump"]


async def handler(websocket):
    print("Godot connected!")

    last_action_time = 0

    async for message in websocket:
        try:
            data = json.loads(message)

            if data.get("type") != "game_state":
                continue

            blocks = data["blocks"]
            players = data["players"]

            current_time = time.monotonic()

            if current_time - last_action_time >= 0.5:

                nova_action = random.choice(ACTIONS)
                havoc_action = random.choice(ACTIONS)

                response = {
                    "type": "action",
                    "players": {
                        "nova": nova_action,
                        "havoc": havoc_action
                    }
                }

                await websocket.send(json.dumps(response))

                last_action_time = current_time

                print("\n--- GAME STATE ---")
                print("Map tiles:", len(blocks))

                for name, position in players.items():
                    print(
                        f"{name}: "
                        f"X={position['x']:.1f}, "
                        f"Y={position['y']:.1f}"
                    )

                print("Nova action:", nova_action)
                print("Havoc action:", havoc_action)

        except (json.JSONDecodeError, KeyError, TypeError) as error:
            print("Invalid game state:", error)


async def main():
    async with websockets.serve(
        handler,
        "127.0.0.1",
        8765
    ):
        print("RL Python server started!")
        await asyncio.Future()


asyncio.run(main())
