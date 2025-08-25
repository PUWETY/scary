"""
Enhanced Game Development Tools
Provides comprehensive 2D game creation, HTML5 games, and interactive applications.
"""

import os
import time
import json
import logging
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, List, Any, Optional, Union, Tuple
import shutil

try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False
    logging.warning("Pygame not available. Game development will be limited.")

from enhanced_agent_core import ToolMetadata, ToolResult, ToolCategory

logger = logging.getLogger(__name__)

class Enhanced2DGameEngine:
    """Enhanced 2D game engine with comprehensive features."""
    
    def __init__(self):
        self.games_directory = Path("games")
        self.games_directory.mkdir(exist_ok=True)
        self.templates_directory = Path(__file__).parent / "game_templates"
        self.templates_directory.mkdir(exist_ok=True)
        
        # Game templates
        self.game_templates = {
            "snake": {
                "name": "Snake Game",
                "description": "Classic snake game with score tracking",
                "files": ["snake_game.py", "assets/snake_sprites.png"],
                "dependencies": ["pygame"]
            },
            "platformer": {
                "name": "Platform Game",
                "description": "Side-scrolling platform game with physics",
                "files": ["platformer_game.py", "assets/player_sprite.png", "assets/tiles.png"],
                "dependencies": ["pygame"]
            },
            "puzzle": {
                "name": "Puzzle Game",
                "description": "Match-3 puzzle game with animations",
                "files": ["puzzle_game.py", "assets/gems.png"],
                "dependencies": ["pygame"]
            },
            "shooter": {
                "name": "Space Shooter",
                "description": "Top-down space shooter with enemies",
                "files": ["shooter_game.py", "assets/spaceship.png", "assets/enemies.png"],
                "dependencies": ["pygame"]
            },
            "html5_canvas": {
                "name": "HTML5 Canvas Game",
                "description": "Web-based game using HTML5 Canvas",
                "files": ["index.html", "game.js", "style.css"],
                "dependencies": []
            },
            "react_game": {
                "name": "React Game",
                "description": "Interactive game built with React",
                "files": ["src/Game.jsx", "src/components/", "package.json"],
                "dependencies": ["react", "react-dom"]
            }
        }
    
    def create_game_project(self, game_name: str, template: str, output_directory: str) -> ToolResult:
        """Create a new game project from template."""
        try:
            start_time = time.time()
            
            if template not in self.game_templates:
                return ToolResult(
                    success=False,
                    error=f"Unknown template: {template}. Available: {list(self.game_templates.keys())}",
                    metadata={"available_templates": list(self.game_templates.keys())}
                )
            
            output_path = Path(output_directory) / game_name
            output_path.mkdir(parents=True, exist_ok=True)
            
            template_info = self.game_templates[template]
            created_files = []
            
            # Create game files based on template
            if template == "snake":
                created_files.extend(self._create_snake_game(output_path))
            elif template == "platformer":
                created_files.extend(self._create_platformer_game(output_path))
            elif template == "puzzle":
                created_files.extend(self._create_puzzle_game(output_path))
            elif template == "shooter":
                created_files.extend(self._create_shooter_game(output_path))
            elif template == "html5_canvas":
                created_files.extend(self._create_html5_game(output_path))
            elif template == "react_game":
                created_files.extend(self._create_react_game(output_path))
            
            # Create README
            readme_content = f"""# {game_name}

{template_info['description']}

## How to Run

"""
            
            if template in ["snake", "platformer", "puzzle", "shooter"]:
                readme_content += """### Python Game
1. Install dependencies: `pip install pygame`
2. Run the game: `python main.py`

### Controls
- Arrow keys or WASD to move
- Space to interact/shoot
- ESC to quit

"""
            elif template == "html5_canvas":
                readme_content += """### HTML5 Game
1. Open `index.html` in a web browser
2. Or serve with a local web server:
   ```
   python -m http.server 8000
   ```
   Then visit http://localhost:8000

"""
            elif template == "react_game":
                readme_content += """### React Game
1. Install dependencies: `npm install`
2. Start development server: `npm start`
3. Open http://localhost:3000 in browser

"""
            
            readme_content += f"""## Features
- Responsive controls
- Score tracking
- Game over detection
- Restart functionality

## Template: {template_info['name']}
Generated by Enhanced AI Agent Game Engine
"""
            
            readme_path = output_path / "README.md"
            with open(readme_path, 'w') as f:
                f.write(readme_content)
            created_files.append(str(readme_path))
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "game_name": game_name,
                    "template": template,
                    "output_directory": str(output_path.absolute()),
                    "created_files": created_files,
                    "file_count": len(created_files),
                    "template_info": template_info
                },
                execution_time=execution_time,
                metadata={"operation": "create_game_project", "template_used": template}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to create game project: {str(e)}",
                metadata={"game_name": game_name, "template": template, "error_type": type(e).__name__}
            )
    
    def _create_snake_game(self, output_path: Path) -> List[str]:
        """Create Snake game files."""
        created_files = []
        
        # Main game file
        snake_code = '''import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
GRID_SIZE = 20
GRID_WIDTH = WINDOW_WIDTH // GRID_SIZE
GRID_HEIGHT = WINDOW_HEIGHT // GRID_SIZE

# Colors
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
WHITE = (255, 255, 255)
DARK_GREEN = (0, 200, 0)

class Snake:
    def __init__(self):
        self.positions = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.direction = (1, 0)
        self.grow = False
    
    def move(self):
        head_x, head_y = self.positions[0]
        dir_x, dir_y = self.direction
        new_head = (head_x + dir_x, head_y + dir_y)
        
        # Check boundaries
        if (new_head[0] < 0 or new_head[0] >= GRID_WIDTH or
            new_head[1] < 0 or new_head[1] >= GRID_HEIGHT):
            return False
        
        # Check self collision
        if new_head in self.positions:
            return False
        
        self.positions.insert(0, new_head)
        
        if not self.grow:
            self.positions.pop()
        else:
            self.grow = False
        
        return True
    
    def change_direction(self, direction):
        # Prevent reversing
        if (direction[0] * -1, direction[1] * -1) != self.direction:
            self.direction = direction
    
    def eat_food(self):
        self.grow = True
    
    def draw(self, screen):
        for i, pos in enumerate(self.positions):
            x, y = pos
            color = GREEN if i == 0 else DARK_GREEN
            rect = pygame.Rect(x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, BLACK, rect, 1)

class Food:
    def __init__(self):
        self.position = self.generate_position()
    
    def generate_position(self):
        return (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
    
    def draw(self, screen):
        x, y = self.position
        rect = pygame.Rect(x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
        pygame.draw.rect(screen, RED, rect)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Snake Game")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.reset_game()
    
    def reset_game(self):
        self.snake = Snake()
        self.food = Food()
        self.score = 0
        self.game_over = False
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                elif event.key == pygame.K_r and self.game_over:
                    self.reset_game()
                elif not self.game_over:
                    if event.key in [pygame.K_UP, pygame.K_w]:
                        self.snake.change_direction((0, -1))
                    elif event.key in [pygame.K_DOWN, pygame.K_s]:
                        self.snake.change_direction((0, 1))
                    elif event.key in [pygame.K_LEFT, pygame.K_a]:
                        self.snake.change_direction((-1, 0))
                    elif event.key in [pygame.K_RIGHT, pygame.K_d]:
                        self.snake.change_direction((1, 0))
        return True
    
    def update(self):
        if not self.game_over:
            if not self.snake.move():
                self.game_over = True
            
            # Check food collision
            if self.snake.positions[0] == self.food.position:
                self.snake.eat_food()
                self.score += 10
                # Generate new food position
                while self.food.position in self.snake.positions:
                    self.food.position = self.food.generate_position()
    
    def draw(self):
        self.screen.fill(BLACK)
        
        if not self.game_over:
            self.snake.draw(self.screen)
            self.food.draw(self.screen)
        
        # Draw score
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        # Draw game over screen
        if self.game_over:
            game_over_text = self.font.render("Game Over! Press R to restart", True, WHITE)
            text_rect = game_over_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
            self.screen.blit(game_over_text, text_rect)
        
        pygame.display.flip()
    
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(10)  # 10 FPS
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
'''
        
        main_file = output_path / "main.py"
        with open(main_file, 'w') as f:
            f.write(snake_code)
        created_files.append(str(main_file))
        
        # Create assets directory
        assets_dir = output_path / "assets"
        assets_dir.mkdir(exist_ok=True)
        
        # Create a simple sprite placeholder
        sprite_info = assets_dir / "sprites_info.txt"
        with open(sprite_info, 'w') as f:
            f.write("Snake game uses colored rectangles for graphics.\nNo external sprites required.")
        created_files.append(str(sprite_info))
        
        return created_files
    
    def _create_platformer_game(self, output_path: Path) -> List[str]:
        """Create Platformer game files."""
        created_files = []
        
        platformer_code = '''import pygame
import sys

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 600
GRAVITY = 0.8
JUMP_STRENGTH = -15
PLAYER_SPEED = 5

# Colors
SKY_BLUE = (135, 206, 235)
BROWN = (139, 69, 19)
GREEN = (34, 139, 34)
RED = (255, 0, 0)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 32
        self.height = 48
        self.vel_x = 0
        self.vel_y = 0
        self.on_ground = False
        self.rect = pygame.Rect(x, y, self.width, self.height)
    
    def update(self, platforms):
        # Handle input
        keys = pygame.key.get_pressed()
        self.vel_x = 0
        
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vel_x = -PLAYER_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vel_x = PLAYER_SPEED
        if (keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]) and self.on_ground:
            self.vel_y = JUMP_STRENGTH
        
        # Apply gravity
        self.vel_y += GRAVITY
        
        # Update position
        self.x += self.vel_x
        self.y += self.vel_y
        
        # Update rect
        self.rect.x = self.x
        self.rect.y = self.y
        
        # Collision detection
        self.on_ground = False
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                # Landing on top
                if self.vel_y > 0 and self.rect.bottom <= platform.rect.top + 10:
                    self.rect.bottom = platform.rect.top
                    self.y = self.rect.y
                    self.vel_y = 0
                    self.on_ground = True
                # Hitting from below
                elif self.vel_y < 0 and self.rect.top >= platform.rect.bottom - 10:
                    self.rect.top = platform.rect.bottom
                    self.y = self.rect.y
                    self.vel_y = 0
                # Hitting from sides
                else:
                    if self.vel_x > 0:  # Moving right
                        self.rect.right = platform.rect.left
                    else:  # Moving left
                        self.rect.left = platform.rect.right
                    self.x = self.rect.x
        
        # Keep player in bounds
        if self.x < 0:
            self.x = 0
        elif self.x > WINDOW_WIDTH - self.width:
            self.x = WINDOW_WIDTH - self.width
        
        # Reset if falling off screen
        if self.y > WINDOW_HEIGHT:
            self.x = 100
            self.y = 100
            self.vel_y = 0
    
    def draw(self, screen):
        pygame.draw.rect(screen, RED, self.rect)
        # Draw eyes
        pygame.draw.circle(screen, WHITE, (int(self.x + 8), int(self.y + 12)), 4)
        pygame.draw.circle(screen, WHITE, (int(self.x + 24), int(self.y + 12)), 4)
        pygame.draw.circle(screen, BLACK, (int(self.x + 8), int(self.y + 12)), 2)
        pygame.draw.circle(screen, BLACK, (int(self.x + 24), int(self.y + 12)), 2)

class Platform:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
    
    def draw(self, screen):
        pygame.draw.rect(screen, BROWN, self.rect)
        pygame.draw.rect(screen, BLACK, self.rect, 2)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Platform Game")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        
        # Create player
        self.player = Player(100, 100)
        
        # Create platforms
        self.platforms = [
            Platform(0, WINDOW_HEIGHT - 40, WINDOW_WIDTH, 40),  # Ground
            Platform(200, 500, 200, 20),
            Platform(500, 400, 150, 20),
            Platform(300, 300, 100, 20),
            Platform(700, 250, 200, 20),
            Platform(150, 200, 100, 20),
            Platform(800, 150, 150, 20),
        ]
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
        return True
    
    def update(self):
        self.player.update(self.platforms)
    
    def draw(self):
        self.screen.fill(SKY_BLUE)
        
        # Draw platforms
        for platform in self.platforms:
            platform.draw(self.screen)
        
        # Draw player
        self.player.draw(self.screen)
        
        # Draw instructions
        instructions = [
            "Arrow Keys or WASD to move",
            "Space/Up/W to jump",
            "ESC to quit"
        ]
        
        for i, instruction in enumerate(instructions):
            text = pygame.font.Font(None, 24).render(instruction, True, BLACK)
            self.screen.blit(text, (10, 10 + i * 25))
        
        pygame.display.flip()
    
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(60)  # 60 FPS
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
'''
        
        main_file = output_path / "main.py"
        with open(main_file, 'w') as f:
            f.write(platformer_code)
        created_files.append(str(main_file))
        
        return created_files
    
    def _create_puzzle_game(self, output_path: Path) -> List[str]:
        """Create Puzzle game files."""
        created_files = []
        
        puzzle_code = '''import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 600
WINDOW_HEIGHT = 700
GRID_SIZE = 8
CELL_SIZE = 60
GRID_OFFSET_X = (WINDOW_WIDTH - GRID_SIZE * CELL_SIZE) // 2
GRID_OFFSET_Y = 100

# Colors
COLORS = [
    (255, 0, 0),    # Red
    (0, 255, 0),    # Green
    (0, 0, 255),    # Blue
    (255, 255, 0),  # Yellow
    (255, 0, 255),  # Magenta
    (0, 255, 255),  # Cyan
    (255, 165, 0),  # Orange
]

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)

class Gem:
    def __init__(self, color_index):
        self.color_index = color_index
        self.color = COLORS[color_index]
    
    def draw(self, screen, x, y):
        rect = pygame.Rect(x, y, CELL_SIZE - 2, CELL_SIZE - 2)
        pygame.draw.rect(screen, self.color, rect)
        pygame.draw.rect(screen, BLACK, rect, 2)
        
        # Draw gem shape
        center_x = x + CELL_SIZE // 2
        center_y = y + CELL_SIZE // 2
        points = [
            (center_x, center_y - 15),
            (center_x - 10, center_y - 5),
            (center_x - 10, center_y + 5),
            (center_x, center_y + 15),
            (center_x + 10, center_y + 5),
            (center_x + 10, center_y - 5),
        ]
        pygame.draw.polygon(screen, WHITE, points)

class PuzzleGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Match-3 Puzzle Game")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        
        self.grid = []
        self.selected = None
        self.score = 0
        self.moves = 0
        
        self.init_grid()
    
    def init_grid(self):
        """Initialize the game grid with random gems."""
        self.grid = []
        for row in range(GRID_SIZE):
            grid_row = []
            for col in range(GRID_SIZE):
                color_index = random.randint(0, len(COLORS) - 1)
                grid_row.append(Gem(color_index))
            self.grid.append(grid_row)
        
        # Remove initial matches
        self.remove_matches()
        self.fill_empty_spaces()
    
    def get_grid_pos(self, mouse_pos):
        """Convert mouse position to grid coordinates."""
        x, y = mouse_pos
        if (GRID_OFFSET_X <= x < GRID_OFFSET_X + GRID_SIZE * CELL_SIZE and
            GRID_OFFSET_Y <= y < GRID_OFFSET_Y + GRID_SIZE * CELL_SIZE):
            col = (x - GRID_OFFSET_X) // CELL_SIZE
            row = (y - GRID_OFFSET_Y) // CELL_SIZE
            return row, col
        return None
    
    def is_adjacent(self, pos1, pos2):
        """Check if two positions are adjacent."""
        row1, col1 = pos1
        row2, col2 = pos2
        return abs(row1 - row2) + abs(col1 - col2) == 1
    
    def swap_gems(self, pos1, pos2):
        """Swap two gems."""
        row1, col1 = pos1
        row2, col2 = pos2
        self.grid[row1][col1], self.grid[row2][col2] = self.grid[row2][col2], self.grid[row1][col1]
    
    def find_matches(self):
        """Find all matches of 3 or more gems."""
        matches = set()
        
        # Check horizontal matches
        for row in range(GRID_SIZE):
            count = 1
            current_color = self.grid[row][0].color_index
            for col in range(1, GRID_SIZE):
                if self.grid[row][col].color_index == current_color:
                    count += 1
                else:
                    if count >= 3:
                        for c in range(col - count, col):
                            matches.add((row, c))
                    count = 1
                    current_color = self.grid[row][col].color_index
            if count >= 3:
                for c in range(GRID_SIZE - count, GRID_SIZE):
                    matches.add((row, c))
        
        # Check vertical matches
        for col in range(GRID_SIZE):
            count = 1
            current_color = self.grid[0][col].color_index
            for row in range(1, GRID_SIZE):
                if self.grid[row][col].color_index == current_color:
                    count += 1
                else:
                    if count >= 3:
                        for r in range(row - count, row):
                            matches.add((r, col))
                    count = 1
                    current_color = self.grid[row][col].color_index
            if count >= 3:
                for r in range(GRID_SIZE - count, GRID_SIZE):
                    matches.add((r, col))
        
        return matches
    
    def remove_matches(self):
        """Remove matched gems and update score."""
        matches = self.find_matches()
        if matches:
            self.score += len(matches) * 10
            for row, col in matches:
                self.grid[row][col] = None
            return True
        return False
    
    def fill_empty_spaces(self):
        """Fill empty spaces by dropping gems down and adding new ones."""
        # Drop existing gems
        for col in range(GRID_SIZE):
            # Collect non-None gems
            gems = [self.grid[row][col] for row in range(GRID_SIZE) if self.grid[row][col] is not None]
            
            # Fill from bottom
            for row in range(GRID_SIZE):
                if row < len(gems):
                    self.grid[GRID_SIZE - 1 - row][col] = gems[len(gems) - 1 - row]
                else:
                    self.grid[GRID_SIZE - 1 - row][col] = Gem(random.randint(0, len(COLORS) - 1))
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                elif event.key == pygame.K_r:
                    self.init_grid()
                    self.score = 0
                    self.moves = 0
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    grid_pos = self.get_grid_pos(event.pos)
                    if grid_pos:
                        if self.selected is None:
                            self.selected = grid_pos
                        elif self.selected == grid_pos:
                            self.selected = None
                        elif self.is_adjacent(self.selected, grid_pos):
                            # Try to swap
                            self.swap_gems(self.selected, grid_pos)
                            
                            # Check if swap creates matches
                            if self.find_matches():
                                self.moves += 1
                                # Process all matches
                                while self.remove_matches():
                                    self.fill_empty_spaces()
                            else:
                                # Swap back if no matches
                                self.swap_gems(self.selected, grid_pos)
                            
                            self.selected = None
                        else:
                            self.selected = grid_pos
        return True
    
    def draw(self):
        self.screen.fill(WHITE)
        
        # Draw title
        title = self.font.render("Match-3 Puzzle Game", True, BLACK)
        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, 30))
        self.screen.blit(title, title_rect)
        
        # Draw score and moves
        score_text = pygame.font.Font(None, 24).render(f"Score: {self.score}", True, BLACK)
        moves_text = pygame.font.Font(None, 24).render(f"Moves: {self.moves}", True, BLACK)
        self.screen.blit(score_text, (10, 60))
        self.screen.blit(moves_text, (10, 80))
        
        # Draw grid
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                x = GRID_OFFSET_X + col * CELL_SIZE
                y = GRID_OFFSET_Y + row * CELL_SIZE
                
                # Draw background
                rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(self.screen, GRAY, rect, 1)
                
                # Draw gem
                if self.grid[row][col]:
                    self.grid[row][col].draw(self.screen, x + 1, y + 1)
                
                # Highlight selected gem
                if self.selected == (row, col):
                    pygame.draw.rect(self.screen, BLACK, rect, 3)
        
        # Draw instructions
        instructions = [
            "Click gems to select and swap adjacent ones",
            "Match 3 or more gems to score points",
            "R to restart, ESC to quit"
        ]
        
        for i, instruction in enumerate(instructions):
            text = pygame.font.Font(None, 20).render(instruction, True, BLACK)
            self.screen.blit(text, (10, WINDOW_HEIGHT - 60 + i * 20))
        
        pygame.display.flip()
    
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.draw()
            self.clock.tick(60)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = PuzzleGame()
    game.run()
'''
        
        main_file = output_path / "main.py"
        with open(main_file, 'w') as f:
            f.write(puzzle_code)
        created_files.append(str(main_file))
        
        return created_files
    
    def _create_shooter_game(self, output_path: Path) -> List[str]:
        """Create Space Shooter game files."""
        created_files = []
        
        shooter_code = '''import pygame
import random
import math
import sys

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
PLAYER_SPEED = 5
BULLET_SPEED = 10
ENEMY_SPEED = 2
ENEMY_SPAWN_RATE = 60  # frames

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (0, 100, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)

class Player:
    def __init__(self):
        self.x = WINDOW_WIDTH // 2
        self.y = WINDOW_HEIGHT - 60
        self.width = 40
        self.height = 30
        self.speed = PLAYER_SPEED
        self.health = 100
        self.max_health = 100
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
    
    def update(self):
        keys = pygame.key.get_pressed()
        
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.y += self.speed
        
        # Keep player in bounds
        self.x = max(0, min(WINDOW_WIDTH - self.width, self.x))
        self.y = max(0, min(WINDOW_HEIGHT - self.height, self.y))
        
        self.rect.x = self.x
        self.rect.y = self.y
    
    def draw(self, screen):
        # Draw spaceship
        points = [
            (self.x + self.width // 2, self.y),
            (self.x, self.y + self.height),
            (self.x + self.width // 4, self.y + self.height - 5),
            (self.x + 3 * self.width // 4, self.y + self.height - 5),
            (self.x + self.width, self.y + self.height)
        ]
        pygame.draw.polygon(screen, BLUE, points)
        pygame.draw.polygon(screen, WHITE, points, 2)
        
        # Draw health bar
        health_width = 60
        health_height = 8
        health_x = self.x + (self.width - health_width) // 2
        health_y = self.y - 15
        
        # Background
        pygame.draw.rect(screen, RED, (health_x, health_y, health_width, health_height))
        # Health
        current_health_width = int((self.health / self.max_health) * health_width)
        pygame.draw.rect(screen, GREEN, (health_x, health_y, current_health_width, health_height))
        # Border
        pygame.draw.rect(screen, WHITE, (health_x, health_y, health_width, health_height), 1)

class Bullet:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 4
        self.height = 10
        self.speed = BULLET_SPEED
        self.rect = pygame.Rect(x, y, self.width, self.height)
    
    def update(self):
        self.y -= self.speed
        self.rect.y = self.y
    
    def draw(self, screen):
        pygame.draw.rect(screen, YELLOW, self.rect)
    
    def is_off_screen(self):
        return self.y < 0

class Enemy:
    def __init__(self):
        self.x = random.randint(0, WINDOW_WIDTH - 30)
        self.y = -30
        self.width = 30
        self.height = 30
        self.speed = random.uniform(1, ENEMY_SPEED)
        self.health = 20
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
    
    def update(self):
        self.y += self.speed
        self.rect.y = self.y
    
    def draw(self, screen):
        # Draw enemy ship
        pygame.draw.rect(screen, RED, self.rect)
        pygame.draw.rect(screen, WHITE, self.rect, 2)
        
        # Draw enemy details
        pygame.draw.circle(screen, WHITE, (int(self.x + self.width // 2), int(self.y + self.height // 2)), 5)
    
    def is_off_screen(self):
        return self.y > WINDOW_HEIGHT

class Explosion:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 5
        self.max_radius = 30
        self.growth_rate = 2
        self.alpha = 255
    
    def update(self):
        self.radius += self.growth_rate
        self.alpha = max(0, self.alpha - 10)
    
    def draw(self, screen):
        if self.alpha > 0:
            # Create surface for alpha blending
            explosion_surface = pygame.Surface((self.radius * 2, self.radius * 2))
            explosion_surface.set_alpha(self.alpha)
            
            colors = [YELLOW, RED, WHITE]
            for i, color in enumerate(colors):
                radius = max(1, self.radius - i * 5)
                pygame.draw.circle(explosion_surface, color, (self.radius, self.radius), radius)
            
            screen.blit(explosion_surface, (self.x - self.radius, self.y - self.radius))
    
    def is_finished(self):
        return self.alpha <= 0

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Space Shooter")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        
        self.player = Player()
        self.bullets = []
        self.enemies = []
        self.explosions = []
        
        self.score = 0
        self.enemy_spawn_timer = 0
        self.bullet_cooldown = 0
        self.game_over = False
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                elif event.key == pygame.K_r and self.game_over:
                    self.reset_game()
        
        # Handle shooting
        keys = pygame.key.get_pressed()
        if (keys[pygame.K_SPACE] or keys[pygame.K_RETURN]) and self.bullet_cooldown <= 0 and not self.game_over:
            bullet_x = self.player.x + self.player.width // 2 - 2
            bullet_y = self.player.y
            self.bullets.append(Bullet(bullet_x, bullet_y))
            self.bullet_cooldown = 10  # Cooldown frames
        
        return True
    
    def update(self):
        if self.game_over:
            return
        
        # Update bullet cooldown
        if self.bullet_cooldown > 0:
            self.bullet_cooldown -= 1
        
        # Update player
        self.player.update()
        
        # Update bullets
        for bullet in self.bullets[:]:
            bullet.update()
            if bullet.is_off_screen():
                self.bullets.remove(bullet)
        
        # Spawn enemies
        self.enemy_spawn_timer += 1
        if self.enemy_spawn_timer >= ENEMY_SPAWN_RATE:
            self.enemies.append(Enemy())
            self.enemy_spawn_timer = 0
        
        # Update enemies
        for enemy in self.enemies[:]:
            enemy.update()
            if enemy.is_off_screen():
                self.enemies.remove(enemy)
        
        # Update explosions
        for explosion in self.explosions[:]:
            explosion.update()
            if explosion.is_finished():
                self.explosions.remove(explosion)
        
        # Check bullet-enemy collisions
        for bullet in self.bullets[:]:
            for enemy in self.enemies[:]:
                if bullet.rect.colliderect(enemy.rect):
                    self.bullets.remove(bullet)
                    enemy.health -= 10
                    if enemy.health <= 0:
                        self.enemies.remove(enemy)
                        self.explosions.append(Explosion(enemy.x + enemy.width // 2, enemy.y + enemy.height // 2))
                        self.score += 10
                    break
        
        # Check player-enemy collisions
        for enemy in self.enemies[:]:
            if self.player.rect.colliderect(enemy.rect):
                self.enemies.remove(enemy)
                self.explosions.append(Explosion(enemy.x + enemy.width // 2, enemy.y + enemy.height // 2))
                self.player.health -= 20
                
                if self.player.health <= 0:
                    self.game_over = True
    
    def draw(self):
        # Draw starfield background
        self.screen.fill(BLACK)
        for i in range(50):
            x = random.randint(0, WINDOW_WIDTH)
            y = random.randint(0, WINDOW_HEIGHT)
            pygame.draw.circle(self.screen, WHITE, (x, y), 1)
        
        if not self.game_over:
            # Draw game objects
            self.player.draw(self.screen)
            
            for bullet in self.bullets:
                bullet.draw(self.screen)
            
            for enemy in self.enemies:
                enemy.draw(self.screen)
        
        # Draw explosions
        for explosion in self.explosions:
            explosion.draw(self.screen)
        
        # Draw UI
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        if self.game_over:
            game_over_text = self.font.render("Game Over! Press R to restart", True, WHITE)
            text_rect = game_over_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
            self.screen.blit(game_over_text, text_rect)
        
        # Draw instructions
        if not self.game_over:
            instructions = [
                "WASD/Arrows: Move",
                "Space/Enter: Shoot",
                "ESC: Quit"
            ]
            
            for i, instruction in enumerate(instructions):
                text = pygame.font.Font(None, 20).render(instruction, True, WHITE)
                self.screen.blit(text, (WINDOW_WIDTH - 150, 10 + i * 20))
        
        pygame.display.flip()
    
    def reset_game(self):
        self.player = Player()
        self.bullets = []
        self.enemies = []
        self.explosions = []
        self.score = 0
        self.enemy_spawn_timer = 0
        self.bullet_cooldown = 0
        self.game_over = False
    
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(60)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
'''
        
        main_file = output_path / "main.py"
        with open(main_file, 'w') as f:
            f.write(shooter_code)
        created_files.append(str(main_file))
        
        return created_files
    
    def _create_html5_game(self, output_path: Path) -> List[str]:
        """Create HTML5 Canvas game files."""
        created_files = []
        
        # HTML file
        html_content = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>HTML5 Canvas Game</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div class="game-container">
        <h1>HTML5 Canvas Game</h1>
        <div class="game-info">
            <div>Score: <span id="score">0</span></div>
            <div>Lives: <span id="lives">3</span></div>
        </div>
        <canvas id="gameCanvas" width="800" height="600"></canvas>
        <div class="controls">
            <p>Use WASD or Arrow Keys to move</p>
            <p>Space to shoot</p>
            <button id="startBtn">Start Game</button>
            <button id="pauseBtn">Pause</button>
            <button id="resetBtn">Reset</button>
        </div>
    </div>
    <script src="game.js"></script>
