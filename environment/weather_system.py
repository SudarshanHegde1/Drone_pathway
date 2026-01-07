# weather_system.py

import random
class WeatherSystem:
    def __init__(self):
        # Weather 
        self.weather_states = [
            "CALM",
            "WIND",
            "RAIN",
            "HEAVY_WIND",
            "HEAVY_RAIN",
            "STORM"
        ]

        self.current_weather = random.choice(self.weather_states)

        # cost movement
        self.movement_cost = {
            "CALM": 1.0,
            "WIND": 1.2,
            "RAIN": 1.3,
            "HEAVY_WIND": 1.6,
            "HEAVY_RAIN": 1.8,
            "STORM": 2.2
        }

        self.gps_failure_prob = {
            "CALM": 0.0,
            "WIND": 0.1,
            "RAIN": 0.15,
            "HEAVY_WIND": 0.12,
            "HEAVY_RAIN": 0.18,
            "STORM": 0.25
        }

    # Weather transitions
    def change_weather(self):
        """
        Randomly change weather.
        """
        self.current_weather = random.choice(self.weather_states)
        return self.current_weather

    # Effects
    def get_movement_cost_multiplier(self):
        return self.movement_cost[self.current_weather]

    def get_gps_failure_probability(self):
        return self.gps_failure_prob[self.current_weather]

    # helper
    def __str__(self):
        return f"Weather: {self.current_weather}"
