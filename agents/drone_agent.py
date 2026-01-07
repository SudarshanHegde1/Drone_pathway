# drone_agent.py
import time
import random
from agents.battery import Battery
from environment.gps_system import GPSSystem
from multi_agent.collision_avoidance import is_move_safe

class DroneAgent:
    def __init__(self, drone_id, start_pos, grid_world, weather_system):
        self.id = drone_id
        self.x, self.y = start_pos
        self.grid_world = grid_world
        self.weather_system = weather_system

        # Systems
        self.battery = Battery()
        self.gps = GPSSystem()
        self.gps_check_interval = 6
        self.gps_check_counter = 0
        self.gps_mission_safe = False

        # Task control
        self.state = "MOVING"              
        self.task_stage = "TO_PICKUP"      
        self.assigned_pickup = None
        self.assigned_goal = None
        self.delivery_completed = False
        self.waiting_at = None             
        self.wait_timer = 0
        self.last_positions = []
        self.occupied_warehouses = set()

        # GPS failure handling
        self.gps_failed = False
        self.delivery_failed_due_to_gps = False

        # Battery management
        self.low_battery_threshold = 35
        self.battery_diverting = False
        self.saved_task_stage = None
        self.recharge_timer = 0
        self.recharging = False

    # MAIN 
    def step(self, all_drones=None):
        if all_drones is None:
            all_drones = list(self.grid_world.drones_objects.values())
            
        # Recharging logic
        if self.state == "RECHARGING":
            self.recharge_timer -= 1
            print(f"[{self.id}]  Recharging... {self.recharge_timer} steps left")

            if self.recharge_timer <= 0:
                self.battery.recharge()
                self.recharging = False
                self.battery_diverting = False
                self.task_stage = self.saved_task_stage
                self.leave_warehouse(all_drones)
                self.state = "MOVING"
                print(f"[{self.id}]  Recharge done, leaving warehouse")

            return

        # Battery check 
        if self.battery.is_low() and self.task_stage != "TO_WAREHOUSE":
            self.saved_task_stage = self.task_stage
            self.task_stage = "TO_WAREHOUSE"
            print(f"[{self.id}]  Battery low — diverting to warehouse")

        # Waiting 
        if self.state == "WAITING":
            self.wait_timer -= 1
            if self.wait_timer <= 0:
                if self.waiting_at == "PICKUP":
                    self.task_stage = "TO_GOAL"
                    print(f"[{self.id}] Pickup complete, heading to GOAL")
                elif self.waiting_at == "GOAL":
                    self.task_stage = "TO_WAREHOUSE"
                    print(f"[{self.id}] Delivery complete, returning to warehouse")
                self.waiting_at = None
                self.state = "MOVING"
            return
        if self.state == "IDLE":
            return

        # GPS failure & recovery
        if not self.gps_mission_safe:
            self.gps_check_counter += 1
            if self.gps_check_counter >= self.gps_check_interval:
                self.gps.check_for_failure(self.weather_system)
                self.gps_check_counter = 0
            if not self.gps.is_connected():
                if self.gps.reconnect():
                    print(f"[{self.id}]  GPS reconnected successfully")
                    self.gps_mission_safe = True
                else:
                    self.gps_failed = True
                    self.delivery_failed_due_to_gps = True
                    self.task_stage = "TO_WAREHOUSE"
                    print(f"[{self.id}]  Delivery unsuccessful due to GPS failure. Returning to warehouse")
        if self.gps_failed:
            target = self.get_nearest_warehouse()
            action = self.get_safe_action_towards(target, all_drones)
            self.execute_action(action, all_drones)
            if (self.x, self.y) in self.grid_world.warehouses:
                self.state = "IDLE"
            return

        # battery low go to nearest warehoue
        if self.battery_diverting:
            target = self.get_nearest_warehouse()
            action = self.get_safe_action_towards(target, all_drones)
            self.execute_action(action, all_drones)
            return

        # movement
        target = self.get_target()
        if not target:
            return
        action = self.get_safe_action_towards(target, all_drones)
        self.execute_action(action, all_drones)

    # execute
    def execute_action(self, action, all_drones=None):
        if action == "WAIT":
            self.state = "WAITING"
            self.wait_timer = 1
            return
        dx, dy = 0, 0
        if action == "UP": dy = -1
        elif action == "DOWN": dy = 1
        elif action == "LEFT": dx = -1
        elif action == "RIGHT": dx = 1

        nx, ny = self.x + dx, self.y + dy

        self.last_positions.append((self.x, self.y))
        if len(self.last_positions) > 6:
            self.last_positions.pop(0)
        if all_drones is None:
            all_drones = list(self.grid_world.drones_objects.values())
        if is_move_safe(self, nx, ny, all_drones):
            self.grid_world.move_drone(self, nx, ny)
            self.x, self.y = nx, ny

            drain = self.weather_system.get_movement_cost_multiplier()
            self.battery.consume(drain)

            self.state = "MOVING"
            self.check_arrival()
        else:
            if self.task_stage == "TO_WAREHOUSE":
                    self.state = "MOVING"
            else:
                    self.state = "WAITING"


    # Arival
    def check_arrival(self):
        pos = (self.x, self.y)

        #  pickup
        if self.task_stage == "TO_PICKUP" and pos == self.assigned_pickup:
            self.state = "WAITING"
            self.waiting_at = "PICKUP"
            self.wait_timer = 5
            print(f"[{self.id}]  Reached PICKUP, loading parcel")
            return

        #  goal
        if self.task_stage == "TO_GOAL" and pos == self.assigned_goal:
            self.delivery_completed = True
            self.gps_mission_safe = True
            self.state = "WAITING"
            self.waiting_at = "GOAL"
            self.wait_timer = 5
            print(f"[{self.id}]  Reached GOAL, unloading parcel")
            return

        # warehouse
        if self.task_stage == "TO_WAREHOUSE" and pos in self.grid_world.warehouses:
            if self.delivery_completed:
                print(f"[{self.id}] Returned to warehouse")
                print(f"[{self.id}] Task completed successfully")

                self.state = "IDLE"
                self.task_stage = "TASK_COMPLETE"
                self.recharging = False
                self.battery_diverting = False
                return

            # RECHARGE 
            if not self.recharging:
                print(f"[{self.id}]  Entered warehouse at {pos}")
                print(f"[{self.id}]  Recharging started")

                self.recharging = True
                self.recharge_timer = 6
                self.state = "RECHARGING"

            return


    # TARGET 
    def get_target(self):
        if self.task_stage == "TO_PICKUP":
            return self.assigned_pickup
        if self.task_stage == "TO_GOAL":
            return self.assigned_goal
        if self.task_stage == "TO_WAREHOUSE":
            return self.get_nearest_warehouse()
        return None


    # aware about obstacle
    def get_safe_action_towards(self, target, all_drones):
        tx, ty = target
        actions = []
        
        dx = tx - self.x
        dy = ty - self.y

        if abs(dx) > abs(dy):
            actions.append("RIGHT" if dx > 0 else "LEFT")
            if dy != 0:
                actions.append("DOWN" if dy > 0 else "UP")
        else:
            actions.append("DOWN" if dy > 0 else "UP")
            if dx != 0:
                actions.append("RIGHT" if dx > 0 else "LEFT")
        for a in ["UP", "DOWN", "LEFT", "RIGHT"]:
            if a not in actions:
                actions.append(a)


        recent_positions = set(self.last_positions[-2:])

        for action in actions:
            nx, ny = self.x, self.y
            if action == "UP": ny -= 1
            elif action == "DOWN": ny += 1
            elif action == "LEFT": nx -= 1
            elif action == "RIGHT": nx += 1

            if (nx, ny) in recent_positions:
                continue
            if is_move_safe(self, nx, ny, all_drones):
                return action

        random.shuffle(actions)
        for action in actions:
            nx, ny = self.x, self.y
            if action == "UP": ny -= 1
            elif action == "DOWN": ny += 1
            elif action == "LEFT": nx -= 1
            elif action == "RIGHT": nx += 1
            if is_move_safe(self, nx, ny, all_drones):
                return action

        return "WAIT"

    # HELPERS
    def distance(self, a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def can_finish_task_with_battery(self):
        warehouse = self.get_nearest_warehouse()
        if self.task_stage == "TO_PICKUP":
            d1 = self.distance((self.x, self.y), self.assigned_pickup)
            d2 = self.distance(self.assigned_pickup, self.assigned_goal)
            d3 = self.distance(self.assigned_goal, warehouse)
        elif self.task_stage == "TO_GOAL":
            d1 = self.distance((self.x, self.y), self.assigned_goal)
            d2 = self.distance(self.assigned_goal, warehouse)
            d3 = 0
        else:
            d1 = self.distance((self.x, self.y), warehouse)
            d2 = d3 = 0

        total_distance = d1 + d2 + d3
        return self.battery.level > total_distance


    # WAREHOUSE exit 
    def leave_warehouse(self, all_drones):
        print(f"[{self.id}]  Attempting to leave warehouse")

        for action in ["UP", "DOWN", "LEFT", "RIGHT"]:
            dx, dy = 0, 0
            if action == "UP": dy = -1
            elif action == "DOWN": dy = 1
            elif action == "LEFT": dx = -1
            elif action == "RIGHT": dx = 1

            nx, ny = self.x + dx, self.y + dy

            if is_move_safe(self, nx, ny, all_drones):
                self.grid_world.move_drone(self, nx, ny)
                self.x, self.y = nx, ny
                print(f"[{self.id}]  Left warehouse → moved to {(nx, ny)}")
                return True

        print(f"[{self.id}]  Could not leave warehouse yet (blocked)")
        return False

    def get_nearest_warehouse(self):
        return min(
            self.grid_world.warehouses,
            key=lambda w: abs(w[0] - self.x) + abs(w[1] - self.y)
        )