</body>
</html>'''
        
        html_file = output_path / "index.html"
        with open(html_file, 'w') as f:
            f.write(html_content)
        created_files.append(str(html_file))
        
        # CSS file
        css_content = '''body {
    margin: 0;
    padding: 20px;
    font-family: Arial, sans-serif;
    background: linear-gradient(135deg, #1e3c72, #2a5298);
    color: white;
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 100vh;
}

.game-container {
    text-align: center;
    background: rgba(0, 0, 0, 0.3);
    padding: 20px;
    border-radius: 10px;
    box-shadow: 0 0 20px rgba(0, 0, 0, 0.5);
}

h1 {
    margin-top: 0;
    color: #fff;
    text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.5);
}

.game-info {
    display: flex;
    justify-content: space-around;
    margin-bottom: 10px;
    font-size: 18px;
    font-weight: bold;
}

#gameCanvas {
    border: 2px solid #fff;
    background: #000;
    display: block;
    margin: 0 auto;
}

.controls {
    margin-top: 20px;
}

.controls p {
    margin: 5px 0;
    font-size: 14px;
}

button {
    background: #4CAF50;
    color: white;
    border: none;
    padding: 10px 20px;
    margin: 5px;
    border-radius: 5px;
    cursor: pointer;
    font-size: 16px;
    transition: background 0.3s;
}

