#renderer.py
import matplotlib.pyplot as plt
import matplotlib.patches as patches

class Renderer:
    def __init__(self, world):
        self.world = world
        self.grid_width = world.width
        self.grid_height = world.height

        plt.ion()  
        self.fig, self.ax = plt.subplots(figsize=(6, 6))
        self._setup_axes()
        plt.show()

    def _setup_axes(self):
        self.ax.set_xlim(0, self.grid_width)
        self.ax.set_ylim(0, self.grid_height)
        self.ax.set_xticks(range(self.grid_width + 1))
        self.ax.set_yticks(range(self.grid_height + 1))
        self.ax.set_aspect("equal")
        self.ax.grid(True)

    def render(self):
        if not plt.fignum_exists(self.fig.number):
            return

        self.ax.clear()
        self._setup_axes()

        self._draw_warehouses()
        self._draw_obstacles()
        self._draw_pickups()
        self._draw_goals()
        self._draw_drones()

        plt.pause(0.001)

    #  helpers
    def _draw_warehouses(self):
        for x, y in self.world.warehouses:
            self.ax.add_patch(
                patches.Rectangle((x, y), 1, 1, color="orange")
            )
            self.ax.text(
                x + 0.5, y + 0.5, "W",
                ha="center", va="center",
                color="black", fontsize=10
            )

    def _draw_obstacles(self):
        for x, y in self.world.obstacles:
            self.ax.add_patch(
                patches.Rectangle((x, y), 1, 1, color="black")
            )

    def _draw_pickups(self):
        for label, (x, y) in self.world.pickups.items():
            self.ax.add_patch(
                patches.Rectangle((x, y), 1, 1, color="green")
            )
            self.ax.text(
                x + 0.5, y + 0.5, label,
                ha="center", va="center",
                color="white", fontsize=9
            )

    def _draw_goals(self):
        for label, (x, y) in self.world.goals.items():
            self.ax.add_patch(
                patches.Rectangle((x, y), 1, 1, color="red")
            )
            self.ax.text(
                x + 0.5, y + 0.5, label,
                ha="center", va="center",
                color="white", fontsize=9
            )

    def _draw_drones(self):
        for drone in self.world.drones_objects.values():
            color = self.get_drone_color(drone)

            cx = drone.x + 0.5
            cy = drone.y + 0.5

            #  body
            self.ax.add_patch(
                patches.Circle(
                    (cx, cy),
                    radius=0.3,
                    facecolor=color,
                    edgecolor="black",
                    zorder=3
                )
            )

            #  ID
            self.ax.text(
                cx, cy + 0.35,
                drone.id,
                ha="center",
                fontsize=8,
                weight="bold",
                zorder=4
            )

            # Battery level
            self.ax.text(
                cx, cy - 0.35,
                f"{int(drone.battery.level)}%",
                ha="center",
                fontsize=7,
                zorder=4
            )

    # Color 
    def get_drone_color(self, drone):
        if drone.battery.is_low():
            return "red"
        if (
            drone.state == "IDLE"
            and drone.task_stage == "TASK_COMPLETE"
            and (drone.x, drone.y) in self.world.warehouses
        ):
            return "gray"
        
        if drone.state == "WAITING":
            return "orange"

        return "cyan"

