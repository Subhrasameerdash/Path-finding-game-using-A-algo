"""
MIT License

Copyright (c) 2025 Subhrasameerdash

See the LICENSE file for full license text.
"""

import pygame
import sys
import math
import random
from enum import Enum

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 800
GRID_SIZE = 40
CELL_SIZE = WINDOW_HEIGHT // GRID_SIZE
INFO_PANEL_WIDTH = 200

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
GREY = (220, 220, 220)
DARK_GREY = (128, 128, 128)
YELLOW = (255, 255, 0)
PURPLE = (255, 0, 255)
ORANGE = (255, 165, 0)
CYAN = (0, 255, 255)
LIGHT_BLUE = (173, 216, 230)
LIGHT_GREEN = (144, 238, 144)
PINK = (255, 192, 203)

# Create screen
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Interactive A* Pathfinding with Maze Generation")

# Fonts
font = pygame.font.Font(None, 24)
small_font = pygame.font.Font(None, 18)
large_font = pygame.font.Font(None, 36)

class Mode(Enum):
    PLACE_START = "place_start"
    PLACE_END = "place_end"
    PLACE_OBSTACLE = "place_obstacle"
    REMOVE_OBSTACLE = "remove_obstacle"

class Node:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.f = 0
        self.g = 0
        self.h = 0
        self.neighbors = []
        self.previous = None
        self.is_obstacle = False
        self.is_start = False
        self.is_end = False
        self.is_path = False
        self.is_open = False
        self.is_closed = False
        self.movement_cost = 1

    def reset(self):
        """Reset node for new pathfinding"""
        self.f = 0
        self.g = 0
        self.h = 0
        self.previous = None
        self.is_path = False
        self.is_open = False
        self.is_closed = False

    def add_neighbors(self, grid):
        """Add valid neighbors to this node"""
        self.neighbors = []
        
        # 8-directional movement
        directions = [
            (0, -1), (0, 1), (-1, 0), (1, 0),  # Cardinal
            (-1, -1), (-1, 1), (1, -1), (1, 1)  # Diagonal
        ]
        
        for dx, dy in directions:
            new_x, new_y = self.x + dx, self.y + dy
            
            if 0 <= new_x < GRID_SIZE and 0 <= new_y < GRID_SIZE:
                neighbor = grid[new_x][new_y]
                if not neighbor.is_obstacle:
                    self.neighbors.append(neighbor)

    def draw(self, screen):
        """Draw the node with appropriate color"""
        rect = pygame.Rect(self.x * CELL_SIZE, self.y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        
        if self.is_start:
            pygame.draw.rect(screen, GREEN, rect)
            # Draw start symbol
            center = (self.x * CELL_SIZE + CELL_SIZE // 2, self.y * CELL_SIZE + CELL_SIZE // 2)
            pygame.draw.circle(screen, WHITE, center, CELL_SIZE // 4, 2)
        elif self.is_end:
            pygame.draw.rect(screen, RED, rect)
            # Draw end symbol
            center = (self.x * CELL_SIZE + CELL_SIZE // 2, self.y * CELL_SIZE + CELL_SIZE // 2)
            pygame.draw.circle(screen, WHITE, center, CELL_SIZE // 4)
        elif self.is_obstacle:
            pygame.draw.rect(screen, BLACK, rect)
        elif self.is_path:
            pygame.draw.rect(screen, BLUE, rect)
        elif self.is_closed:
            pygame.draw.rect(screen, LIGHT_BLUE, rect)
        elif self.is_open:
            pygame.draw.rect(screen, LIGHT_GREEN, rect)
        else:
            pygame.draw.rect(screen, WHITE, rect)
        
        # Draw border
        pygame.draw.rect(screen, GREY, rect, 1)

class MazeGenerator:
    @staticmethod
    def generate_random_maze(grid, density=0.3):
        """Generate random obstacles"""
        for row in grid:
            for node in row:
                if not node.is_start and not node.is_end:
                    node.is_obstacle = random.random() < density

    @staticmethod
    def generate_maze_walls(grid):
        """Generate maze-like walls"""
        # Clear existing obstacles
        for row in grid:
            for node in row:
                if not node.is_start and not node.is_end:
                    node.is_obstacle = False
        
        # Create walls at regular intervals
        for x in range(0, GRID_SIZE, 4):
            for y in range(GRID_SIZE):
                if not grid[x][y].is_start and not grid[x][y].is_end:
                    grid[x][y].is_obstacle = True
        
        for y in range(0, GRID_SIZE, 4):
            for x in range(GRID_SIZE):
                if not grid[x][y].is_start and not grid[x][y].is_end:
                    grid[x][y].is_obstacle = True
        
        # Add some random gaps
        for _ in range(GRID_SIZE * 2):
            x = random.randint(0, GRID_SIZE - 1)
            y = random.randint(0, GRID_SIZE - 1)
            if not grid[x][y].is_start and not grid[x][y].is_end:
                grid[x][y].is_obstacle = False

    @staticmethod
    def generate_spiral_maze(grid):
        """Generate a spiral pattern"""
        center_x, center_y = GRID_SIZE // 2, GRID_SIZE // 2
        
        for row in grid:
            for node in row:
                if not node.is_start and not node.is_end:
                    node.is_obstacle = False
        
        # Create spiral
        angle = 0
        radius = 1
        while radius < GRID_SIZE // 2:
            x = int(center_x + radius * math.cos(angle))
            y = int(center_y + radius * math.sin(angle))
            
            if 0 <= x < GRID_SIZE and 0 <= y < GRID_SIZE:
                if not grid[x][y].is_start and not grid[x][y].is_end:
                    grid[x][y].is_obstacle = True
            
            angle += 0.2
            radius += 0.05

class PathfindingVisualizer:
    def __init__(self):
        self.grid = []
        self.open_set = []
        self.closed_set = []
        self.start = None
        self.end = None
        self.path = []
        self.current_mode = Mode.PLACE_OBSTACLE
        self.algorithm_running = False
        self.algorithm_finished = False
        self.show_process = True
        self.speed = 10  # Faster default speed
        self.diagonal_movement = True
        self.algorithm_type = "A*"  # Could be extended for other algorithms
        
        self.initialize_grid()
        
    def initialize_grid(self):
        """Initialize the grid with nodes"""
        self.grid = []
        for x in range(GRID_SIZE):
            self.grid.append([])
            for y in range(GRID_SIZE):
                self.grid[x].append(Node(x, y))
        
        # Set default positions
        self.start = self.grid[2][2]
        self.start.is_start = True
        self.end = self.grid[GRID_SIZE-3][GRID_SIZE-3]
        self.end.is_end = True
        
        # Add neighbors
        self.update_neighbors()

    def update_neighbors(self):
        """Update neighbors for all nodes"""
        for x in range(GRID_SIZE):
            for y in range(GRID_SIZE):
                self.grid[x][y].add_neighbors(self.grid)

    def reset_pathfinding(self):
        """Reset pathfinding state while keeping obstacles"""
        self.open_set = []
        self.closed_set = []
        self.path = []
        self.algorithm_running = False
        self.algorithm_finished = False
        
        for row in self.grid:
            for node in row:
                node.reset()

    def clear_grid(self):
        """Clear all obstacles and reset"""
        for row in self.grid:
            for node in row:
                if not node.is_start and not node.is_end:
                    node.is_obstacle = False
        self.reset_pathfinding()
        self.update_neighbors()

    def heuristic(self, node1, node2):
        """Calculate heuristic distance"""
        if self.diagonal_movement:
            # Euclidean distance
            return math.sqrt((node1.x - node2.x)**2 + (node1.y - node2.y)**2)
        else:
            # Manhattan distance
            return abs(node1.x - node2.x) + abs(node1.y - node2.y)

    def get_node_at_pos(self, pos):
        """Get node at screen position"""
        x, y = pos
        if x < WINDOW_HEIGHT:  # Only in grid area
            grid_x = x // CELL_SIZE
            grid_y = y // CELL_SIZE
            if 0 <= grid_x < GRID_SIZE and 0 <= grid_y < GRID_SIZE:
                return self.grid[grid_x][grid_y]
        return None

    def handle_mouse_click(self, pos, button):
        """Handle mouse clicks on the grid"""
        node = self.get_node_at_pos(pos)
        if not node or self.algorithm_running:
            return

        if self.current_mode == Mode.PLACE_START:
            if self.start:
                self.start.is_start = False
            node.is_start = True
            node.is_obstacle = False
            node.is_end = False
            self.start = node
            
        elif self.current_mode == Mode.PLACE_END:
            if self.end:
                self.end.is_end = False
            node.is_end = True
            node.is_obstacle = False
            node.is_start = False
            self.end = node
            
        elif self.current_mode == Mode.PLACE_OBSTACLE:
            if not node.is_start and not node.is_end:
                node.is_obstacle = True
                
        elif self.current_mode == Mode.REMOVE_OBSTACLE:
            if not node.is_start and not node.is_end:
                node.is_obstacle = False

        self.update_neighbors()

    def reconstruct_path(self, current):
        """Reconstruct path from end to start"""
        path = []
        while current.previous:
            path.append(current)
            current.is_path = True
            current = current.previous
        return path

    def step_algorithm(self):
        """Perform one step of A* algorithm"""
        if not self.open_set:
            return False  # No solution
            
        # Find node with lowest f score
        current = min(self.open_set, key=lambda node: node.f)
        
        if current == self.end:
            # Found path
            self.path = self.reconstruct_path(current)
            self.algorithm_finished = True
            return True
            
        self.open_set.remove(current)
        self.closed_set.append(current)
        current.is_open = False
        current.is_closed = True
        
        # Check neighbors
        for neighbor in current.neighbors:
            if neighbor in self.closed_set:
                continue
                
            # Calculate cost
            if abs(neighbor.x - current.x) + abs(neighbor.y - current.y) == 2:
                # Diagonal movement
                tentative_g = current.g + math.sqrt(2)
            else:
                # Cardinal movement
                tentative_g = current.g + 1
                
            if neighbor not in self.open_set:
                self.open_set.append(neighbor)
                neighbor.is_open = True
            elif tentative_g >= neighbor.g:
                continue
                
            neighbor.previous = current
            neighbor.g = tentative_g
            neighbor.h = self.heuristic(neighbor, self.end)
            neighbor.f = neighbor.g + neighbor.h
            
        return True

    def start_algorithm(self):
        """Start the A* algorithm"""
        if not self.start or not self.end:
            return False
            
        self.reset_pathfinding()
        self.open_set = [self.start]
        self.start.is_open = True
        self.algorithm_running = True
        return True

    def draw_grid(self):
        """Draw the entire grid"""
        for row in self.grid:
            for node in row:
                node.draw(screen)

    def draw_info_panel(self):
        """Draw the information panel"""
        panel_x = WINDOW_HEIGHT + 10
        y = 20
        
        # Title
        title = large_font.render("A* Pathfinder", True, BLACK)
        screen.blit(title, (panel_x, y))
        y += 50
        
        # Mode indicator
        mode_text = {
            Mode.PLACE_START: "Place Start (S)",
            Mode.PLACE_END: "Place End (E)",
            Mode.PLACE_OBSTACLE: "Place Obstacle (O)",
            Mode.REMOVE_OBSTACLE: "Remove Obstacle (R)"
        }
        mode = small_font.render(f"Mode: {mode_text[self.current_mode]}", True, BLACK)
        screen.blit(mode, (panel_x, y))
        y += 25
        
        # Controls
        controls = [
            "=== CONTROLS ===",
            "S - Set Start mode",
            "E - Set End mode", 
            "O - Place obstacles",
            "R - Remove obstacles",
            "",
            "SPACE - Start/Stop/Reset",
            "C - Clear all obstacles",
            "D - Toggle diagonal move",
            "",
            "=== MAZE GENERATION ===",
            "1 - Random maze",
            "2 - Wall maze",
            "3 - Spiral maze",
            "",
            "+/- - Speed control",
            "V - Toggle visualization"
        ]
        
        for instruction in controls:
            if instruction.startswith("==="):
                text = small_font.render(instruction, True, BLUE)
            else:
                text = small_font.render(instruction, True, BLACK)
            screen.blit(text, (panel_x, y))
            y += 18
        
        y += 10
        
        # Status
        if self.algorithm_running:
            status = font.render("Status: RUNNING", True, GREEN)
        elif self.algorithm_finished:
            if self.path:
                status = font.render("Status: PATH FOUND", True, BLUE)
            else:
                status = font.render("Status: NO SOLUTION", True, RED)
        else:
            status = font.render("Status: Ready", True, BLACK)
        screen.blit(status, (panel_x, y))
        y += 25
        
        # Statistics
        if self.algorithm_finished and self.path:
            path_length = small_font.render(f"Path length: {len(self.path)} nodes", True, BLACK)
            screen.blit(path_length, (panel_x, y))
            y += 20
            
            distance = sum(math.sqrt(2) if abs(self.path[i].x - self.path[i-1].x) + 
                          abs(self.path[i].y - self.path[i-1].y) == 2 else 1 
                          for i in range(1, len(self.path)))
            distance_text = small_font.render(f"Distance: {distance:.2f}", True, BLACK)
            screen.blit(distance_text, (panel_x, y))
            y += 20
            
        open_count = small_font.render(f"Open nodes: {len(self.open_set)}", True, BLACK)
        screen.blit(open_count, (panel_x, y))
        y += 20
        
        closed_count = small_font.render(f"Closed nodes: {len(self.closed_set)}", True, BLACK)
        screen.blit(closed_count, (panel_x, y))
        y += 20
        
        diagonal_text = small_font.render(f"Diagonal: {'ON' if self.diagonal_movement else 'OFF'}", True, BLACK)
        screen.blit(diagonal_text, (panel_x, y))
        y += 20
        
        speed_text = small_font.render(f"Speed: {100 - self.speed}%", True, BLACK)
        screen.blit(speed_text, (panel_x, y))
        y += 20
        
        viz_text = small_font.render(f"Visualization: {'ON' if self.show_process else 'OFF'}", True, BLACK)
        screen.blit(viz_text, (panel_x, y))

def main():
    visualizer = PathfindingVisualizer()
    clock = pygame.time.Clock()
    running = True
    dragging = False
    
    print("Interactive A* Pathfinding Visualization")
    print("Use keyboard shortcuts and mouse to interact!")
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_s:
                    visualizer.current_mode = Mode.PLACE_START
                elif event.key == pygame.K_e:
                    visualizer.current_mode = Mode.PLACE_END
                elif event.key == pygame.K_o:
                    visualizer.current_mode = Mode.PLACE_OBSTACLE
                elif event.key == pygame.K_r:
                    visualizer.current_mode = Mode.REMOVE_OBSTACLE
                elif event.key == pygame.K_SPACE:
                    if not visualizer.algorithm_running and not visualizer.algorithm_finished:
                        visualizer.start_algorithm()
                    elif visualizer.algorithm_running:
                        visualizer.algorithm_running = False
                    else:
                        visualizer.reset_pathfinding()
                elif event.key == pygame.K_c:
                    visualizer.clear_grid()
                elif event.key == pygame.K_d:
                    visualizer.diagonal_movement = not visualizer.diagonal_movement
                elif event.key == pygame.K_v:
                    visualizer.show_process = not visualizer.show_process
                elif event.key == pygame.K_PLUS or event.key == pygame.K_EQUALS:
                    visualizer.speed = max(1, visualizer.speed - 10)
                elif event.key == pygame.K_MINUS:
                    visualizer.speed = min(100, visualizer.speed + 10)
                elif event.key == pygame.K_1:
                    MazeGenerator.generate_random_maze(visualizer.grid, 0.3)
                    visualizer.update_neighbors()
                    visualizer.reset_pathfinding()
                elif event.key == pygame.K_2:
                    MazeGenerator.generate_maze_walls(visualizer.grid)
                    visualizer.update_neighbors()
                    visualizer.reset_pathfinding()
                elif event.key == pygame.K_3:
                    MazeGenerator.generate_spiral_maze(visualizer.grid)
                    visualizer.update_neighbors()
                    visualizer.reset_pathfinding()
                    
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    visualizer.handle_mouse_click(event.pos, 1)
                    dragging = True
                elif event.button == 3:  # Right click - quick obstacle toggle
                    node = visualizer.get_node_at_pos(event.pos)
                    if node and not node.is_start and not node.is_end and not visualizer.algorithm_running:
                        node.is_obstacle = not node.is_obstacle
                        visualizer.update_neighbors()
                        
            elif event.type == pygame.MOUSEBUTTONUP:
                dragging = False
                
            elif event.type == pygame.MOUSEMOTION and dragging:
                visualizer.handle_mouse_click(event.pos, 1)
        
        # Algorithm step
        if visualizer.algorithm_running:
            if not visualizer.step_algorithm():
                visualizer.algorithm_running = False
                print("No solution found!")
            
            if visualizer.show_process:
                pygame.time.wait(visualizer.speed)
        
        # Draw everything
        screen.fill(WHITE)
        
        # Draw grid area background
        pygame.draw.rect(screen, WHITE, (0, 0, WINDOW_HEIGHT, WINDOW_HEIGHT))
        
        # Draw info panel background
        pygame.draw.rect(screen, GREY, (WINDOW_HEIGHT, 0, INFO_PANEL_WIDTH, WINDOW_HEIGHT))
        pygame.draw.line(screen, BLACK, (WINDOW_HEIGHT, 0), (WINDOW_HEIGHT, WINDOW_HEIGHT), 2)
        
        visualizer.draw_grid()
        visualizer.draw_info_panel()
        
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()