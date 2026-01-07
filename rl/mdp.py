# rl/mdp.py

class MDP:
    def __init__(self, grid_world):
        self.grid_world = grid_world
        self.actions = ["UP", "DOWN", "LEFT", "RIGHT", "WAIT", "RECHARGE"]

    def get_state(self, drone):
        """
        Returns tuple: (x, y, battery_level, weather, GPS_status, task_stage)
        """
        return (
            drone.x,
            drone.y,
            drone.battery.level,
            drone.weather_system.current_weather,
            drone.gps.status,
            drone.task_stage
        )

    def get_reward(self, drone, action):
        """
        Reward function considering:
        - Successful delivery
        - Battery consumption
        - GPS loss
        - Collision or obstacle
        - Safe warehouse return
        - Weather impact
        """
        reward = 0

        # Delivery reward
        if drone.task_stage == "TO_WAREHOUSE" and drone.state == "IDLE":
            reward += 100  

        # Movement costweather
        cost_multiplier = drone.weather_system.get_movement_cost_multiplier()
        reward -= 1 * cost_multiplier

        # GPS lost penalty
        if not drone.gps.is_connected():
            reward -= 10

        # Collision&invalid move penalty
        if drone.state == "WAITING" and action in ["UP", "DOWN", "LEFT", "RIGHT"]:
            reward -= 5

        # Battery low penalty
        if drone.battery.level <= 30:
            reward -= 2

        # Safe warehouse return bonus
        if drone.task_stage == "TO_WAREHOUSE" and drone.state == "MOVING":
            reward += 20

        return reward
