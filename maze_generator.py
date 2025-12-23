import random

class MazeGenerator:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.maze = []

    def generate(self, start_x, start_y):
        # Initialize maze with all walls
        self.maze = [[1 for _ in range(self.width)] for _ in range(self.height)]
        
        # Define directions for movement
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]  # Down, Up, Right, Left
        
        # Start recursive backtracking from the given start point
        self._carve_passage(start_x, start_y)
        
        return self.maze

    def _carve_passage(self, x, y):
        self.maze[y][x] = 0  # Mark current cell as path

        # Randomize the order of directions
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        random.shuffle(directions)

        for dx, dy in directions:
            nx, ny = x + dx * 2, y + dy * 2  # Move two steps (to skip a wall)

            if 0 <= nx < self.width and 0 <= ny < self.height and self.maze[ny][nx] == 1:
                self.maze[y + dy][x + dx] = 0  # Carve path through the wall
                self._carve_passage(nx, ny) # Recurse for the new cell

