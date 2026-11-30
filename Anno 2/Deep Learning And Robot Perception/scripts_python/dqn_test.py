import argparse
import copy
import os
import random
import time
from collections import deque

import gymnasium as gym
import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn.functional as F
from torch import nn
from torch.utils.tensorboard import SummaryWriter
from dqn_cartpole import QNetwork, ReplayBuffer, record_video

HERE = os.path.dirname(os.path.abspath(__file__))

class NoisyObservation(gym.ObservationWrapper):
    """Adds Gaussian noise with standard deviation std to every observation."""

    def __init__(self, env, std):
        super().__init__(env)
        self.std = std

    def observation(self, obs):
        return (obs + self.np_random.normal(0, self.std, size=obs.shape)).astype(np.float32)



def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--env", type=str, default="CartPole-v1")
    parser.add_argument("--buffer_size", type=int, default=10000)
    args = parser.parse_args()
    
    file_path = os.path.join(HERE, f"dqn_{args.env}.pth")
    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)
    
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    noisy_env = NoisyObservation(gym.make(args.env), std=0.1)
    env = gym.wrappers.RecordEpisodeStatistics(noisy_env)
    env.action_space.seed(args.seed)
    
    model = torch.load(file_path, map_location=device)
    q_net = QNetwork(model["obs_dim"], model["n_actions"]).to(device)
    target_net = copy.deepcopy(q_net)                 # same architecture and same initial weights
    target_net.requires_grad_(False)                  # it is never trained by the optimizer, only by soft_update
    optimizer = torch.optim.Adam(q_net.parameters(), lr=args.lr)
    buffer = ReplayBuffer(args.buffer_size)
    record_video(q_net, args.env, device, os.path.join(HERE, "videos"))

if __name__ == "__main__":
    main()