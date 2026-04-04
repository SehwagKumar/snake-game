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
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)

# Set up the display
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game - Smooth Edition")
clock = pygame.time.Clock()

# Fonts
font = pygame.font.Font(None, 36)
large_font = pygame.font.Font(None, 72)

class Snake:
    def __init__(self):
        start_x = GRID_WIDTH // 2
        start_y = GRID_HEIGHT // 2
        self.body = [(start_x, start_y), (start_x - 1, start_y), (start_x - 2, start_y)]
        self.direction = (1, 0)
        self.next_direction = (1, 0)  # Buffer for smooth input
        self.grow_flag = False
        self.move_timer = 0
        self.animation_offset = 0  # For smooth movement animation
        
    def change_direction(self, new_dir):
        """Buffer direction changes for smoother input"""
        # Prevent 180-degree turns
        if (new_dir[0] * -1, new_dir[1] * -1) != self.direction:
            self.next_direction = new_dir
            
    def update_direction(self):
        """Apply buffered direction at the right time"""
        self.direction = self.next_direction
        
    def move(self):
        """Move snake with smooth input handling"""
        head = self.body[0]
        new_head = (head[0] + self.direction[0], head[1] + self.direction[1])
        
        self.body.insert(0, new_head)
        
        if not self.grow_flag:
            self.body.pop()
        else:
            self.grow_flag = False
            
    def grow(self):
        self.grow_flag = True
        
    def check_collision(self):
        head = self.body[0]
        
        # Wall collision with smooth edge handling
        if (head[0] < 0 or head[0] >= GRID_WIDTH or
            head[1] < 0 or head[1] >= GRID_HEIGHT):
            return True
            
        # Self collision
        if head in self.body[1:]:
            return True
            
        return False
        
    def draw(self, screen, interpolation=0):
        """Draw snake with smooth movement animation"""
        for i, segment in enumerate(self.body):
            # Calculate position with interpolation for smooth movement
            x = segment[0] * GRID_SIZE
            y = segment[1] * GRID_SIZE
            
            # Add smooth offset if moving
            if interpolation > 0 and i == 0:
                x += self.direction[0] * interpolation * GRID_SIZE
                y += self.direction[1] * interpolation * GRID_SIZE
            
            # Gradient color from head to tail
            if i == 0:
                color = DARK_GREEN
            else:
                # Gradually darken toward tail
                intensity = max(0.3, 1.0 - (i / len(self.body)) * 0.5)
                color = (int(0 * intensity), int(255 * intensity), int(0 * intensity))
            
            rect = pygame.Rect(x, y, GRID_SIZE - 1, GRID_SIZE - 1)
            pygame.draw.rect(screen, color, rect)
            
            # Add eye to head for personality
            if i == 0:
                eye_size = 3
                eye_offset = 5
                if self.direction == (1, 0):  # Right
                    pygame.draw.circle(screen, WHITE, (x + GRID_SIZE - eye_offset, y + eye_offset), eye_size)
                    pygame.draw.circle(screen, WHITE, (x + GRID_SIZE - eye_offset, y + GRID_SIZE - eye_offset), eye_size)
                elif self.direction == (-1, 0):  # Left
                    pygame.draw.circle(screen, WHITE, (x + eye_offset, y + eye_offset), eye_size)
                    pygame.draw.circle(screen, WHITE, (x + eye_offset, y + GRID_SIZE - eye_offset), eye_size)
                elif self.direction == (0, 1):  # Down
                    pygame.draw.circle(screen, WHITE, (x + eye_offset, y + GRID_SIZE - eye_offset), eye_size)
                    pygame.draw.circle(screen, WHITE, (x + GRID_SIZE - eye_offset, y + GRID_SIZE - eye_offset), eye_size)
                else:  # Up
                    pygame.draw.circle(screen, WHITE, (x + eye_offset, y + eye_offset), eye_size)
                    pygame.draw.circle(screen, WHITE, (x + GRID_SIZE - eye_offset, y + eye_offset), eye_size)