button:hover {
    background: #45a049;
}

button:disabled {
    background: #666;
    cursor: not-allowed;
}

#pauseBtn {
    background: #ff9800;
}

#pauseBtn:hover {
    background: #e68900;
}

#resetBtn {
    background: #f44336;
}

#resetBtn:hover {
    background: #da190b;
}'''
        
        css_file = output_path / "style.css"
        with open(css_file, 'w') as f:
            f.write(css_content)
        created_files.append(str(css_file))
        
        # JavaScript game file
        js_content = '''class Game {
    constructor() {
        this.canvas = document.getElementById('gameCanvas');
        this.ctx = this.canvas.getContext('2d');
        this.width = this.canvas.width;
        this.height = this.canvas.height;
        
        this.player = {
            x: this.width / 2 - 15,
            y: this.height - 60,
            width: 30,
            height: 30,
            speed: 5,
            color: '#00ff00'
        };
        
        this.bullets = [];
        this.enemies = [];
        this.particles = [];
        
        this.score = 0;
        this.lives = 3;
        this.gameRunning = false;
        this.gamePaused = false;
        
        this.keys = {};
        this.lastEnemySpawn = 0;
        this.enemySpawnRate = 1000; // milliseconds
        
        this.setupEventListeners();
        this.setupUI();
    }
    
    setupEventListeners() {
        // Keyboard events
        document.addEventListener('keydown', (e) => {
            this.keys[e.code] = true;
            if (e.code === 'Space') {
                e.preventDefault();
                this.shoot();
            }
        });
        
        document.addEventListener('keyup', (e) => {
            this.keys[e.code] = false;
        });
        
        // Button events
        document.getElementById('startBtn').addEventListener('click', () => this.startGame());
        document.getElementById('pauseBtn').addEventListener('click', () => this.togglePause());
        document.getElementById('resetBtn').addEventListener('click', () => this.resetGame());
    }
    
    setupUI() {
        this.updateScore();
        this.updateLives();
    }
    
    startGame() {
        if (!this.gameRunning) {
            this.gameRunning = true;
            this.gamePaused = false;
            document.getElementById('startBtn').disabled = true;
            document.getElementById('pauseBtn').disabled = false;
            this.gameLoop();
        }
    }
    
    togglePause() {
        if (this.gameRunning) {
            this.gamePaused = !this.gamePaused;
            document.getElementById('pauseBtn').textContent = this.gamePaused ? 'Resume' : 'Pause';
        }
    }
    
    resetGame() {
        this.gameRunning = false;
        this.gamePaused = false;
        this.score = 0;
        this.lives = 3;
        this.bullets = [];
        this.enemies = [];
        this.particles = [];
        this.player.x = this.width / 2 - 15;
        this.player.y = this.height - 60;
        
        document.getElementById('startBtn').disabled = false;
        document.getElementById('pauseBtn').disabled = true;
        document.getElementById('pauseBtn').textContent = 'Pause';
        
        this.updateScore();
        this.updateLives();
        this.draw();
    }
    
    updateScore() {
        document.getElementById('score').textContent = this.score;
    }
    
    updateLives() {
        document.getElementById('lives').textContent = this.lives;
    }
    
    handleInput() {
        // Player movement
        if (this.keys['KeyA'] || this.keys['ArrowLeft']) {
            this.player.x = Math.max(0, this.player.x - this.player.speed);
        }
        if (this.keys['KeyD'] || this.keys['ArrowRight']) {
            this.player.x = Math.min(this.width - this.player.width, this.player.x + this.player.speed);
        }
        if (this.keys['KeyW'] || this.keys['ArrowUp']) {
            this.player.y = Math.max(0, this.player.y - this.player.speed);
        }
        if (this.keys['KeyS'] || this.keys['ArrowDown']) {
            this.player.y = Math.min(this.height - this.player.height, this.player.y + this.player.speed);
        }
    }
    
    shoot() {
        if (this.gameRunning && !this.gamePaused) {
            this.bullets.push({
                x: this.player.x + this.player.width / 2 - 2,
                y: this.player.y,
                width: 4,
                height: 10,
                speed: 8,
                color: '#ffff00'
            });
        }
    }
    
    spawnEnemy() {
        const now = Date.now();
        if (now - this.lastEnemySpawn > this.enemySpawnRate) {
            this.enemies.push({
                x: Math.random() * (this.width - 30),
                y: -30,
                width: 30,
                height: 30,
                speed: 1 + Math.random() * 2,
                color: '#ff0000',
                health: 1
            });
            this.lastEnemySpawn = now;
        }
    }
    
    update() {
        if (!this.gameRunning || this.gamePaused) return;
        
        this.handleInput();
        this.spawnEnemy();
        
        // Update bullets
        for (let i = this.bullets.length - 1; i >= 0; i--) {
            const bullet = this.bullets[i];
            bullet.y -= bullet.speed;
            
            if (bullet.y < 0) {
                this.bullets.splice(i, 1);
            }
        }
        
        // Update enemies
        for (let i = this.enemies.length - 1; i >= 0; i--) {
            const enemy = this.enemies[i];
            enemy.y += enemy.speed;
            
            if (enemy.y > this.height) {
                this.enemies.splice(i, 1);
                this.lives--;
                this.updateLives();
                
                if (this.lives <= 0) {
                    this.gameOver();
                }
            }
        }
        
        // Check bullet-enemy collisions
        for (let i = this.bullets.length - 1; i >= 0; i--) {
            const bullet = this.bullets[i];
            
            for (let j = this.enemies.length - 1; j >= 0; j--) {
                const enemy = this.enemies[j];
                
                if (this.checkCollision(bullet, enemy)) {
                    // Create explosion particles
                    this.createExplosion(enemy.x + enemy.width / 2, enemy.y + enemy.height / 2);
                    
                    this.bullets.splice(i, 1);
                    this.enemies.splice(j, 1);
                    this.score += 10;
                    this.updateScore();
                    break;
                }
            }
        }
        
        // Check player-enemy collisions
        for (let i = this.enemies.length - 1; i >= 0; i--) {
            const enemy = this.enemies[i];
            
            if (this.checkCollision(this.player, enemy)) {
                this.createExplosion(enemy.x + enemy.width / 2, enemy.y + enemy.height / 2);
                this.enemies.splice(i, 1);
                this.lives--;
                this.updateLives();
                
                if (this.lives <= 0) {
                    this.gameOver();
                }
            }
        }
        
        // Update particles
        for (let i = this.particles.length - 1; i >= 0; i--) {
            const particle = this.particles[i];
            particle.x += particle.vx;
            particle.y += particle.vy;
            particle.life--;
            
            if (particle.life <= 0) {
                this.particles.splice(i, 1);
            }
        }
    }
    
    checkCollision(rect1, rect2) {
        return rect1.x < rect2.x + rect2.width &&
               rect1.x + rect1.width > rect2.x &&
               rect1.y < rect2.y + rect2.height &&
               rect1.y + rect1.height > rect2.y;
    }
    
    createExplosion(x, y) {
        for (let i = 0; i < 10; i++) {
            this.particles.push({
                x: x,
                y: y,
                vx: (Math.random() - 0.5) * 6,
                vy: (Math.random() - 0.5) * 6,
                life: 30,
                color: `hsl(${Math.random() * 60 + 10}, 100%, 50%)`
            });
        }
    }
    
    draw() {
        // Clear canvas
        this.ctx.fillStyle = '#000';
        this.ctx.fillRect(0, 0, this.width, this.height);
        
        // Draw stars
        this.ctx.fillStyle = '#fff';
        for (let i = 0; i < 50; i++) {
            const x = (i * 37) % this.width;
            const y = (i * 73) % this.height;
            this.ctx.fillRect(x, y, 1, 1);
        }
        
        if (this.gameRunning) {
            // Draw player
            this.ctx.fillStyle = this.player.color;
            this.ctx.fillRect(this.player.x, this.player.y, this.player.width, this.player.height);
            
            // Draw bullets
            this.bullets.forEach(bullet => {
                this.ctx.fillStyle = bullet.color;
                this.ctx.fillRect(bullet.x, bullet.y, bullet.width, bullet.height);
            });
            
            // Draw enemies
            this.enemies.forEach(enemy => {
                this.ctx.fillStyle = enemy.color;
                this.ctx.fillRect(enemy.x, enemy.y, enemy.width, enemy.height);
            });
            
            // Draw particles
            this.particles.forEach(particle => {
                this.ctx.fillStyle = particle.color;
                this.ctx.globalAlpha = particle.life / 30;
                this.ctx.fillRect(particle.x - 2, particle.y - 2, 4, 4);
                this.ctx.globalAlpha = 1;
            });
        }
        
        // Draw pause overlay
        if (this.gamePaused) {
            this.ctx.fillStyle = 'rgba(0, 0, 0, 0.5)';
            this.ctx.fillRect(0, 0, this.width, this.height);
            
            this.ctx.fillStyle = '#fff';
            this.ctx.font = '48px Arial';
            this.ctx.textAlign = 'center';
            this.ctx.fillText('PAUSED', this.width / 2, this.height / 2);
        }
    }
    
    gameOver() {
        this.gameRunning = false;
        this.gamePaused = false;
        
        document.getElementById('startBtn').disabled = false;
        document.getElementById('pauseBtn').disabled = true;
        document.getElementById('pauseBtn').textContent = 'Pause';
        
        // Draw game over screen
        this.ctx.fillStyle = 'rgba(0, 0, 0, 0.8)';
        this.ctx.fillRect(0, 0, this.width, this.height);
        
        this.ctx.fillStyle = '#fff';
        this.ctx.font = '48px Arial';
        this.ctx.textAlign = 'center';
        this.ctx.fillText('GAME OVER', this.width / 2, this.height / 2 - 50);
        
        this.ctx.font = '24px Arial';
        this.ctx.fillText(`Final Score: ${this.score}`, this.width / 2, this.height / 2 + 20);
        this.ctx.fillText('Click Reset to play again', this.width / 2, this.height / 2 + 60);
    }
    
    gameLoop() {
        if (this.gameRunning) {
            this.update();
            this.draw();
            requestAnimationFrame(() => this.gameLoop());
        }
    }
}

