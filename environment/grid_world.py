# grid_world.py

class GridWorld:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.grid = [[None for _ in range(width)] for _ in range(height)]

        # Track entities
        self.warehouses = set()
        self.obstacles = set()
        self.drones = dict()   
        self.pickups = dict()   
        self.goals = dict()     

    def is_obstacle(self, x, y):
        if x < 0 or y < 0 or x >= self.width or y >= self.height:
            return True
        return (x, y) in self.obstacles
    
    # utilities
    def in_bounds(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    def is_empty(self, x, y):
        return self.in_bounds(x, y) and self.grid[y][x] is None

    def get_cell(self, x, y):
        if not self.in_bounds(x, y):
            return None
        return self.grid[y][x]

    # design grid placement
    def add_warehouse(self, x, y):
        if self.is_empty(x, y):
            self.grid[y][x] = "W"
            self.warehouses.add((x, y))
            return True
        return False

    def add_obstacle(self, x, y):
        if self.is_empty(x, y):
            self.grid[y][x] = "X"
            self.obstacles.add((x, y))
            return True
        return False

    def add_pickup(self, label, x, y):
        if self.is_empty(x, y):
            self.grid[y][x] = label
            self.pickups[label] = (x, y)
            return True
        return False

    def add_goal(self, label, x, y):
        if self.is_empty(x, y):
            self.grid[y][x] = label
            self.goals[label] = (x, y)
            return True
        return False

    def add_drone(self, drone_id, x, y):
        if self.is_empty(x, y):
            self.grid[y][x] = drone_id
            self.drones[drone_id] = (x, y)
            return True
        return False

    # Movement 
    def can_move(self, x, y):
        if not self.in_bounds(x, y):
            return False

        if (x, y) in self.warehouses:
            return True
        return self.grid[y][x] is None

    def move_drone(self, drone_id, new_x, new_y):
        if drone_id not in self.drones:
            return False
        if not self.can_move(new_x, new_y):
            return False
        
        old_x, old_y = self.drones[drone_id]

        if (old_x, old_y) not in self.warehouses:
            self.grid[old_y][old_x] = None
        if (new_x, new_y) not in self.warehouses:
            self.grid[new_y][new_x] = drone_id
        self.drones[drone_id] = (new_x, new_y)

        return True

    # Neighbors 
    def get_neighbors(self, x, y):
        directions = [
            (0, -1),  # up
            (0, 1),   # down
            (-1, 0),  # left
            (1, 0)    # right
        ]

        neighbors = []
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if self.can_move(nx, ny):
                neighbors.append((nx, ny))

        return neighbors

    #  Visualization helper
    def print_grid(self):
        for y in range(self.height):
            row = []
            for x in range(self.width):
                cell = self.grid[y][x]
                row.append(cell if cell is not None else ".")
            print(" ".join(row))
        print("\n")