class Food:
    def __init__(self):
        self.position = (0, 0)
        self.animation_offset = 0
        self.animation_direction = 1
        self.randomize_position()
        
    def randomize_position(self):
        self.position = (random.randint(0, GRID_WIDTH - 1),
                        random.randint(0, GRID_HEIGHT - 1))
        
    def update_animation(self):
        """Animate food floating effect"""
        self.animation_offset += 0.1 * self.animation_direction
        if abs(self.animation_offset) > 5:
            self.animation_direction *= -1
            
    def draw(self, screen):
        """Draw food with pulsing effect"""
        # Pulsing size effect
        size_offset = int(self.animation_offset)
        size = GRID_SIZE - 1 + size_offset
        
        # Calculate position with centering
        x = self.position[0] * GRID_SIZE + (GRID_SIZE - size) // 2
        y = self.position[1] * GRID_SIZE + (GRID_SIZE - size) // 2
        
        # Gradient color for food
        pulse = (pygame.time.get_ticks() // 100) % 20
        color_variation = max(100, 255 - pulse * 5)
        color = (255, color_variation, color_variation)
        
        rect = pygame.Rect(x, y, size, size)
        pygame.draw.rect(screen, color, rect)
        
        # Add inner highlight
        inner_rect = pygame.Rect(x + 2, y + 2, size - 4, size - 4)
        pygame.draw.rect(screen, RED, inner_rect)

class Particle:
    """Particle effect for eating food"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.life = 20
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-3, 3)
        
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        return self.life > 0
        
    def draw(self, screen):
        alpha = self.life / 20
        size = int(4 * alpha)
        if size > 0:
            pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), size)

class Game:
    def __init__(self):
        self.snake = Snake()
        self.food = Food()
        self.score = 0
        self.high_score = self.load_high_score()
        self.running = True
        self.paused = False
        self.game_over = False
        self.move_delay = 0
        self.move_speed = 8  # Frames between moves (lower = faster)
        self.particles = []
        self.screen_shake = 0
        self.interpolation = 0
        
    def load_high_score(self):
        try:
            with open("snake_highscore.txt", "r") as file:
                return int(file.read())
        except:
            return 0
            
    def save_high_score(self):
        if self.score > self.high_score:
            self.high_score = self.score
            try:
                with open("snake_highscore.txt", "w") as file:
                    file.write(str(self.high_score))
            except:
                pass
                
    def add_particle_effect(self, x, y):
        """Create particle burst at position"""
        for _ in range(15):
            self.particles.append(Particle(x, y))
            
    def update(self):
        if self.paused or self.game_over:
            return
            
        self.move_delay += 1
        
        if self.move_delay >= self.move_speed:
            # Apply buffered direction
            self.snake.update_direction()
            self.snake.move()
            self.move_delay = 0
            self.interpolation = 1  # Start interpolation
            
            # Check collision
            if self.snake.check_collision():
                self.game_over = True
                self.save_high_score()
                return
                
            # Check food collision
            if self.snake.body[0] == self.food.position:
                self.snake.grow()
                self.score += 10
                self.screen_shake = 5  # Add screen shake effect
                
                # Add particle effect at food position
                food_x = self.food.position[0] * GRID_SIZE + GRID_SIZE // 2
                food_y = self.food.position[1] * GRID_SIZE + GRID_SIZE // 2
                self.add_particle_effect(food_x, food_y)
                
                self.food.randomize_position()
                
                # Ensure food doesn't spawn on snake
                while self.food.position in self.snake.body:
                    self.food.randomize_position()
                    
                # Gradually increase speed based on score
                self.move_speed = max(3, 8 - (self.score // 200))
                
        # Update interpolation for smooth movement
        if self.interpolation > 0:
            self.interpolation -= 0.1
        else:
            self.interpolation = 0
            
        # Update particles
        self.particles = [p for p in self.particles if p.update()]
        
        # Update food animation
        self.food.update_animation()
        
        # Update screen shake
        if self.screen_shake > 0:
            self.screen_shake -= 1
            
    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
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
        self.snake = Snake()
        self.food = Food()
        self.score = 0
        self.game_over = False
        self.paused = False
        self.move_speed = 8
        self.particles = []
        
        while self.food.position in self.snake.body:
            self.food.randomize_position()
            
    def draw_grid(self, screen):
        """Draw subtle grid lines"""
        for x in range(0, WIDTH, GRID_SIZE):
            pygame.draw.line(screen, (40, 40, 40), (x, 0), (x, HEIGHT))
        for y in range(0, HEIGHT, GRID_SIZE):
            pygame.draw.line(screen, (40, 40, 40), (0, y), (WIDTH, y))
            
    def draw_ui(self, screen):
        # Score with shadow effect
        score_text = font.render(f"Score: {self.score}", True, WHITE)
        score_shadow = font.render(f"Score: {self.score}", True, (50, 50, 50))
        screen.blit(score_shadow, (12, 12))
        screen.blit(score_text, (10, 10))
        
        # High score
        high_score_text = font.render(f"Best: {self.high_score}", True, YELLOW)
        screen.blit(high_score_text, (10, 50))
        
        # Speed indicator (visual feedback)
        speed_level = (9 - self.move_speed) * 2
        if speed_level > 0:
            speed_text = font.render(f"Speed: {speed_level}", True, ORANGE)
            screen.blit(speed_text, (10, 90))
        
        # Paused screen
        if self.paused and not self.game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(128)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            paused_text = large_font.render("PAUSED", True, WHITE)
            text_rect = paused_text.get_rect(center=(WIDTH//2, HEIGHT//2))
            screen.blit(paused_text, text_rect)
            
            continue_text = font.render("Press SPACE to continue", True, WHITE)
            text_rect = continue_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 50))
            screen.blit(continue_text, text_rect)
            
        # Game over screen
        if self.game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            game_over_text = large_font.render("GAME OVER", True, RED)
            text_rect = game_over_text.get_rect(center=(WIDTH//2, HEIGHT//2 - 50))
            screen.blit(game_over_text, text_rect)
            
            final_score_text = large_font.render(f"{self.score}", True, YELLOW)
            text_rect = final_score_text.get_rect(center=(WIDTH//2, HEIGHT//2))
            screen.blit(final_score_text, text_rect)
            
            restart_text = font.render("Press SPACE to play again", True, WHITE)
            text_rect = restart_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 80))
            screen.blit(restart_text, text_rect)
            
    def draw(self, screen):
        # Apply screen shake
        shake_x = random.randint(-self.screen_shake, self.screen_shake) if self.screen_shake > 0 else 0
        shake_y = random.randint(-self.screen_shake, self.screen_shake) if self.screen_shake > 0 else 0
        
        # Create surface for game elements
        game_surface = pygame.Surface((WIDTH, HEIGHT))
        game_surface.fill(BLACK)
        
        self.draw_grid(game_surface)
        self.snake.draw(game_surface, self.interpolation)
        self.food.draw(game_surface)
        
        # Draw particles
        for particle in self.particles:
            particle.draw(game_surface)
            
        self.draw_ui(game_surface)
        
        # Apply shake offset
        screen.blit(game_surface, (shake_x, shake_y))
        pygame.display.flip()

def main():
    game = Game()
    
    while game.running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game.running = False
            else:
                game.handle_input(event)
                
        game.update()
        game.draw(screen)
        clock.tick(60)  # 60 FPS for smooth animation
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()