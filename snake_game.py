import pygame
import random
import json
import os
from enum import Enum
from collections import deque

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
GRID_SIZE = 20
FPS = 10

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
BLUE = (0, 0, 255)

class Difficulty(Enum):
    EASY = 1
    NORMAL = 2
    HARD = 3
    EXTREME = 4

class GameState(Enum):
    MENU = 1
    PLAYING = 2
    PAUSED = 3
    GAME_OVER = 4
    HIGH_SCORE = 5

class SnakeGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption('Snake Game')
        self.clock = pygame.time.Clock()
        self.font_small = pygame.font.Font(None, 24)
        self.font_medium = pygame.font.Font(None, 36)
        self.font_large = pygame.font.Font(None, 72)
        
        self.state = GameState.MENU
        self.difficulty = Difficulty.NORMAL
        self.high_score = self.load_high_score()
        self.reset_game()
        
    def reset_game(self):
        """Reset game variables"""
        self.snake = deque([(SCREEN_WIDTH // (2 * GRID_SIZE), SCREEN_HEIGHT // (2 * GRID_SIZE))])
        self.food = self.spawn_food()
        self.obstacles = self.generate_obstacles()
        self.score = 0
        self.game_over = False
        self.paused = False
        self.direction = (1, 0)  # Moving right
        self.next_direction = (1, 0)
        self.frame_count = 0
        
    def generate_obstacles(self):
        """Generate obstacles based on difficulty"""
        obstacles = set()
        
        # Add walls around the border
        for x in range(SCREEN_WIDTH // GRID_SIZE):
            obstacles.add((x, 0))
            obstacles.add((x, SCREEN_HEIGHT // GRID_SIZE - 1))
        for y in range(SCREEN_HEIGHT // GRID_SIZE):
            obstacles.add((0, y))
            obstacles.add((SCREEN_WIDTH // GRID_SIZE - 1, y))
        
        # Add internal obstacles based on difficulty
        if self.difficulty == Difficulty.EASY:
            num_obstacles = 5
        elif self.difficulty == Difficulty.NORMAL:
            num_obstacles = 15
        elif self.difficulty == Difficulty.HARD:
            num_obstacles = 30
        else:  # EXTREME
            num_obstacles = 50
        
        for _ in range(num_obstacles):
            x = random.randint(5, SCREEN_WIDTH // GRID_SIZE - 6)
            y = random.randint(5, SCREEN_HEIGHT // GRID_SIZE - 6)
            obstacles.add((x, y))
        
        return obstacles
    
    def spawn_food(self):
        """Spawn food at a random location not occupied by snake or obstacles"""
        while True:
            x = random.randint(1, SCREEN_WIDTH // GRID_SIZE - 2)
            y = random.randint(1, SCREEN_HEIGHT // GRID_SIZE - 2)
            if (x, y) not in self.snake and (x, y) not in self.obstacles:
                return (x, y)
    
    def handle_events(self):
        """Handle user input"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if self.state == GameState.MENU:
                    if event.key == pygame.K_UP:
                        difficulties = list(Difficulty)
                        idx = difficulties.index(self.difficulty)
                        self.difficulty = difficulties[(idx - 1) % len(difficulties)]
                    elif event.key == pygame.K_DOWN:
                        difficulties = list(Difficulty)
                        idx = difficulties.index(self.difficulty)
                        self.difficulty = difficulties[(idx + 1) % len(difficulties)]
                    elif event.key == pygame.K_RETURN:
                        self.reset_game()
                        self.state = GameState.PLAYING
                
                elif self.state == GameState.PLAYING:
                    if event.key == pygame.K_UP and self.direction != (0, 1):
                        self.next_direction = (0, -1)
                    elif event.key == pygame.K_DOWN and self.direction != (0, -1):
                        self.next_direction = (0, 1)
                    elif event.key == pygame.K_LEFT and self.direction != (1, 0):
                        self.next_direction = (-1, 0)
                    elif event.key == pygame.K_RIGHT and self.direction != (-1, 0):
                        self.next_direction = (1, 0)
                    elif event.key == pygame.K_SPACE:
                        self.state = GameState.PAUSED
                    elif event.key == pygame.K_q:
                        return False
                
                elif self.state == GameState.PAUSED:
                    if event.key == pygame.K_SPACE:
                        self.state = GameState.PLAYING
                    elif event.key == pygame.K_q:
                        return False
                
                elif self.state == GameState.GAME_OVER:
                    if event.key == pygame.K_r:
                        self.state = GameState.MENU
                    elif event.key == pygame.K_q:
                        return False
                
                elif self.state == GameState.HIGH_SCORE:
                    if event.key == pygame.K_RETURN:
                        self.state = GameState.MENU
        
        return True
    
    def update(self):
        """Update game state"""
        if self.state != GameState.PLAYING:
            return
        
        self.frame_count += 1
        self.direction = self.next_direction
        
        # Calculate new head position
        head_x, head_y = self.snake[0]
        new_x = head_x + self.direction[0]
        new_y = head_y + self.direction[1]
        new_head = (new_x, new_y)
        
        # Check collisions
        if new_head in self.obstacles or new_head in self.snake:
            self.state = GameState.GAME_OVER
            if self.score > self.high_score:
                self.high_score = self.score
                self.save_high_score()
            return
        
        # Add new head
        self.snake.appendleft(new_head)
        
        # Check if food is eaten
        if new_head == self.food:
            self.score += 10
            self.food = self.spawn_food()
        else:
            # Remove tail if no food eaten
            self.snake.pop()
        
        # Add bonus points for survival
        if self.frame_count % 10 == 0:
            self.score += 1
    
    def draw_menu(self):
        """Draw the main menu"""
        self.screen.fill(BLACK)
        
        title = self.font_large.render('SNAKE GAME', True, GREEN)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 50))
        
        difficulty_text = self.font_medium.render(f'Difficulty: {self.difficulty.name}', True, YELLOW)
        self.screen.blit(difficulty_text, (SCREEN_WIDTH // 2 - difficulty_text.get_width() // 2, 150))
        
        info = [
            'UP/DOWN: Change difficulty',
            'ENTER: Start game',
            f'High Score: {self.high_score}'
        ]
        
        for i, text in enumerate(info):
            rendered = self.font_small.render(text, True, WHITE)
            self.screen.blit(rendered, (SCREEN_WIDTH // 2 - rendered.get_width() // 2, 250 + i * 40))
    
    def draw_game(self):
        """Draw the game screen"""
        self.screen.fill(BLACK)
        
        # Draw obstacles
        for obs in self.obstacles:
            pygame.draw.rect(self.screen, DARK_GRAY, 
                           (obs[0] * GRID_SIZE, obs[1] * GRID_SIZE, GRID_SIZE, GRID_SIZE))
        
        # Draw food
        pygame.draw.rect(self.screen, RED, 
                        (self.food[0] * GRID_SIZE, self.food[1] * GRID_SIZE, GRID_SIZE, GRID_SIZE))
        
        # Draw snake
        for i, segment in enumerate(self.snake):
            color = GREEN if i == 0 else YELLOW
            pygame.draw.rect(self.screen, color, 
                           (segment[0] * GRID_SIZE, segment[1] * GRID_SIZE, GRID_SIZE, GRID_SIZE))
        
        # Draw score
        score_text = self.font_small.render(f'Score: {self.score}', True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        high_score_text = self.font_small.render(f'High Score: {self.high_score}', True, WHITE)
        self.screen.blit(high_score_text, (SCREEN_WIDTH - high_score_text.get_width() - 10, 10))
        
        if self.state == GameState.PAUSED:
            pause_text = self.font_medium.render('PAUSED', True, YELLOW)
            self.screen.blit(pause_text, (SCREEN_WIDTH // 2 - pause_text.get_width() // 2, SCREEN_HEIGHT // 2 - 30))
    
    def draw_game_over(self):
        """Draw game over screen"""
        self.screen.fill(BLACK)
        
        game_over_text = self.font_large.render('GAME OVER', True, RED)
        self.screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, 100))
        
        score_text = self.font_medium.render(f'Score: {self.score}', True, YELLOW)
        self.screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 200))
        
        high_score_text = self.font_medium.render(f'High Score: {self.high_score}', True, GREEN)
        self.screen.blit(high_score_text, (SCREEN_WIDTH // 2 - high_score_text.get_width() // 2, 250))
        
        restart_text = self.font_small.render('Press R to restart or Q to quit', True, WHITE)
        self.screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 350))
    
    def draw(self):
        """Draw the screen based on game state"""
        if self.state == GameState.MENU:
            self.draw_menu()
        elif self.state in [GameState.PLAYING, GameState.PAUSED]:
            self.draw_game()
        elif self.state == GameState.GAME_OVER:
            self.draw_game_over()
        
        pygame.display.flip()
    
    def save_high_score(self):
        """Save high score to file"""
        try:
            with open('high_score.json', 'w') as f:
                json.dump({'high_score': self.high_score}, f)
        except:
            pass
    
    def load_high_score(self):
        """Load high score from file"""
        try:
            if os.path.exists('high_score.json'):
                with open('high_score.json', 'r') as f:
                    data = json.load(f)
                    return data.get('high_score', 0)
        except:
            pass
        return 0
    
    def run(self):
        """Main game loop"""
        running = True
        
        # Adjust FPS based on difficulty
        fps_map = {
            Difficulty.EASY: 8,
            Difficulty.NORMAL: 10,
            Difficulty.HARD: 12,
            Difficulty.EXTREME: 15
        }
        
        while running:
            self.clock.tick(fps_map.get(self.difficulty, 10))
            running = self.handle_events()
            self.update()
            self.draw()
        
        pygame.quit()

if __name__ == '__main__':
    game = SnakeGame()
    game.run()
