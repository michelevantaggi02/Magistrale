"""RL LAB 1 — Exercise: a Deep Q-Network (DQN) that learns to balance CartPole.

"Human-level control through deep reinforcement learning" (Mnih et al., 2015): approximate the action-value function
Q(s, a) with a neural network, and make Q-learning stable with two tricks, an experience REPLAY BUFFER and a TARGET
NETWORK.

Everything is ready: the environment, the Q-network, the exploration schedule, the training loop, the evaluation of
the greedy policy and the TensorBoard logging (see gym_tools.ipynb for an explanation of each component). Your job is
to complete the TODOs:
    1. `ReplayBuffer.push` / `ReplayBuffer.sample`: store transitions and sample random mini-batches of tensors
    2. `select_action`:                             the epsilon-greedy policy
    3. `dqn_loss`:                                  the TD target (with the target network) and the Huber loss
    4. `soft_update`:                               move the target network towards the online network
Before training, the script checks each of them.

Requirements (once):
    pip install "gymnasium[classic-control]" moviepy

Run it with:
    python dqn_cartpole.py                          # train on CartPole-v1 (CPU is fine, a few minutes)
    python dqn_cartpole.py --tau 1 --target_every 500   # "hard" target updates, as in the original DQN paper
    python dqn_cartpole.py --env Acrobot-v1         # any environment with a Discrete action space
    python dqn_cartpole.py --watch                  # at the end, watch the trained agent in a window
    python dqn_cartpole.py --video                  # at the end, save a video of the trained agent in videos/

and follow the training with TensorBoard, from another terminal:
    tensorboard --logdir runs
"""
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

HERE = os.path.dirname(os.path.abspath(__file__))


# =============================================================================
# TODO 1: the replay buffer
# =============================================================================
class ReplayBuffer:
    """A fixed-size memory of transitions (obs, action, reward, next_obs, terminated).

    When it is full, the oldest transitions are thrown away: a deque with maxlen does exactly this (see
    gym_tools.ipynb §11). Sampling a random mini-batch breaks the correlation between consecutive transitions, and
    lets the agent learn many times from each experience.
    """

    def __init__(self, capacity):
        self.memory = deque(maxlen=capacity)

    def push(self, obs, action, reward, next_obs, terminated):
        """Store one transition. obs and next_obs are numpy arrays, action an int, reward a float, terminated a bool."""
        # TODO: append the transition to self.memory as a tuple (obs, action, reward, next_obs, terminated)
        self.memory.append((obs, action, reward, next_obs, terminated))

    def sample(self, batch_size, device="cpu"):
        """Sample batch_size random transitions and return them as 5 tensors on device:

            obs        (B, obs_dim) float32
            actions    (B,)         int64      (they will be used as indices, in dqn_loss)
            rewards    (B,)         float32
            next_obs   (B, obs_dim) float32
            terminated (B,)         float32    (1.0 if the episode ENDED in next_obs, else 0.0)
        """
        # TODO:
        #   1. pick batch_size random transitions from self.memory             (hint: random.sample)
        #   2. "transpose" the list of tuples into 5 tuples, one per field     (hint: zip(*batch))
        #   3. turn each field into a tensor with the right dtype, on device
        #      (hint: torch.as_tensor(np.array(field), dtype=..., device=device))
        batch = random.sample(self.memory, batch_size)
        obs, actions, rewards, next_obs, terminated = zip(*batch)
        obs = torch.as_tensor(np.array(obs), dtype=torch.float32, device=device)
        actions = torch.as_tensor(np.array(actions), dtype=torch.int64, device=device)
        rewards = torch.as_tensor(np.array(rewards), dtype=torch.float32, device=device)
        next_obs = torch.as_tensor(np.array(next_obs), dtype=torch.float32, device=device)
        terminated = torch.as_tensor(np.array(terminated, dtype=np.float32), dtype=torch.float32, device=device)
        return obs, actions, rewards, next_obs, terminated

    def __len__(self):
        return len(self.memory)


