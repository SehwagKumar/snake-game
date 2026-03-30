import pygame
import sys
import random

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 800, 600
GRID_SIZE = 20
GRID_WIDTH = WIDTH // GRID_SIZE
GRID_HEIGHT = HEIGHT // GRID_SIZE

# Colors (RGB)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 200, 0)
RED = (255, 0, 0)
DARK_RED = (200, 0, 0)
GRAY = (128, 128, 128)
BLUE = (50, 150, 255)

# Set up the display
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game")
clock = pygame.time.Clock()

# Font for displaying score
font = pygame.font.Font(None, 36)
large_font = pygame.font.Font(None, 72)

class Snake:
    """Snake class to manage snake behavior"""
    def __init__(self):
        # Start with 3 segments in the middle of the screen
        start_x = GRID_WIDTH // 2
        start_y = GRID_HEIGHT // 2
        self.body = [(start_x, start_y), (start_x - 1, start_y), (start_x - 2, start_y)]
        self.direction = (1, 0)  # Moving right initially
        self.grow_flag = False
        
    def move(self):
        """Move the snake by adding new head and removing tail"""
        head = self.body[0]
        new_head = (head[0] + self.direction[0], head[1] + self.direction[1])
        
        # Insert new head
        self.body.insert(0, new_head)
        
        # Remove tail if not growing
        if not self.grow_flag:
            self.body.pop()
        else:
            self.grow_flag = False
            
    def grow(self):
        """Set flag to grow on next move"""
        self.grow_flag = True
        
    def check_collision(self):
        """Check if snake collides with walls or itself"""
        head = self.body[0]
        
        # Wall collision
        if (head[0] < 0 or head[0] >= GRID_WIDTH or
            head[1] < 0 or head[1] >= GRID_HEIGHT):
            return True
            
        # Self collision (check if head touches any other segment)
        if head in self.body[1:]:
            return True
            
        return False
        
    def change_direction(self, new_dir):
        """Change direction with prevention of 180-degree turns"""
        # Prevent snake from going back into itself
        if (new_dir[0] * -1, new_dir[1] * -1) != self.direction:
            self.direction = new_dir
            
    def draw(self, screen):
        """Draw the snake on screen"""
        for i, segment in enumerate(self.body):
            # Make head slightly different color
            color = DARK_GREEN if i == 0 else GREEN
            rect = pygame.Rect(segment[0] * GRID_SIZE, 
                              segment[1] * GRID_SIZE, 
                              GRID_SIZE - 1, 
                              GRID_SIZE - 1)
            pygame.draw.rect(screen, color, rect)
            # Add a little border effect
            pygame.draw.rect(screen, BLACK, rect, 1)

class Food:
    """Food class to manage food placement"""
    def __init__(self):
        self.position = (0, 0)
        self.randomize_position()
        
    def randomize_position(self):
        """Place food at random position on grid"""
        self.position = (random.randint(0, GRID_WIDTH - 1),
                        random.randint(0, GRID_HEIGHT - 1))
        
    def draw(self, screen):
        """Draw the food on screen"""
        rect = pygame.Rect(self.position[0] * GRID_SIZE,
                          self.position[1] * GRID_SIZE,
                          GRID_SIZE - 1,
                          GRID_SIZE - 1)
        pygame.draw.rect(screen, RED, rect)
        pygame.draw.rect(screen, DARK_RED, rect, 2)  # Border for better visibility

