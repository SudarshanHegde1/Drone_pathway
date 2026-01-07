# train_qlearning.py

import os
import random
import time
from environment.grid_world import GridWorld
from environment.obstacle_manager import ObstacleManager
from environment.weather_system import WeatherSystem
from agents.drone_agent import DroneAgent

def get_random_empty_cell(world, forbidden):
    while True:
        x = random.randint(0, world.width - 1)
        y = random.randint(0, world.height - 1)
        if world.is_empty(x, y) and (x, y) not in forbidden:
            return x, y

# directories
if not os.path.exists("data"):
    os.makedirs("data")

# Grid & Environment
GRID_WIDTH = 25
GRID_HEIGHT = 25
NUM_OBSTACLES = 15

world = GridWorld(GRID_WIDTH, GRID_HEIGHT)

warehouse_positions = []
for x in range(2, 25, 5):
    for y in range(2, 25, 5):
        warehouse_positions.append((x, y))

warehouse_positions = warehouse_positions[:25]

for wx, wy in warehouse_positions:
    world.add_warehouse(wx, wy)

forbidden = set(world.warehouses)

for i in range(1, 4):
    x, y = get_random_empty_cell(world, forbidden)
    world.add_pickup(f"P{i}", x, y)
    forbidden.add((x, y))

ObstacleManager(world, NUM_OBSTACLES).generate_obstacles()
weather = WeatherSystem()

# Addding drones
drones = []
drone_start_positions = [(1, 1), (8, 1), (1, 8)]
drone_ids = ["D1", "D2", "D3"]
world.drones_objects = dict()

for drone_id, pos in zip(drone_ids, drone_start_positions):
    world.add_drone(drone_id, *pos)
    drone = DroneAgent(drone_id, pos, world, weather)
    drones.append(drone)
    world.drones_objects[drone_id] = drone

# Training Q-Learning
EPISODES = 200  
MAX_STEPS = 100

for episode in range(EPISODES):
    for drone in drones:
        drone.x, drone.y = drone_start_positions[drone_ids.index(drone.id)]
        drone.task_stage = "TO_PICKUP"
        drone.state = "MOVING"
        drone.battery.reset()

    step_count = 0
    while step_count < MAX_STEPS:
        for drone in drones:
            state = drone.mdp.get_state(drone)
            action = drone.q_agent.choose_action(state)
            drone.execute_action(action)
            reward = drone.mdp.get_reward(drone, action)
            next_state = drone.mdp.get_state(drone)
            drone.q_agent.learn(state, action, reward, next_state)
        step_count += 1

    if (episode + 1) % 20 == 0:
        print(f"Training Episode {episode + 1}/{EPISODES} completed")

# Save Q-Tables
for drone in drones:
    qpath = f"data/{drone.id}_qtable.pkl"
    drone.q_agent.save_q_table(qpath)
    print(f"{drone.id} Q-table saved to {qpath}")

print("Training completed ")
