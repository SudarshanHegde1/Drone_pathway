# priority_manager.py

def resolve_priority(drones, desired_moves):
    """
    Resolve movement conflicts when multiple drones want the same cell.
    Parameters:
        drones: list of DroneAgent objects
        desired_moves: dict {drone_id: (nx, ny)}
    Returns:
        allowed_moves: dict {drone_id: (nx, ny or None if wait)}
    """
    allowed_moves = {}
    occupied = set((d.x, d.y) for d in drones)  

    # setting moves
    for drone in drones:
        nx, ny = desired_moves[drone.id]
        if (nx, ny) not in occupied:
            allowed_moves[drone.id] = (nx, ny)
            occupied.add((nx, ny))
        else:
            allowed_moves[drone.id] = None

    return allowed_moves
