import torch
import torch.nn as nn
import copy

import random
from collections import deque


class DQN(nn.Module):
    def __init__(self, input_size, output_size=4):
        super(DQN, self).__init__()

        self.network = nn.Sequential(
            nn.Linear(input_size, 128),
            nn.ReLU(),

            nn.Linear(128, 128),
            nn.ReLU(),

            nn.Linear(128, output_size)
        )

    def forward(self, state):
        return self.network(state)


policy_net = DQN(input_size=100)
target_net = copy.deepcopy(policy_net)

target_net.eval()

optimizer = torch.optim.Adam(
    policy_net.parameters(),
    lr=0.001
)


class ReplayBuffer:
    def __init__(self, capacity=10000):
        self.buffer = deque(maxlen=capacity)

    def add(self, state, action, reward, next_state, done):
        self.buffer.append(
            (state, action, reward, next_state, done)
        )

    def sample(self, batch_size):
        return random.sample(self.buffer, batch_size)

    def __len__(self):
        return len(self.buffer)

memory = ReplayBuffer()
BATCH_SIZE = 32
TARGET_UPDATE = 1000
training_steps = 0

def train():
    global training_steps

    if len(memory) < BATCH_SIZE:
        return

    batch = memory.sample(BATCH_SIZE)

    states, actions, rewards, next_states, dones = zip(*batch)

    states = torch.tensor(states, dtype=torch.float32)
    actions = torch.tensor(actions, dtype=torch.long)
    rewards = torch.tensor(rewards, dtype=torch.float32)
    next_states = torch.tensor(next_states, dtype=torch.float32)
    dones = torch.tensor(dones, dtype=torch.float32)

    q_values = policy_net(states)

    current_q = q_values.gather(
        1,
        actions.unsqueeze(1)
    ).squeeze(1)

    gamma = 0.99

    with torch.no_grad():
        next_q = target_net(next_states)

        max_next_q = next_q.max(dim=1)[0]

        target_q = rewards + gamma * max_next_q * (1 - dones)
    loss = nn.functional.mse_loss(current_q, target_q)
    optimizer.zero_grad()

    loss.backward()

    optimizer.step()
    training_steps += 1

    if training_steps % TARGET_UPDATE == 0:
        target_net.load_state_dict(policy_net.state_dict())

    return loss.item()


ACTIONS = ["left", "right", "stop", "jump"]

epsilon = 1.0
EPSILON_MIN = 0.05
EPSILON_DECAY = 0.995


def select_action(state):
    global epsilon

    if random.random() < epsilon:
        return random.randrange(4)

    state = torch.tensor(
        state,
        dtype=torch.float32
    ).unsqueeze(0)

    with torch.no_grad():
        q_values = policy_net(state)

    return q_values.argmax(dim=1).item()

def decay_epsilon():
    global epsilon

    epsilon = max(
        EPSILON_MIN,
        epsilon * EPSILON_DECAY
    )

import numpy as np


def encode_state(blocks, nova, havoc, player, tile_size=32):
    grid = np.zeros((4, 15, 15), dtype=np.float32)

    center_x = int(nova["x"] // tile_size)
    center_y = int(nova["y"] // tile_size)

    start_x = center_x - 7
    start_y = center_y - 7

    for block in blocks:
        tile_x = int(block["x"] // tile_size)
        tile_y = int(block["y"] // tile_size)

        local_x = tile_x - start_x
        local_y = tile_y - start_y

        if 0 <= local_x < 15 and 0 <= local_y < 15:
            grid[0, local_y, local_x] = 1

    entities = [
        (1, nova),
        (2, havoc),
        (3, player)
    ]

    for channel, entity in entities:
        tile_x = int(entity["x"] // tile_size)
        tile_y = int(entity["y"] // tile_size)

        local_x = tile_x - start_x
        local_y = tile_y - start_y

        if 0 <= local_x < 15 and 0 <= local_y < 15:
            grid[channel, local_y, local_x] = 1

    return grid.flatten()