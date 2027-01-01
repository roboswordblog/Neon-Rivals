import torch
import torch.nn as nn


class DQN(nn.Module):
    def __init__(self, input_size, output_size=4):
        super(DQN, self).__init__()
        self.network = torch.Sequential(
            nn.Linear(input_size, 128),
            nn.ReLU(),

            nn.Linear(128, 128),
            nn.ReLU(),

            nn.Linear(128, output_size)
        )


    def forward(self, state):
        return self.network(state)