# =============================================================================
# TODO 2: the epsilon-greedy policy
# =============================================================================
def select_action(q_net, obs, epsilon, action_space, device="cpu"):
    """With probability epsilon a random action (explore), otherwise the greedy action argmax_a Q(obs, a) (exploit).

    obs is ONE observation (a numpy array of shape (obs_dim,)); returns the action as a python int.
    """
    # TODO:
    #   1. with probability epsilon return a random action              (hint: random.random() < epsilon,
    #                                                                           action_space.sample())
    #   2. otherwise, without tracking gradients (torch.no_grad()):
    #        - turn obs into a float32 tensor on device, with a batch dimension -> (1, obs_dim)
    #        - compute the Q-values with q_net                                  -> (1, n_actions)
    #        - return the index of the largest one as a python int              (hint: .argmax(dim=1).item())
    if random.random() < epsilon:
        return action_space.sample()
    else:
        with torch.no_grad():
            obs_tensor = torch.as_tensor(obs, dtype=torch.float32, device=device).unsqueeze(0)
            q_values = q_net(obs_tensor)
            return q_values.argmax(dim=1).item()


# =============================================================================
# TODO 3: the DQN loss
# =============================================================================
def dqn_loss(q_net, target_net, batch, gamma):
    """The loss of one DQN update on a mini-batch (obs, actions, rewards, next_obs, terminated).

    prediction: Q(s, a)                                  from q_net, only for the action that was actually taken
    target:     r + gamma * (1 - terminated) * max_a' Q_target(s', a')    from target_net, WITHOUT gradients
    loss:       Huber loss (F.smooth_l1_loss) between prediction and target
    """
    obs, actions, rewards, next_obs, terminated = batch
    # TODO:
    #   1. q_net(obs) is (B, n_actions): pick the value of the action taken                         -> (B,)
    #      (hint: .gather(1, actions.unsqueeze(1)).squeeze(1))
    #   2. with torch.no_grad(): the best Q-value of the next state according to target_net         -> (B,)
    #      (hint: .max(dim=1).values)
    #   3. the TD target: rewards + gamma * (1 - terminated) * (best next Q-value)                  -> (B,)
    #      (if the episode ended, there is no future: the target is just the reward)
    #   4. return F.smooth_l1_loss(prediction, target)
    q_values = q_net(obs)
    prediction = q_values.gather(1, actions.unsqueeze(1)).squeeze(1)
    with torch.no_grad():
        next_q_values = target_net(next_obs)
        best_next_q_values = next_q_values.max(dim=1).values
    target = rewards + gamma * (1 - terminated) * best_next_q_values
    return F.smooth_l1_loss(prediction, target)


# =============================================================================
# TODO 4: the target network update
# =============================================================================
def soft_update(target_net, online_net, tau):
    """Move every parameter of target_net towards the corresponding parameter of online_net ("Polyak averaging"):

        theta_target <- (1 - tau) * theta_target + tau * theta_online

    tau = 1 copies the online network ("hard update", as in the DQN paper); a small tau (e.g. 0.005) makes the target
    follow the online network slowly. Only target_net changes.
    """
    # TODO: with torch.no_grad(), for each pair of parameters (target_param, online_param) of the two networks
    #       (hint: zip(target_net.parameters(), online_net.parameters())), update target_param IN PLACE
    #       (hint: target_param.lerp_(online_param, tau), or target_param.mul_(1 - tau).add_(tau * online_param))
    with torch.no_grad():
        for target_param, online_param in zip(target_net.parameters(), online_net.parameters()):
            target_param.lerp_(online_param, tau)



# =============================================================================
# From here on everything is ready: you don't need to modify anything
# =============================================================================

