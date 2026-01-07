#/gps_system.py

import random
class GPSSystem:
    def __init__(self, success_rate=0.75):
            self.success_rate = success_rate
            self.connected = True  

    # check gps failure
    def check_for_failure(self, weather_system):
        """
        Decide if GPS fails based on current weather.
        """
        failure_prob = weather_system.get_gps_failure_probability()
        if random.random() < failure_prob:
            self.connected = False
        return self.connected
    
    # attempt to reconnect
    def attempt_reconnect(self):
        """
        Try to reconnect GPS.
        """
        if random.random() < self.reconnect_success_rate:
            self.connected = True
            return True

        return False

    #  helper
    def status(self):
        """Return 'Connected' or 'Lost' for drone state"""
        return "Connected" if self.connected else "Lost"

    def lose_signal(self):
        self.connected = False

    def reconnect(self):
        import random
        self.connected = random.random() < self.success_rate
        return self.connected

    def is_connected(self):
        return self.connected