// Initialize game when page loads
window.addEventListener('load', () => {
    const game = new Game();
});'''
        
        js_file = output_path / "game.js"
        with open(js_file, 'w') as f:
            f.write(js_content)
        created_files.append(str(js_file))
        
        return created_files
    
    def _create_react_game(self, output_path: Path) -> List[str]:
        """Create React game files."""
        created_files = []
        
        # Package.json
        package_json = {
            "name": "react-game",
            "version": "1.0.0",
            "private": True,
            "dependencies": {
                "react": "^18.2.0",
                "react-dom": "^18.2.0",
                "react-scripts": "5.0.1"
            },
            "scripts": {
                "start": "react-scripts start",
                "build": "react-scripts build",
                "test": "react-scripts test",
                "eject": "react-scripts eject"
            },
            "eslintConfig": {
                "extends": [
                    "react-app",
                    "react-app/jest"
                ]
            },
            "browserslist": {
                "production": [
                    ">0.2%",
                    "not dead",
                    "not op_mini all"
                ],
                "development": [
                    "last 1 chrome version",
                    "last 1 firefox version",
                    "last 1 safari version"
                ]
            }
        }
        
        package_file = output_path / "package.json"
        with open(package_file, 'w') as f:
            json.dump(package_json, f, indent=2)
        created_files.append(str(package_file))
        
        # Create public directory
        public_dir = output_path / "public"
        public_dir.mkdir(exist_ok=True)
        
        # Index.html
        index_html = '''<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>React Game</title>
  </head>
  <body>
    <noscript>You need to enable JavaScript to run this app.</noscript>
    <div id="root"></div>
  </body>
