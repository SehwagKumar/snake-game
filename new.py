import pygame
import sys
import random
import math

pygame.init()

# ── Responsive display ───────────────────────────────────────────────────────
info = pygame.display.Info()
SCREEN_W = info.current_w
SCREEN_H = info.current_h

WIN_W = int(SCREEN_W * 0.85)
WIN_H = int(SCREEN_H * 0.85)

CELL = 24
COLS = (WIN_W - 200) // CELL   # 200px reserved for sidebar
ROWS = WIN_H // CELL
GRID_W = COLS * CELL
GRID_H = ROWS * CELL
WIN_W  = GRID_W + 200
WIN_H  = GRID_H

screen = pygame.display.set_mode((WIN_W, WIN_H), pygame.RESIZABLE)
pygame.display.set_caption("Snake")
clock = pygame.time.Clock()
FPS = 60

# ── Colors ───────────────────────────────────────────────────────────────────
BG          = (10,  15,  10)
GRID_LINE   = (20,  30,  20)
SIDEBAR_BG  = (14,  20,  14)
SIDEBAR_BORDER = (40, 80, 40)

HEAD_COLOR  = (34,  197, 94)
HEAD_GLOW   = (74,  222, 128)
BODY_COLORS = [(22, 163, 74), (21, 128, 61), (20, 100, 50)]
EYE_WHITE   = (255, 255, 255)
EYE_PUPIL   = (0,   0,   0)

FOOD_COLOR  = (239, 68,  68)
FOOD_SHINE  = (255, 200, 200)
FOOD_BORDER = (185, 28,  28)

TEXT_PRIMARY   = (240, 240, 240)
TEXT_SECONDARY = (140, 160, 140)
TEXT_GOLD      = (251, 191, 36)
TEXT_GREEN     = (74,  222, 128)
ACCENT         = (34,  197, 94)
BTN_COLOR      = (22,  163, 74)
BTN_HOVER      = (21,  128, 61)
DANGER         = (239, 68,  68)

# ── Fonts ─────────────────────────────────────────────────────────────────────
def make_fonts():
    return {
        'title': pygame.font.SysFont('consolas,monospace', 42, bold=True),
        'big':   pygame.font.SysFont('consolas,monospace', 32, bold=True),
        'med':   pygame.font.SysFont('consolas,monospace', 22),
        'small': pygame.font.SysFont('consolas,monospace', 16),
    }

fonts = make_fonts()

# ── Helpers ──────────────────────────────────────────────────────────────────
def draw_rounded_rect(surf, color, rect, radius=8, border=0, border_color=None):
    pygame.draw.rect(surf, color, rect, border_radius=radius)
    if border and border_color:
        pygame.draw.rect(surf, border_color, rect, border, border_radius=radius)

def draw_text_centered(surf, text, font, color, cx, cy):
    s = font.render(text, True, color)
    surf.blit(s, s.get_rect(center=(cx, cy)))

def lerp_color(c1, c2, t):
    return tuple(int(c1[i] + (c2[i]-c1[i])*t) for i in range(3))

# ── Particle System ───────────────────────────────────────────────────────────
class Particle:
    def __init__(self, x, y):
        angle = random.uniform(0, math.pi*2)
        speed = random.uniform(1.5, 4.5)
        self.x = x
        self.y = y
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = 1.0
        self.decay = random.uniform(0.03, 0.07)
        self.r = random.randint(2, 5)
        self.color = random.choice([
            (251,191,36), (249,115,22), (74,222,128), (255,255,255), (239,68,68)
        ])

    def update(self):
        self.x  += self.vx
        self.y  += self.vy
        self.vy += 0.12
        self.vx *= 0.97
        self.life -= self.decay
        return self.life > 0

    def draw(self, surf):
        alpha = max(0, self.life)
        r = max(1, int(self.r * alpha))
        c = lerp_color(self.color, BG, 1-alpha)
        pygame.draw.circle(surf, c, (int(self.x), int(self.y)), r)

