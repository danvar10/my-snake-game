import pygame
import random
import sys

# --- Constants ---
WINDOW_W, WINDOW_H = 600, 600
GRID_SIZE = 20
COLS = WINDOW_W // GRID_SIZE
ROWS = WINDOW_H // GRID_SIZE
FPS = 10

# Colors
BLACK      = (0,   0,   0)
WHITE      = (255, 255, 255)
GREEN      = (50,  205, 50)
DARK_GREEN = (34,  139, 34)
RED        = (220, 50,  50)
GRAY       = (40,  40,  40)
YELLOW     = (255, 215, 0)
BLUE       = (30,  144, 255)

UP    = (0, -1)
DOWN  = (0,  1)
LEFT  = (-1, 0)
RIGHT = (1,  0)


def draw_grid(surface):
    for x in range(0, WINDOW_W, GRID_SIZE):
        pygame.draw.line(surface, GRAY, (x, 0), (x, WINDOW_H))
    for y in range(0, WINDOW_H, GRID_SIZE):
        pygame.draw.line(surface, GRAY, (0, y), (WINDOW_W, y))


def draw_cell(surface, pos, color, border_color=None):
    rect = pygame.Rect(pos[0] * GRID_SIZE + 1, pos[1] * GRID_SIZE + 1,
                       GRID_SIZE - 2, GRID_SIZE - 2)
    pygame.draw.rect(surface, color, rect, border_radius=4)
    if border_color:
        pygame.draw.rect(surface, border_color, rect, width=2, border_radius=4)


def random_food(snake):
    while True:
        pos = (random.randint(0, COLS - 1), random.randint(0, ROWS - 1))
        if pos not in snake:
            return pos


def show_screen(surface, font, big_font, title, score, high_score, subtitle):
    surface.fill(BLACK)
    draw_grid(surface)
    title_surf = big_font.render(title, True, YELLOW)
    score_surf = font.render(f"Score: {score}   High Score: {high_score}", True, WHITE)
    sub_surf   = font.render(subtitle, True, GREEN)
    surface.blit(title_surf, title_surf.get_rect(center=(WINDOW_W // 2, WINDOW_H // 2 - 60)))
    surface.blit(score_surf, score_surf.get_rect(center=(WINDOW_W // 2, WINDOW_H // 2 + 10)))
    surface.blit(sub_surf,   sub_surf.get_rect(center=(WINDOW_W // 2, WINDOW_H // 2 + 60)))
    pygame.display.flip()


def main():
    pygame.init()
    surface   = pygame.display.set_mode((WINDOW_W, WINDOW_H))
    pygame.display.set_caption("Snake")
    clock     = pygame.time.Clock()
    font      = pygame.font.SysFont("consolas", 22)
    big_font  = pygame.font.SysFont("consolas", 52, bold=True)
    hud_font  = pygame.font.SysFont("consolas", 18)

    high_score = 0

    while True:
        # --- Start screen ---
        show_screen(surface, font, big_font, "SNAKE", 0, high_score, "Press SPACE to play")
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    waiting = False

        # --- Game setup ---
        start = (COLS // 2, ROWS // 2)
        snake = [start, (start[0] - 1, start[1]), (start[0] - 2, start[1])]
        direction = RIGHT
        next_dir  = RIGHT
        food      = random_food(snake)
        score     = 0
        game_over = False
        speed     = FPS

        # --- Game loop ---
        while not game_over:
            clock.tick(speed)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_UP,    pygame.K_w) and direction != DOWN:
                        next_dir = UP
                    elif event.key in (pygame.K_DOWN,  pygame.K_s) and direction != UP:
                        next_dir = DOWN
                    elif event.key in (pygame.K_LEFT,  pygame.K_a) and direction != RIGHT:
                        next_dir = LEFT
                    elif event.key in (pygame.K_RIGHT, pygame.K_d) and direction != LEFT:
                        next_dir = RIGHT
                    elif event.key == pygame.K_ESCAPE:
                        game_over = True

            direction = next_dir
            head = (snake[0][0] + direction[0], snake[0][1] + direction[1])

            # Wall collision
            if not (0 <= head[0] < COLS and 0 <= head[1] < ROWS):
                game_over = True
                break

            # Self collision
            if head in snake:
                game_over = True
                break

            snake.insert(0, head)

            if head == food:
                score += 10
                speed = FPS + score // 50          # gradually speed up
                food = random_food(snake)
            else:
                snake.pop()

            # --- Draw ---
            surface.fill(BLACK)
            draw_grid(surface)

            # Food (pulsing red circle)
            fx = food[0] * GRID_SIZE + GRID_SIZE // 2
            fy = food[1] * GRID_SIZE + GRID_SIZE // 2
            pygame.draw.circle(surface, RED, (fx, fy), GRID_SIZE // 2 - 2)

            # Snake body
            for i, seg in enumerate(snake):
                color = GREEN if i > 0 else DARK_GREEN
                border = DARK_GREEN if i > 0 else BLACK
                draw_cell(surface, seg, color, border)

            # Eyes on head
            hx, hy = snake[0]
            ex1 = (hx * GRID_SIZE + GRID_SIZE // 2 - 3,
                   hy * GRID_SIZE + GRID_SIZE // 2 - 3)
            ex2 = (hx * GRID_SIZE + GRID_SIZE // 2 + 3,
                   hy * GRID_SIZE + GRID_SIZE // 2 - 3)
            pygame.draw.circle(surface, WHITE, ex1, 2)
            pygame.draw.circle(surface, WHITE, ex2, 2)

            # HUD
            hud = hud_font.render(f"Score: {score}   High: {high_score}   ESC: quit", True, WHITE)
            surface.blit(hud, (8, 6))

            pygame.display.flip()

        if score > high_score:
            high_score = score

        # --- Game over screen ---
        show_screen(surface, font, big_font, "GAME OVER", score, high_score,
                    "Press SPACE to play again  |  ESC to quit")
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        waiting = False
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit(); sys.exit()


if __name__ == "__main__":
    main()