</html>'''
        
        index_file = public_dir / "index.html"
        with open(index_file, 'w') as f:
            f.write(index_html)
        created_files.append(str(index_file))
        
        # Create src directory
        src_dir = output_path / "src"
        src_dir.mkdir(exist_ok=True)
        
        # Index.js
        index_js = '''import React from 'react';
import ReactDOM from 'react-dom/client';
import './index.css';
import Game from './Game';

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <Game />
  </React.StrictMode>
);'''
        
        index_js_file = src_dir / "index.js"
        with open(index_js_file, 'w') as f:
            f.write(index_js)
        created_files.append(str(index_js_file))
        
        # Index.css
        index_css = '''body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
    'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue',
    sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
}

* {
  box-sizing: border-box;
}'''
        
        index_css_file = src_dir / "index.css"
        with open(index_css_file, 'w') as f:
            f.write(index_css)
        created_files.append(str(index_css_file))
        
        # Game.js
        game_js = '''import React, { useState, useEffect, useCallback } from 'react';
import './Game.css';

const BOARD_SIZE = 20;
const INITIAL_SNAKE = [{ x: 10, y: 10 }];
const INITIAL_FOOD = { x: 15, y: 15 };
const INITIAL_DIRECTION = { x: 0, y: -1 };

const Game = () => {
  const [snake, setSnake] = useState(INITIAL_SNAKE);
  const [food, setFood] = useState(INITIAL_FOOD);
  const [direction, setDirection] = useState(INITIAL_DIRECTION);
  const [gameRunning, setGameRunning] = useState(false);
  const [score, setScore] = useState(0);
  const [gameOver, setGameOver] = useState(false);

  const generateFood = useCallback(() => {
    let newFood;
    do {
      newFood = {
        x: Math.floor(Math.random() * BOARD_SIZE),
        y: Math.floor(Math.random() * BOARD_SIZE)
      };
    } while (snake.some(segment => segment.x === newFood.x && segment.y === newFood.y));
    return newFood;
  }, [snake]);

  const resetGame = () => {
    setSnake(INITIAL_SNAKE);
    setFood(INITIAL_FOOD);
    setDirection(INITIAL_DIRECTION);
    setScore(0);
    setGameOver(false);
    setGameRunning(false);
  };

  const startGame = () => {
    if (!gameRunning && !gameOver) {
      setGameRunning(true);
    } else if (gameOver) {
      resetGame();
    }
  };

  const pauseGame = () => {
    setGameRunning(!gameRunning);
  };

  const moveSnake = useCallback(() => {
    if (!gameRunning || gameOver) return;

    setSnake(currentSnake => {
      const newSnake = [...currentSnake];
      const head = { ...newSnake[0] };
      
      head.x += direction.x;
      head.y += direction.y;

      // Check wall collision
      if (head.x < 0 || head.x >= BOARD_SIZE || head.y < 0 || head.y >= BOARD_SIZE) {
        setGameOver(true);
        setGameRunning(false);
        return currentSnake;
      }

      // Check self collision
      if (newSnake.some(segment => segment.x === head.x && segment.y === head.y)) {
        setGameOver(true);
        setGameRunning(false);
        return currentSnake;
      }

      newSnake.unshift(head);

      // Check food collision
      if (head.x === food.x && head.y === food.y) {
        setScore(prevScore => prevScore + 10);
        setFood(generateFood());
      } else {
        newSnake.pop();
      }

      return newSnake;
    });
  }, [direction, food, gameRunning, gameOver, generateFood]);

  const handleKeyPress = useCallback((e) => {
    if (!gameRunning) return;

    switch (e.key) {
      case 'ArrowUp':
      case 'w':
      case 'W':
        if (direction.y === 0) setDirection({ x: 0, y: -1 });
        break;
      case 'ArrowDown':
      case 's':
      case 'S':
        if (direction.y === 0) setDirection({ x: 0, y: 1 });
        break;
      case 'ArrowLeft':
      case 'a':
      case 'A':
        if (direction.x === 0) setDirection({ x: -1, y: 0 });
        break;
      case 'ArrowRight':
      case 'd':
      case 'D':
        if (direction.x === 0) setDirection({ x: 1, y: 0 });
        break;
      default:
        break;
    }
  }, [direction, gameRunning]);

  useEffect(() => {
    document.addEventListener('keydown', handleKeyPress);
    return () => document.removeEventListener('keydown', handleKeyPress);
  }, [handleKeyPress]);

  useEffect(() => {
    const gameInterval = setInterval(moveSnake, 150);
    return () => clearInterval(gameInterval);
  }, [moveSnake]);

  const renderBoard = () => {
    const board = [];
    for (let y = 0; y < BOARD_SIZE; y++) {
      for (let x = 0; x < BOARD_SIZE; x++) {
        let cellClass = 'cell';
        
        if (snake.some(segment => segment.x === x && segment.y === y)) {
          cellClass += ' snake';
          if (snake[0].x === x && snake[0].y === y) {
            cellClass += ' head';
          }
        } else if (food.x === x && food.y === y) {
          cellClass += ' food';
        }

        board.push(
          <div
            key={`${x}-${y}`}
            className={cellClass}
          />
        );
      }
    }
    return board;
  };

  return (
    <div className="game-container">
      <h1>React Snake Game</h1>
      
      <div className="game-info">
        <div className="score">Score: {score}</div>
        <div className="controls">
          <button onClick={startGame} disabled={gameRunning && !gameOver}>
            {gameOver ? 'Restart' : gameRunning ? 'Running' : 'Start'}
          </button>
          <button onClick={pauseGame} disabled={gameOver || !gameRunning}>
            {gameRunning ? 'Pause' : 'Resume'}
          </button>
          <button onClick={resetGame}>Reset</button>
        </div>
      </div>

      <div className="game-board">
        {renderBoard()}
        {gameOver && (
          <div className="game-over">
            <h2>Game Over!</h2>
            <p>Final Score: {score}</p>
            <button onClick={resetGame}>Play Again</button>
          </div>
        )}
      </div>

      <div className="instructions">
        <p>Use WASD or Arrow Keys to control the snake</p>
        <p>Eat the red food to grow and increase your score</p>
      </div>
    </div>
  );
};

