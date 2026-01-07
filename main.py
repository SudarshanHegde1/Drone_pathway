# main.py

import random
import time
from environment.grid_world import GridWorld
from environment.obstacle_manager import ObstacleManager
from environment.weather_system import WeatherSystem
from visualization.renderer import Renderer
from agents.drone_agent import DroneAgent
from rl.q_learning import QLearningAgent
from rl.mdp import MDP

def get_random_empty_cell(world, forbidden):
    while True:
        x = random.randint(0, world.width - 1)
        y = random.randint(0, world.height - 1)
        if world.is_empty(x, y) and (x, y) not in forbidden:
            return x, y

# grid and environment
GRID_WIDTH = 25
GRID_HEIGHT = 25

world = GridWorld(GRID_WIDTH, GRID_HEIGHT)
world.drones_objects = {}

# Obstacles 
ObstacleManager(world).generate_obstacles()

# Warehouses
warehouse_positions = []
for x in range(2, 25, 5):
    for y in range(2, 25, 5):
        warehouse_positions.append((x, y))
warehouse_positions = warehouse_positions[:25]

for wx, wy in warehouse_positions:
    world.add_warehouse(wx, wy)

#  P1, P2, P3
forbidden = set(world.warehouses)

for i in range(1, 4):
    x, y = get_random_empty_cell(world, forbidden)
    world.add_pickup(f"P{i}", x, y)
    forbidden.add((x, y))

# G1, G2, G3
for i in range(1, 4):
    x, y = get_random_empty_cell(world, forbidden)
    world.add_goal(f"G{i}", x, y)
    forbidden.add((x, y))

weather = WeatherSystem()

mdp = MDP(world)


# join drones
drones = []
drone_ids = ["D1", "D2", "D3"]
used_warehouses = set()

for drone_id in drone_ids:
    wx, wy = random.choice(list(world.warehouses - used_warehouses))
    used_warehouses.add((wx, wy))

    world.add_drone(drone_id, wx, wy)
    drone = DroneAgent(drone_id, (wx, wy), world, weather)
    drones.append(drone)
    world.drones_objects[drone_id] = drone

#set p&g
assignment = {
    "D1": ("P1", "G1"),
    "D2": ("P2", "G2"),
    "D3": ("P3", "G3"),
}

for drone in drones:
    p_label, g_label = assignment[drone.id]
    drone.assigned_pickup = world.pickups[p_label]
    drone.assigned_goal = world.goals[g_label]

for drone in drones:
    drone.mdp = mdp

for drone in drones:
    drone.q_agent = QLearningAgent(actions=mdp.actions)

# simulation
renderer = Renderer(world)
final_report_printed = False
sleep_time = 0.1 

try:
    while True:
        weather.change_weather()

        for drone in drones:
            drone.step(all_drones=drones)
        if all(
            drone.state == "IDLE" and (drone.x, drone.y) in world.warehouses
            for drone in drones
        ):
            if not final_report_printed:
                print(" All drone missions completed. Simulation ended.")
                final_report_printed = True
            break

        renderer.render()
        time.sleep(sleep_time)

    # REPORT
    print("\n FINAL DELIVERY REPORT")
    for drone in drones:
        if drone.delivery_failed_due_to_gps:
            print(f"{drone.id}: ❌ Delivery unsuccessful (GPS failure)")
        else:
            print(f"{drone.id}: ✅ Delivery successful")

    print("\n Close the visualization window manually to exit.")
    input("Simulation finished. Press Enter to close the window...")
    import matplotlib.pyplot as plt
    plt.close('all')

except KeyboardInterrupt:
    print("Simulation stopped by user")
    import matplotlib.pyplot as plt
    plt.close('all')




