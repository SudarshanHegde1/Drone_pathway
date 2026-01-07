# experiments/run_simulation.py

import os
import time
import random
from environment.grid_world import GridWorld
from environment.obstacle_manager import ObstacleManager
from environment.weather_system import WeatherSystem
from visualization.renderer import Renderer
from agents.drone_agent import DroneAgent

def get_random_empty_cell(world, forbidden):
    while True:
        x = random.randint(0, world.width - 1)
        y = random.randint(0, world.height - 1)
        if world.is_empty(x, y) and (x, y) not in forbidden:
            return x, y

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

# Renderer
renderer = Renderer(world)

# Add drones
drones = []
drone_start_positions = [(1, 1), (8, 1), (1, 8)]
drone_ids = ["D1", "D2", "D3"]
world.drones_objects = dict()

for drone_id, pos in zip(drone_ids, drone_start_positions):
    world.add_drone(drone_id, *pos)
    drone = DroneAgent(drone_id, pos, world, weather)
    drones.append(drone)
    world.drones_objects[drone_id] = drone

# Load Q-Tables
for drone in drones:
    qpath = f"data/{drone.id}_qtable.pkl"
    if os.path.exists(qpath):
        drone.q_agent.load_q_table(qpath)
        print(f"{drone.id} Q-table loaded from {qpath}")
    else:
        print(f"{drone.id} Q-table not found. Run training first!")

# simulation
try:
    while True:
        weather.change_weather()
        for drone in drones:
            drone.step()  
        renderer.render()
        time.sleep(0.5)
except KeyboardInterrupt:
    print("Simulation stopped by user")



