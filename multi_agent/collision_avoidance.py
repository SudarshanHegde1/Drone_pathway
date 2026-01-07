# collision_avoidance.py

class CollisionAvoidance:
    def __init__(self, grid_world):
        self.grid_world = grid_world

def is_move_safe(drone, nx, ny, all_drones):
    """
    Check if the target cell (nx, ny) is free from obstacles and other drones.
    """
    if not (0 <= nx < drone.grid_world.width and 0 <= ny < drone.grid_world.height):
        return False

    # Checking obstacles
    if drone.grid_world.get_cell(nx, ny) == "X":
        return False

    # Checking other drones
    for other in all_drones:
        if other.id != drone.id:
            if (nx, ny) in drone.grid_world.warehouses:
                continue
            if (other.x, other.y) == (nx, ny):
                return False
    return True

    # solve conflicts 
    def resolve_moves(self, planned_moves):
        """
        planned_moves: dict {drone_id: (new_x, new_y)}
        Returns dict {drone_id: (final_x, final_y)}
        """
        final_positions = dict()

        priority_order = sorted(planned_moves.keys())

        for drone_id in priority_order:
            nx, ny = planned_moves[drone_id]

            if self.is_move_safe(nx, ny) and (nx, ny) not in final_positions.values():
                final_positions[drone_id] = (nx, ny)
            else:
                final_positions[drone_id] = self.grid_world.drones[drone_id]

        return final_positions