# ----------------------------------------------------------------------------- the Q-network
class QNetwork(nn.Module):
    """An MLP from an observation to one Q-value per action: (B, obs_dim) -> (B, n_actions)."""

    def __init__(self, obs_dim, n_actions, hidden=128):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(obs_dim, hidden), nn.ReLU(),
                                 nn.Linear(hidden, hidden), nn.ReLU(),
                                 nn.Linear(hidden, n_actions))

    def forward(self, obs):
        return self.net(obs)


def linear_schedule(start, end, duration, step):
    """Goes linearly from start to end in duration steps, then stays at end (used for epsilon)."""
    return end + (start - end) * max(0.0, 1.0 - step / duration)


# ----------------------------------------------------------------------------- checks of the TODOs
def check_replay_buffer():
    random.seed(0)
    buffer = ReplayBuffer(capacity=3)
    for i in range(5):                                # 5 transitions in a buffer of 3: the first 2 must be dropped
        buffer.push(np.full(4, i, dtype=np.float32), i % 2, float(i), np.full(4, i + 1, dtype=np.float32), i == 4)
    if len(buffer) != 3:
        raise ValueError(f"ReplayBuffer: with capacity 3, after 5 push the length must be 3, got {len(buffer)}")
    batch = buffer.sample(3)
    if not isinstance(batch, (tuple, list)) or len(batch) != 5:
        raise ValueError("ReplayBuffer.sample must return 5 tensors: obs, actions, rewards, next_obs, terminated")
    obs, actions, rewards, next_obs, terminated = batch
    expected = [("obs", obs, (3, 4), torch.float32), ("actions", actions, (3,), torch.int64),
                ("rewards", rewards, (3,), torch.float32), ("next_obs", next_obs, (3, 4), torch.float32),
                ("terminated", terminated, (3,), torch.float32)]
    for name, t, shape, dtype in expected:
        if not torch.is_tensor(t) or t.shape != shape or t.dtype != dtype:
            got = (tuple(t.shape), t.dtype) if torch.is_tensor(t) else type(t).__name__
            raise ValueError(f"ReplayBuffer.sample: {name} must be a {dtype} tensor of shape {shape}, got {got}")
    if sorted(rewards.tolist()) != [2.0, 3.0, 4.0]:
        raise ValueError("ReplayBuffer: the buffer must keep only the LAST 3 transitions (rewards 2, 3, 4) and sample "
                         "without repetitions (random.sample)")
    for o, a, r, n, d in zip(obs, actions, rewards, next_obs, terminated):
        i = int(r.item())
        if o[0] != i or a != i % 2 or n[0] != i + 1 or d != float(i == 4):
            raise ValueError("ReplayBuffer.sample: the fields of a transition got mixed up: each row must contain "
                             "obs, action, reward, next_obs, terminated of the SAME transition")
    print("TODO 1 ReplayBuffer: OK")


def check_select_action():
    torch.manual_seed(0)
    random.seed(0)
    q_net = QNetwork(4, 3, hidden=16)
    space = gym.spaces.Discrete(3, seed=0)
    for _ in range(20):
        obs = np.random.randn(4).astype(np.float32)
        action = select_action(q_net, obs, 0.0, space)
        if not isinstance(action, (int, np.integer)):
            raise ValueError(f"select_action must return a python int, got {type(action).__name__}")
        greedy = q_net(torch.as_tensor(obs)[None]).argmax(1).item()
        if action != greedy:
            raise ValueError("select_action: with epsilon = 0 it must always return argmax_a Q(obs, a)")
    obs = np.zeros(4, dtype=np.float32)
    actions = [select_action(q_net, obs, 1.0, space) for _ in range(300)]
    counts = np.bincount(actions, minlength=3)
    if counts.min() < 60:
        raise ValueError(f"select_action: with epsilon = 1 all the actions should be chosen at random, got counts "
                         f"{counts.tolist()}")
    actions = [select_action(q_net, obs, 0.5, space) for _ in range(1000)]
    greedy = q_net(torch.as_tensor(obs)[None]).argmax(1).item()
    share = np.mean(np.array(actions) == greedy)       # expected: 0.5 + 0.5 / 3 = 0.67
    if not 0.58 < share < 0.76:
        raise ValueError(f"select_action: with epsilon = 0.5 the greedy action should be chosen ~67% of the times, "
                         f"got {100 * share:.0f}%")
    print("TODO 2 select_action: OK")