class Game:
    """Main game class to manage game state and logic"""
    def __init__(self):
        self.snake = Snake()
        self.food = Food()
        self.score = 0
        self.high_score = self.load_high_score()
        self.running = True
        self.paused = False
        self.game_over = False
        self.base_speed = 10  # Base game speed
        self.current_speed = self.base_speed
        
    def load_high_score(self):
        """Load high score from file"""
        try:
            with open("snake_highscore.txt", "r") as file:
                return int(file.read())
        except:
            return 0
            
    def save_high_score(self):
        """Save high score to file"""
        if self.score > self.high_score:
            self.high_score = self.score
            try:
                with open("snake_highscore.txt", "w") as file:
                    file.write(str(self.high_score))
            except:
                pass
    def update_speed(self):
        """Increase speed based on score"""
        # Every 100 points, speed increases by 1, max 20
        self.current_speed = min(self.base_speed + (self.score // 100), 20)
        return self.current_speed
                
    def update(self):
        """Update game state"""
        if self.paused or self.game_over:
            return
            
        self.snake.move()
        
        # Check collision
        if self.snake.check_collision():
            self.game_over = True
            self.save_high_score()
            return
            
        # Check food collision
        if self.snake.body[0] == self.food.position:
            self.snake.grow()
            self.score += 10
            self.food.randomize_position()
            self.update_speed()
            
            # Make sure food doesn't spawn on snake
            while self.food.position in self.snake.body:
                self.food.randomize_position()
                
    def handle_input(self, event):
        """Handle keyboard input"""
        if event.type == pygame.KEYDOWN:
            # Game controls
            if event.key == pygame.K_UP:
                self.snake.change_direction((0, -1))
            elif event.key == pygame.K_DOWN:
                self.snake.change_direction((0, 1))
            elif event.key == pygame.K_LEFT:
                self.snake.change_direction((-1, 0))
            elif event.key == pygame.K_RIGHT:
                self.snake.change_direction((1, 0))
            elif event.key == pygame.K_SPACE:
                if self.game_over:
                    self.reset_game()
                else:
                    self.paused = not self.paused
            elif event.key == pygame.K_ESCAPE:
                self.running = False
                
    def reset_game(self):
        """Reset the game to start new round"""
        self.snake = Snake()
        self.food = Food()
        self.score = 0
        self.game_over = False
        self.paused = False
        
        # Make sure initial food not on snake
        while self.food.position in self.snake.body:
            self.food.randomize_position()
            
    def draw_grid(self, screen):
        """Draw grid lines for better visualization"""
        for x in range(0, WIDTH, GRID_SIZE):
            pygame.draw.line(screen, GRAY, (x, 0), (x, HEIGHT))
        for y in range(0, HEIGHT, GRID_SIZE):
            pygame.draw.line(screen, GRAY, (0, y), (WIDTH, y))
            
    def draw_ui(self, screen):
        """Draw score and game information"""
        # Score text
        score_text = font.render(f"Score: {self.score}", True, WHITE)
        screen.blit(score_text, (10, 10))
        
        # High score text
        high_score_text = font.render(f"High Score: {self.high_score}", True, WHITE)
        screen.blit(high_score_text, (10, 50))
        
        # Paused text
        if self.paused and not self.game_over:
            paused_text = large_font.render("PAUSED", True, WHITE)
            text_rect = paused_text.get_rect(center=(WIDTH//2, HEIGHT//2))
            screen.blit(paused_text, text_rect)
            
        # Game over text
        if self.game_over:
            game_over_text = large_font.render("GAME OVER", True, RED)
            text_rect = game_over_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 50))
            screen.blit(game_over_text, text_rect)
            
            restart_text = font.render("Press SPACE to play again", True, WHITE)
            text_rect = restart_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 50))
            screen.blit(restart_text, text_rect)
            
            final_score_text = font.render(f"Final Score: {self.score}", True, WHITE)
            text_rect = final_score_text.get_rect(center=(WIDTH//2, HEIGHT//2))
            screen.blit(final_score_text, text_rect)
            
    def draw(self, screen):
        """Draw everything on screen"""
        screen.fill(BLACK)
        self.draw_grid(screen)
        self.snake.draw(screen)
        self.food.draw(screen)
        self.draw_ui(screen)
        pygame.display.flip()

def main():
    """Main game loop"""
    game = Game()
    
    # Game speed
    speed = 10
    move_delay = 0
    
    while game.running:
        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game.running = False
            else:
                game.handle_input(event)
                
        # Game update with speed control
        if not game.paused and not game.game_over:
            move_delay += 1
            # Update game at speed frames per second
            if move_delay >= (10 - game.update_speed()):
                game.update()
                move_delay = 0
                
        # Draw everything
        game.draw(screen)
        
        # Control game speed
        clock.tick(60)  # 60 FPS for smooth animations
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()