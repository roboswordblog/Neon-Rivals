
import asyncio
import json
import random
import time
import websockets


ACTIONS = ["left", "right", "stop", "jump"]


async def handler(websocket):
    print("Godot connected!")

    async for message in websocket:
        data = json.loads(message)

        if data.get("type") != "game_state":
            continue

        blocks = data["blocks"]
        players = data["players"]

        state = encode_state(
            blocks,
            players["nova"],
            players["havoc"],
            players["player"]
        )

        action_index = select_action(state)
        action = ACTIONS[action_index]

        response = {
            "type": "action",
            "players": {
                "nova": action
            }
        }

        await websocket.send(json.dumps(response))

async def main():
    async with websockets.serve(
        handler,
        "127.0.0.1",
        8765
    ):
        print("RL Python server started!")
        await asyncio.Future()


asyncio.run(main())