def check_dqn_loss():
    torch.manual_seed(0)
    q_net, target_net = QNetwork(4, 2, hidden=16), QNetwork(4, 2, hidden=16)
    B, gamma = 8, 0.9
    batch = (torch.randn(B, 4), torch.randint(0, 2, (B,)), torch.randn(B), torch.randn(B, 4),
             torch.tensor([0, 1, 0, 0, 1, 0, 0, 0], dtype=torch.float32))
    obs, actions, rewards, next_obs, terminated = batch
    loss = dqn_loss(q_net, target_net, batch, gamma)
    if not torch.is_tensor(loss) or loss.dim() != 0:
        raise ValueError("dqn_loss must return a scalar tensor (the mean loss over the batch)")
    q_sa = q_net(obs)[torch.arange(B), actions]
    target = rewards + gamma * (1 - terminated) * target_net(next_obs).max(1).values
    if not torch.allclose(loss, F.smooth_l1_loss(q_sa, target.detach()), atol=1e-6):
        no_mask = rewards + gamma * target_net(next_obs).max(1).values
        if torch.allclose(loss, F.smooth_l1_loss(q_sa, no_mask.detach()), atol=1e-6):
            raise ValueError("dqn_loss: when terminated = 1 there is no future, the target must be just the reward "
                             "(multiply the next Q-value by (1 - terminated))")
        with_online = rewards + gamma * (1 - terminated) * q_net(next_obs).max(1).values
        if torch.allclose(loss, F.smooth_l1_loss(q_sa, with_online.detach()), atol=1e-6):
            raise ValueError("dqn_loss: the next Q-value must come from target_net, not from q_net")
        raise ValueError("dqn_loss: wrong value. prediction = Q(s, a) of the action taken (gather), "
                         "target = r + gamma * (1 - terminated) * max_a' Q_target(s', a'), Huber loss")
    loss.backward()
    if any(p.grad is not None and p.grad.abs().sum() > 0 for p in target_net.parameters()):
        raise ValueError("dqn_loss: the target must be computed without gradients (torch.no_grad()): "
                         "target_net must not receive any gradient")
    if all(p.grad is None for p in q_net.parameters()):
        raise ValueError("dqn_loss: q_net does not receive any gradient: is the prediction computed with q_net?")
    print("TODO 3 dqn_loss: OK")


def check_soft_update():
    torch.manual_seed(0)
    online, target = QNetwork(4, 2, hidden=8), QNetwork(4, 2, hidden=8)
    online_before = copy.deepcopy(online.state_dict())
    target_before = copy.deepcopy(target.state_dict())
    soft_update(target, online, 0.25)
    for name, value in target.state_dict().items():
        if not torch.allclose(online.state_dict()[name], online_before[name]):
            raise ValueError("soft_update: the ONLINE network must not change, only the target network")
        if not torch.allclose(value, 0.75 * target_before[name] + 0.25 * online_before[name], atol=1e-6):
            raise ValueError("soft_update: with tau = 0.25 each target parameter must become "
                             "0.75 * target + 0.25 * online")
    soft_update(target, online, 1.0)
    if not all(torch.allclose(v, online.state_dict()[k]) for k, v in target.state_dict().items()):
        raise ValueError("soft_update: with tau = 1 the target network must become a copy of the online network")
    print("TODO 4 soft_update: OK\n")