# ── Food ─────────────────────────────────────────────────────────────────────
class Food:
    def __init__(self, snake_body, cols, rows):
        self.cols = cols
        self.rows = rows
        self.pos = self._spawn(snake_body)
        self._t = 0.0

    def _spawn(self, snake_body):
        body_set = set(snake_body)
        while True:
            p = (random.randint(0, self.cols-1), random.randint(0, self.rows-1))
            if p not in body_set:
                return p

    def respawn(self, snake_body):
        self.pos = self._spawn(snake_body)

    def update(self):
        self._t += 0.06

    def draw(self, surf, ox, oy):
        pulse = math.sin(self._t) * 3
        fx = ox + self.pos[0] * CELL
        fy = oy + self.pos[1] * CELL
        sz = CELL - 2 + int(pulse)
        off = (CELL - sz) // 2
        rx = fx + off
        ry = fy + off

        # Glow
        glow_surf = pygame.Surface((sz+12, sz+12), pygame.SRCALPHA)
        pygame.draw.rect(glow_surf, (239,68,68,60), (0,0,sz+12,sz+12), border_radius=8)
        surf.blit(glow_surf, (rx-6, ry-6))

        draw_rounded_rect(surf, FOOD_COLOR, (rx, ry, sz, sz), 6, 2, FOOD_BORDER)

        # Shine
        shine_sz = max(3, sz//3)
        pygame.draw.rect(surf, FOOD_SHINE, (rx+3, ry+3, shine_sz, shine_sz//2), border_radius=2)

# ── Snake ─────────────────────────────────────────────────────────────────────
class Snake:
    def __init__(self, cols, rows):
        cx, cy = cols//2, rows//2
        self.body = [(cx, cy), (cx-1, cy), (cx-2, cy)]
        self.direction  = (1, 0)
        self.next_dir   = (1, 0)
        self.grow_count = 0
        self.alive      = True

    def queue_dir(self, d):
        # Block 180° reversal
        if (d[0] != -self.direction[0]) or (d[1] != -self.direction[1]):
            self.next_dir = d

    def step(self, cols, rows):
        self.direction = self.next_dir
        hx, hy = self.body[0]
        nx, ny = hx + self.direction[0], hy + self.direction[1]

        # Wall collision
        if nx < 0 or nx >= cols or ny < 0 or ny >= rows:
            self.alive = False
            return

        # Self collision
        if (nx, ny) in self.body[1:]:
            self.alive = False
            return

        self.body.insert(0, (nx, ny))
        if self.grow_count > 0:
            self.grow_count -= 1
        else:
            self.body.pop()

    def eat(self, amount=2):
        self.grow_count += amount

    def draw(self, surf, ox, oy):
        n = len(self.body)
        for i in range(n-1, -1, -1):
            gx, gy = self.body[i]
            x = ox + gx * CELL + 1
            y = oy + gy * CELL + 1
            sz = CELL - 2

            if i == 0:
                # Head with glow
                glow = pygame.Surface((sz+10, sz+10), pygame.SRCALPHA)
                pygame.draw.rect(glow, (34,197,94,80), (0,0,sz+10,sz+10), border_radius=8)
                surf.blit(glow, (x-5, y-5))
                draw_rounded_rect(surf, HEAD_COLOR, (x, y, sz, sz), 6)
                self._draw_eyes(surf, x, y, sz)
            else:
                t = 1.0 - (i / n) * 0.55
                g = int(80 + t * 120)
                color = (0, g, 20)
                draw_rounded_rect(surf, color, (x, y, sz, sz), 4)
                # Subtle shine
                pygame.draw.rect(surf, (0, min(255,g+40), 40),
                                 (x+2, y+2, sz//2, sz//3), border_radius=2)

    def _draw_eyes(self, surf, x, y, sz):
        d = self.direction
        perp = (-d[1], d[0])
        cx = x + sz//2
        cy = y + sz//2
        fwd = sz//4
        side = sz//4
        for s in (-1, 1):
            ex = cx + d[0]*fwd + perp[0]*side*s
            ey = cy + d[1]*fwd + perp[1]*side*s
            pygame.draw.circle(surf, EYE_WHITE, (int(ex), int(ey)), 3)
            pygame.draw.circle(surf, EYE_PUPIL,
                               (int(ex + d[0]*1.2), int(ey + d[1]*1.2)), 1)

# ── Sidebar UI ────────────────────────────────────────────────────────────────
class Sidebar:
    def __init__(self, x, w, h):
        self.x = x
        self.w = w
        self.h = h

    def draw(self, surf, score, best, length, speed_lvl, state):
        # Background
        draw_rounded_rect(surf, SIDEBAR_BG, (self.x+8, 8, self.w-16, self.h-16), 12,
                          1, SIDEBAR_BORDER)

        cx = self.x + self.w//2
        y = 40

        # Title
        draw_text_centered(surf, "SNAKE", fonts['title'], TEXT_GREEN, cx, y)
        y += 50

        # Divider
        pygame.draw.line(surf, SIDEBAR_BORDER, (self.x+20, y), (self.x+self.w-20, y), 1)
        y += 20

        # Stats
        def stat(label, val, color=TEXT_PRIMARY):
            lbl = fonts['small'].render(label, True, TEXT_SECONDARY)
            surf.blit(lbl, (self.x+20, y))
            val_s = fonts['big'].render(str(val), True, color)
            surf.blit(val_s, val_s.get_rect(right=self.x+self.w-20, centery=y+10))

        stat("SCORE",  score,  TEXT_PRIMARY)
        y += 50
        stat("BEST",   best,   TEXT_GOLD)
        y += 50
        stat("LENGTH", length, TEXT_GREEN)
        y += 50
        stat("SPEED",  speed_lvl, ACCENT)
        y += 50

        pygame.draw.line(surf, SIDEBAR_BORDER, (self.x+20, y), (self.x+self.w-20, y), 1)
        y += 20

        # Controls hint
        hints = ["↑↓←→  move", "SPACE  pause", "R  restart", "ESC  quit"]
        for h in hints:
            s = fonts['small'].render(h, True, TEXT_SECONDARY)
            surf.blit(s, s.get_rect(centerx=cx, y=y))
            y += 22

        y += 10
        pygame.draw.line(surf, SIDEBAR_BORDER, (self.x+20, y), (self.x+self.w-20, y), 1)
        y += 16

        # State label
        if state == 'paused':
            draw_text_centered(surf, "PAUSED", fonts['med'], TEXT_GOLD, cx, y+12)
        elif state == 'over':
            draw_text_centered(surf, "GAME OVER", fonts['med'], DANGER, cx, y+12)
        elif state == 'menu':
            draw_text_centered(surf, "PRESS SPACE", fonts['small'], TEXT_GREEN, cx, y+12)

# ── Overlay ───────────────────────────────────────────────────────────────────
def draw_overlay(surf, title, lines, grid_w, grid_h):
    overlay = pygame.Surface((grid_w, grid_h), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 175))
    surf.blit(overlay, (0, 0))

    cx, cy = grid_w//2, grid_h//2

    # Box
    bw, bh = 360, 240
    draw_rounded_rect(surf, (14,20,14), (cx-bw//2, cy-bh//2, bw, bh), 16, 1, SIDEBAR_BORDER)

    draw_text_centered(surf, title, fonts['big'], TEXT_GREEN, cx, cy-80)
    for i, (text, color) in enumerate(lines):
        draw_text_centered(surf, text, fonts['med'], color, cx, cy-30 + i*36)

# ── Speed schedule ────────────────────────────────────────────────────────────
SPEED_TABLE = [
    (0,   8),   # steps/sec at score 0
    (50,  9),
    (100, 10),
    (200, 11),
    (300, 13),
    (500, 15),
    (800, 17),
]

def get_steps_per_sec(score):
    sps = SPEED_TABLE[0][1]
    for threshold, s in SPEED_TABLE:
        if score >= threshold:
            sps = s
    return sps

def speed_level(score):
    lvl = 1
    for i,(t,_) in enumerate(SPEED_TABLE):
        if score >= t:
            lvl = i+1
    return lvl

# ── High score persistence ─────────────────────────────────────────────────────
HS_FILE = "snake_hs.txt"

def load_hs():
    try:
        with open(HS_FILE) as f:
            return int(f.read().strip())
    except:
        return 0

def save_hs(val):
    try:
        with open(HS_FILE, 'w') as f:
            f.write(str(val))
    except:
        pass

# ── Recompute layout on resize ────────────────────────────────────────────────
def compute_layout(win_w, win_h):
    sidebar_w = 200
    cols = (win_w - sidebar_w) // CELL
    rows = win_h // CELL
    grid_w = cols * CELL
    grid_h = rows * CELL
    return cols, rows, grid_w, grid_h, sidebar_w

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    global screen, WIN_W, WIN_H, COLS, ROWS, GRID_W, GRID_H

    best = load_hs()

    # States: 'menu', 'playing', 'paused', 'over'
    state = 'menu'
    snake = None
    food  = None
    particles = []
    score = 0

    # Timing
    step_acc  = 0.0
    shake_t   = 0.0
    flash_t   = 0.0

    def new_game():
        nonlocal snake, food, particles, score, step_acc, flash_t
        snake     = Snake(COLS, ROWS)
        food      = Food(snake.body, COLS, ROWS)
        particles = []
        score     = 0
        step_acc  = 0.0
        flash_t   = 0.0

    sidebar = Sidebar(GRID_W, 200, WIN_H)

    # Key → direction map (support WASD too)
    DIR_MAP = {
        pygame.K_UP:    (0,-1), pygame.K_w: (0,-1),
        pygame.K_DOWN:  (0, 1), pygame.K_s: (0, 1),
        pygame.K_LEFT:  (-1,0), pygame.K_a: (-1,0),
        pygame.K_RIGHT: ( 1,0), pygame.K_d: ( 1,0),
    }

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        dt = min(dt, 0.05)  # clamp to avoid spiral of death

        # ── Events ──────────────────────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.VIDEORESIZE:
                WIN_W, WIN_H = event.w, event.h
                screen = pygame.display.set_mode((WIN_W, WIN_H), pygame.RESIZABLE)
                COLS, ROWS, GRID_W, GRID_H, sbw = compute_layout(WIN_W, WIN_H)
                sidebar = Sidebar(GRID_W, sbw, WIN_H)
                if snake:
                    # Clip snake to new bounds
                    snake.body = [(min(x,COLS-1), min(y,ROWS-1)) for x,y in snake.body]
                if food:
                    food.cols, food.rows = COLS, ROWS
                    if food.pos[0] >= COLS or food.pos[1] >= ROWS:
                        food.respawn(snake.body if snake else [])

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                elif event.key == pygame.K_r:
                    new_game()
                    state = 'playing'

                elif event.key == pygame.K_SPACE:
                    if state == 'menu':
                        new_game(); state = 'playing'
                    elif state == 'playing':
                        state = 'paused'
                    elif state == 'paused':
                        state = 'playing'
                    elif state == 'over':
                        new_game(); state = 'playing'

                elif event.key == pygame.K_RETURN and state in ('menu', 'over'):
                    new_game(); state = 'playing'

                elif state == 'playing' and event.key in DIR_MAP:
                    snake.queue_dir(DIR_MAP[event.key])

        # ── Update ──────────────────────────────────────────────────────────
        if state == 'playing' and snake:
            sps = get_steps_per_sec(score)
            step_interval = 1.0 / sps
            step_acc += dt

            while step_acc >= step_interval:
                step_acc -= step_interval
                snake.step(COLS, ROWS)

                if not snake.alive:
                    state = 'over'
                    shake_t = 0.4
                    if score > best:
                        best = score
                        save_hs(best)
                    break

                # Eat food
                if snake.body[0] == food.pos:
                    snake.eat(2)
                    score += 10
                    # flash_t = 0.15
                    shake_t = 0.12
                    for _ in range(22):
                        px = food.pos[0]*CELL + CELL//2
                        py = food.pos[1]*CELL + CELL//2
                        particles.append(Particle(px, py))
                    food.respawn(snake.body)
                    if score > best:
                        best = score
                        save_hs(best)

            food.update()
            particles = [p for p in particles if p.update()]

            if shake_t > 0: shake_t = max(0, shake_t - dt)
            # if flash_t > 0: flash_t = max(0, flash_t - dt)

        # ── Draw ────────────────────────────────────────────────────────────
        ox = oy = 0
        if shake_t > 0:
            mag = int(shake_t * 20)
            ox = random.randint(-mag, mag)
            oy = random.randint(-mag, mag)

        screen.fill(BG)

        # Grid lines
        for gx in range(0, GRID_W+1, CELL):
            pygame.draw.line(screen, GRID_LINE, (gx+ox, oy), (gx+ox, GRID_H+oy))
        for gy in range(0, GRID_H+1, CELL):
            pygame.draw.line(screen, GRID_LINE, (ox, gy+oy), (GRID_W+ox, gy+oy))

        # Game objects
        if food:
            food.draw(screen, ox, oy)
        for p in particles:
            p.draw(screen)
        if snake:
            snake.draw(screen, ox, oy)

        # # Flash on eat
        # if flash_t > 0:
        #     alpha = int((flash_t / 0.15) * 60)
        #     fl = pygame.Surface((GRID_W, GRID_H), pygame.SRCALPHA)
        #     fl.fill((255,255,255, alpha))
        #     screen.blit(fl, (0,0))

        # Sidebar
        sidebar.draw(screen, score, best,
                     len(snake.body) if snake else 0,
                     speed_level(score),
                     state if state != 'playing' else '')

        # Overlays
        if state == 'menu':
            draw_overlay(screen, "SNAKE", [
                ("Press SPACE or ENTER", TEXT_PRIMARY),
                ("to start the game",    TEXT_SECONDARY),
                (f"Best: {best}",        TEXT_GOLD),
            ], GRID_W, GRID_H)

        elif state == 'paused':
            draw_overlay(screen, "PAUSED", [
                ("Press SPACE to continue", TEXT_PRIMARY),
                ("R to restart",            TEXT_SECONDARY),
            ], GRID_W, GRID_H)

        elif state == 'over':
            extra = "NEW BEST!" if score == best and score > 0 else f"Best: {best}"
            draw_overlay(screen, "GAME OVER", [
                (f"Score: {score}",          TEXT_PRIMARY),
                (extra,                      TEXT_GOLD),
                ("SPACE / ENTER to restart", TEXT_SECONDARY),
            ], GRID_W, GRID_H)

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()