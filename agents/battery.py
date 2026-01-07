# battery.py
class Battery:
    def __init__(self, capacity=100, low_threshold=30):
        self.capacity = capacity
        self.level = capacity
        self.low_threshold = low_threshold
        self.recharging = False

    def consume(self, amount=1):
        """
        Consume battery due to movement or action.
        """
        if self.recharging:
            return

        self.level -= amount
        if self.level < 0:
            self.level = 0

    def is_low(self):
        return self.level <= self.low_threshold
    
    def recharge(self):
        """Recharge battery to full capacity."""
        self.level = self.capacity

    def reset(self):
        """Reset battery to full capacity."""
        self.level = self.capacity
        
    def is_empty(self):
        return self.level <= 0

    def start_recharge(self):
        self.recharging = True

    def recharge_step(self, rate=10):
        """
        Recharge step-by-step (can be animated).
        """
        if not self.recharging:
            return

        self.level += rate
        if self.level >= self.capacity:
            self.level = self.capacity
            self.recharging = False

    def force_full_recharge(self):
        """
        Instant recharge (safe fallback).
        """
        self.level = self.capacity
        self.recharging = False

    # Helpers
    def get_level(self):
        return self.level

    def __str__(self):
        status = "RECHARGING" if self.recharging else "ACTIVE"
        return f"Battery: {self.level}% ({status})"