# ----------------------------------------------------------------------------- evaluation and videos
def evaluate(q_net, env_id, n_episodes, device, seed=10_000, render_mode=None):
    """Average return of the GREEDY policy (epsilon = 0) over n_episodes, on a separate environment."""
    env = gym.make(env_id, render_mode=render_mode)
    returns = []
    for i in range(n_episodes):
        obs, _ = env.reset(seed=seed + i)
        done, total = False, 0.0
        while not done:
            obs, reward, terminated, truncated, _ = env.step(select_action(q_net, obs, 0.0, env.action_space, device))
            total += reward
            done = terminated or truncated
        returns.append(total)
    env.close()
    return float(np.mean(returns))


def record_video(q_net, env_id, device, folder):
    env = gym.wrappers.RecordVideo(gym.make(env_id, render_mode="rgb_array"), folder, name_prefix="dqn",
                                   episode_trigger=lambda i: True)
    obs, _ = env.reset(seed=0)
    done = False
    while not done:
        obs, _, terminated, truncated, _ = env.step(select_action(q_net, obs, 0.0, env.action_space, device))
        done = terminated or truncated
    env.close()
    print(f"Video saved in {folder}")


def plot_returns(episode_returns, eval_steps, eval_returns, env_id):
    fig, ax = plt.subplots(figsize=(9, 4))
    steps, returns = zip(*episode_returns)
    ax.plot(steps, returns, ".", ms=3, alpha=0.4, label="training episodes (epsilon-greedy)")
    if len(returns) >= 20:
        smooth = np.convolve(returns, np.ones(20) / 20, mode="valid")
        ax.plot(steps[19:], smooth, label="training, moving average of 20 episodes")
    ax.plot(eval_steps, eval_returns, "o-", label="evaluation (greedy policy)")
    ax.set_xlabel("environment steps")
    ax.set_ylabel("return")
    ax.set_title(f"DQN on {env_id}")
    ax.legend()
    plt.tight_layout()
    return fig