export default Game;'''
        
        game_js_file = src_dir / "Game.js"
        with open(game_js_file, 'w') as f:
            f.write(game_js)
        created_files.append(str(game_js_file))
        
        # Game.css
        game_css = '''.game-container {
  text-align: center;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  border-radius: 20px;
  padding: 30px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
  color: white;
}

h1 {
  margin-top: 0;
  color: #fff;
  text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.5);
  font-size: 2.5rem;
}

.game-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  flex-wrap: wrap;
  gap: 20px;
}

.score {
  font-size: 1.5rem;
  font-weight: bold;
  color: #ffeb3b;
  text-shadow: 1px 1px 2px rgba(0, 0, 0, 0.5);
}

.controls {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

button {
  background: linear-gradient(45deg, #4CAF50, #45a049);
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 25px;
  cursor: pointer;
  font-size: 16px;
  font-weight: bold;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
}

button:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.3);
}

button:disabled {
  background: linear-gradient(45deg, #666, #555);
  cursor: not-allowed;
  transform: none;
}

.game-board {
  position: relative;
  display: grid;
  grid-template-columns: repeat(20, 20px);
  grid-template-rows: repeat(20, 20px);
  gap: 1px;
  background: #333;
  padding: 10px;
  border-radius: 10px;
  margin: 0 auto;
  width: fit-content;
  box-shadow: inset 0 0 20px rgba(0, 0, 0, 0.5);
}

.cell {
  width: 20px;
  height: 20px;
  background: #111;
  border-radius: 2px;
  transition: all 0.1s ease;
}

.cell.snake {
  background: linear-gradient(45deg, #4CAF50, #45a049);
  box-shadow: 0 0 5px rgba(76, 175, 80, 0.5);
}

.cell.snake.head {
  background: linear-gradient(45deg, #8BC34A, #689F38);
  box-shadow: 0 0 10px rgba(139, 195, 74, 0.8);
  transform: scale(1.1);
}

.cell.food {
  background: linear-gradient(45deg, #f44336, #d32f2f);
  border-radius: 50%;
  box-shadow: 0 0 10px rgba(244, 67, 54, 0.8);
  animation: pulse 1s infinite;
}

@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.2); }
}

.game-over {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  background: rgba(0, 0, 0, 0.9);
  color: white;
  padding: 30px;
  border-radius: 15px;
  text-align: center;
  box-shadow: 0 0 30px rgba(0, 0, 0, 0.8);
}

.game-over h2 {
  color: #f44336;
  margin-top: 0;
  font-size: 2rem;
}

.game-over button {
  background: linear-gradient(45deg, #ff9800, #f57c00);
  margin-top: 15px;
}

.instructions {
  margin-top: 20px;
  font-size: 14px;
  opacity: 0.8;
}

.instructions p {
  margin: 5px 0;
}

@media (max-width: 600px) {
  .game-container {
    padding: 20px;
    margin: 10px;
  }
  
  h1 {
    font-size: 2rem;
  }
  
  .game-info {
    flex-direction: column;
    gap: 15px;
  }
  
  .controls {
    justify-content: center;
  }
  
  button {
    padding: 10px 20px;
    font-size: 14px;
  }
}'''
        
        game_css_file = src_dir / "Game.css"
        with open(game_css_file, 'w') as f:
            f.write(game_css)
        created_files.append(str(game_css_file))
        
        return created_files
    
    def run_game(self, game_directory: str) -> ToolResult:
        """Run a game project."""
        try:
            start_time = time.time()
            game_path = Path(game_directory)
            
            if not game_path.exists():
                return ToolResult(
                    success=False,
                    error=f"Game directory does not exist: {game_directory}",
                    metadata={"path": str(game_path)}
                )
            
            # Detect game type and run accordingly
            if (game_path / "main.py").exists():
                # Python game
                if not PYGAME_AVAILABLE:
                    return ToolResult(
                        success=False,
                        error="Pygame not available. Install pygame to run Python games.",
                        metadata={"game_type": "python", "missing_dependency": "pygame"}
                    )
                
                # Run Python game
                result = subprocess.run(
                    ["python3", "main.py"],
                    cwd=game_path,
                    capture_output=True,
                    text=True,
                    timeout=300
                )
                
                execution_time = time.time() - start_time
                
                return ToolResult(
                    success=result.returncode == 0,
                    data={
                        "game_directory": str(game_path.absolute()),
                        "game_type": "python",
                        "return_code": result.returncode,
                        "stdout": result.stdout,
                        "stderr": result.stderr
                    },
                    execution_time=execution_time,
                    metadata={"operation": "run_game", "game_type": "python"}
                )
            
            elif (game_path / "index.html").exists():
                # HTML5 game - open in browser
                import webbrowser
                html_file = game_path / "index.html"
                webbrowser.open(f"file://{html_file.absolute()}")
                
                execution_time = time.time() - start_time
                
                return ToolResult(
                    success=True,
                    data={
                        "game_directory": str(game_path.absolute()),
                        "game_type": "html5",
                        "opened_in_browser": True,
                        "file_path": str(html_file.absolute())
                    },
                    execution_time=execution_time,
                    metadata={"operation": "run_game", "game_type": "html5"}
                )
            
            elif (game_path / "package.json").exists():
                # React game
                # Check if node_modules exists, if not run npm install
                if not (game_path / "node_modules").exists():
                    install_result = subprocess.run(
                        ["npm", "install"],
                        cwd=game_path,
                        capture_output=True,
                        text=True,
                        timeout=300
                    )
                    
                    if install_result.returncode != 0:
                        return ToolResult(
                            success=False,
                            error=f"npm install failed: {install_result.stderr}",
                            metadata={"game_type": "react", "install_error": install_result.stderr}
                        )
                
                # Start React development server
                process = subprocess.Popen(
                    ["npm", "start"],
                    cwd=game_path,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
                
                execution_time = time.time() - start_time
                
                return ToolResult(
                    success=True,
                    data={
                        "game_directory": str(game_path.absolute()),
                        "game_type": "react",
                        "development_server": "starting",
                        "process_id": process.pid,
                        "url": "http://localhost:3000"
                    },
                    execution_time=execution_time,
                    metadata={"operation": "run_game", "game_type": "react"}
                )
            
            else:
                return ToolResult(
                    success=False,
                    error="Unknown game type. No main.py, index.html, or package.json found.",
                    metadata={"game_directory": str(game_path)}
                )
                
        except subprocess.TimeoutExpired:
            return ToolResult(
                success=False,
                error="Game execution timed out",
                metadata={"timeout": 300}
            )
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to run game: {str(e)}",
                metadata={"game_directory": game_directory, "error_type": type(e).__name__}
            )
    
    def list_game_templates(self) -> ToolResult:
        """List available game templates."""
        try:
            return ToolResult(
                success=True,
                data={
                    "templates": self.game_templates,
                    "template_count": len(self.game_templates)
                },
                metadata={"operation": "list_game_templates"}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to list game templates: {str(e)}",
                metadata={"error_type": type(e).__name__}
            )

# Global game engine instance
game_engine = Enhanced2DGameEngine()

# Tool function wrappers for the registry
def create_game(game_name: str, template: str, output_directory: str = "games", context: Dict[str, Any] = None) -> ToolResult:
    """Create a new game project from template."""
    return game_engine.create_game_project(game_name, template, output_directory)

def run_game(game_directory: str, context: Dict[str, Any] = None) -> ToolResult:
    """Run a game project."""
    return game_engine.run_game(game_directory)

def list_game_templates(context: Dict[str, Any] = None) -> ToolResult:
    """List available game templates."""
    return game_engine.list_game_templates()

# Enhanced tool definitions for registration
ENHANCED_TOOLS = [
    {
        "metadata": ToolMetadata(
            name="create_game",
            description="Create a new game project from template with complete source code",
            category=ToolCategory.GAME_DEVELOPMENT,
            input_schema={
                "game_name": "string",
                "template": "string",
                "output_directory": "string"
            },
            output_schema={
                "game_name": "string",
                "template": "string",
                "output_directory": "string",
                "created_files": "array",
                "file_count": "integer"
            },
            required_params=["game_name", "template"],
            optional_params=["output_directory", "context"],
            tags=["game", "create", "template", "2d"],
            examples=[
                {
                    "input": {"game_name": "my_snake_game", "template": "snake"},
                    "output": {"game_name": "my_snake_game", "template": "snake", "file_count": 3}
                }
            ],
            security_level="safe"
        ),
        "function": create_game
    },
    {
        "metadata": ToolMetadata(
            name="run_game",
            description="Run a game project (Python, HTML5, or React)",
            category=ToolCategory.GAME_DEVELOPMENT,
            input_schema={
                "game_directory": "string"
            },
            output_schema={
                "game_directory": "string",
                "game_type": "string",
                "return_code": "integer",
                "opened_in_browser": "boolean"
            },
            required_params=["game_directory"],
            optional_params=["context"],
            tags=["game", "run", "execute", "play"],
            examples=[
                {
                    "input": {"game_directory": "games/my_snake_game"},
                    "output": {"game_directory": "games/my_snake_game", "game_type": "python", "return_code": 0}
                }
            ],
            security_level="moderate"
        ),
        "function": run_game
    },
    {
        "metadata": ToolMetadata(
            name="list_game_templates",
            description="List all available game templates with descriptions",
            category=ToolCategory.GAME_DEVELOPMENT,
            input_schema={},
            output_schema={
                "templates": "object",
                "template_count": "integer"
            },
            required_params=[],
            optional_params=["context"],
            tags=["game", "template", "list", "available"],
            examples=[
                {
                    "input": {},
                    "output": {"template_count": 6, "templates": {}}
                }
            ],
            security_level="safe"
        ),
        "function": list_game_templates
    }
]

