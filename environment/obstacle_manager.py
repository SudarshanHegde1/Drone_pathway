# environment/obstacle_manager.py

import random
class ObstacleManager:
    def __init__(self, grid_world):
        self.grid_world = grid_world

    def generate_obstacles(self):
        grid_area = self.grid_world.width * self.grid_world.height

        min_obstacles = int(grid_area * 0.10)   
        max_obstacles = int(grid_area * 0.18)   

        obstacle_count = random.randint(min_obstacles, max_obstacles)

        placed = 0
        attempts = 0
        max_attempts = obstacle_count * 20

        forbidden_cells = set()

        #  Warehouses
        for w in self.grid_world.warehouses:
            forbidden_cells.add(w)
            forbidden_cells.update(self._neighbors(w))

        # Pickups
        for p in self.grid_world.pickups.values():
            forbidden_cells.add(p)
            forbidden_cells.update(self._neighbors(p))

        # Goals
        for g in self.grid_world.goals.values():
            forbidden_cells.add(g)
            forbidden_cells.update(self._neighbors(g))

        while placed < obstacle_count and attempts < max_attempts:
            attempts += 1

            x = random.randint(0, self.grid_world.width - 1)
            y = random.randint(0, self.grid_world.height - 1)

            if (x, y) in forbidden_cells:
                continue

            if self._has_nearby_obstacle(x, y):
                continue

            if self.grid_world.add_obstacle(x, y):
                placed += 1

        print(f"[INFO] Automatically placed {placed} obstacles")
        return placed

    # Helper 
    def _neighbors(self, pos):
        x, y = pos
        return {
            (x + dx, y + dy)
            for dx in [-1, 0, 1]
            for dy in [-1, 0, 1]
        }

    def _has_nearby_obstacle(self, x, y):
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                if self.grid_world.is_obstacle(x + dx, y + dy):
                    return True
        return False