# ----------------------------------------------------------------------------- training
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--env", type=str, default="CartPole-v1")
    parser.add_argument("--total_steps", type=int, default=50_000, help="environment steps")
    parser.add_argument("--lr", type=float, default=5e-4)
    parser.add_argument("--gamma", type=float, default=0.99)
    parser.add_argument("--batch_size", type=int, default=128)
    parser.add_argument("--buffer_size", type=int, default=50_000)
    parser.add_argument("--learning_starts", type=int, default=1_000, help="random steps before the first update")
    parser.add_argument("--train_every", type=int, default=1, help="one gradient update every N environment steps")
    parser.add_argument("--tau", type=float, default=0.005, help="soft update coefficient (1 = hard update)")
    parser.add_argument("--target_every", type=int, default=1, help="update the target network every N updates")
    parser.add_argument("--eps_start", type=float, default=1.0)
    parser.add_argument("--eps_end", type=float, default=0.05)
    parser.add_argument("--eps_steps", type=int, default=10_000, help="steps to decay epsilon from start to end")
    parser.add_argument("--hidden", type=int, default=128)
    parser.add_argument("--eval_every", type=int, default=5_000)
    parser.add_argument("--eval_episodes", type=int, default=5)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--device", type=str, default=None, help="cuda or cpu (default: cuda if available, else cpu)")
    parser.add_argument("--watch", action="store_true", help="at the end, watch the trained agent")
    parser.add_argument("--video", action="store_true", help="at the end, save a video of the trained agent")
    parser.add_argument("--no_plot", action="store_true")
    args = parser.parse_args()

    check_replay_buffer()
    check_select_action()
    check_dqn_loss()
    check_soft_update()

    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)
    device = torch.device(args.device or ("cuda" if torch.cuda.is_available() else "cpu"))
    print(f"Using device: {device}")

    env = gym.wrappers.RecordEpisodeStatistics(gym.make(args.env))
    env.action_space.seed(args.seed)
    if not isinstance(env.action_space, gym.spaces.Discrete):
        raise ValueError(f"DQN needs a Discrete action space, {args.env} has {env.action_space}")
    obs_dim, n_actions = env.observation_space.shape[0], int(env.action_space.n)
    print(f"Environment: {args.env}, observations: {obs_dim} numbers, actions: {n_actions}")

    q_net = QNetwork(obs_dim, n_actions, args.hidden).to(device)
    target_net = copy.deepcopy(q_net)                 # same architecture and same initial weights
    target_net.requires_grad_(False)                  # it is never trained by the optimizer, only by soft_update
    optimizer = torch.optim.Adam(q_net.parameters(), lr=args.lr)
    buffer = ReplayBuffer(args.buffer_size)

    run_name = time.strftime(f"dqn_{args.env}_%Y%m%d-%H%M%S")
    writer = SummaryWriter(os.path.join(HERE, "runs", run_name))
    print(f"TensorBoard logs in runs/{run_name}  ->  run:  tensorboard --logdir runs\n")

    ckpt_path = os.path.join(HERE, f"dqn_{args.env}.pth")
    episode_returns, eval_steps, eval_returns = [], [], []
    best_eval, n_updates = -np.inf, 0
    obs, _ = env.reset(seed=args.seed)
    start = time.time()
    for step in range(1, args.total_steps + 1):
        # 1. act in the environment with the epsilon-greedy policy, and store the transition
        epsilon = linear_schedule(args.eps_start, args.eps_end, args.eps_steps, step)
        action = select_action(q_net, obs, epsilon, env.action_space, device)
        next_obs, reward, terminated, truncated, info = env.step(action)
        buffer.push(obs, action, reward, next_obs, terminated)   # terminated, NOT truncated (see gym_tools.ipynb, §12)
        obs = next_obs
        if terminated or truncated:
            ep_return = float(info["episode"]["r"])
            episode_returns.append((step, ep_return))
            writer.add_scalar("train/episode_return", ep_return, step)
            writer.add_scalar("train/epsilon", epsilon, step)
            obs, _ = env.reset()

        # 2. learn from a random mini-batch of past transitions
        if step >= args.learning_starts and step % args.train_every == 0:
            batch = buffer.sample(args.batch_size, device)
            loss = dqn_loss(q_net, target_net, batch, args.gamma)
            optimizer.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(q_net.parameters(), 10.0)
            optimizer.step()
            n_updates += 1
            if n_updates % args.target_every == 0:
                soft_update(target_net, q_net, args.tau)
            if n_updates % 100 == 0:
                writer.add_scalar("train/loss", loss.item(), step)
                with torch.no_grad():
                    writer.add_scalar("train/mean_q", q_net(batch[0]).max(1).values.mean().item(), step)

        # 3. every now and then, measure how good the greedy policy is
        if step % args.eval_every == 0:
            eval_return = evaluate(q_net, args.env, args.eval_episodes, device)
            eval_steps.append(step)
            eval_returns.append(eval_return)
            writer.add_scalar("eval/return", eval_return, step)
            last = [r for _, r in episode_returns[-20:]]
            print(f"step {step:7d}  epsilon {epsilon:.2f}  train return (last 20 ep.) {np.mean(last):6.1f}  "
                  f"eval return {eval_return:6.1f}  ({time.time() - start:.0f}s)")
            if eval_return >= best_eval:
                best_eval = eval_return
                torch.save(q_net.state_dict(), ckpt_path)
    env.close()

    print(f"\nBest evaluation return: {best_eval:.1f}  (model saved to {ckpt_path})")
    q_net.load_state_dict(torch.load(ckpt_path, map_location=device))
    if episode_returns:
        fig = plot_returns(episode_returns, eval_steps, eval_returns, args.env)
        writer.add_figure("returns", fig)
    writer.close()
    if args.video:
        record_video(q_net, args.env, device, os.path.join(HERE, "videos"))
    if args.watch:
        print("Watching the trained agent (close the window to stop) ...")
        print(f"return: {evaluate(q_net, args.env, 3, device, render_mode='human'):.1f}")
    if episode_returns and not args.no_plot:
        plt.show()


if __name__ == "__main__":
    main()
