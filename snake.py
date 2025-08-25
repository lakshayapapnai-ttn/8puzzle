
# Simple Snake Game with High Score (Pygame)
import pygame
import random
import os

# Game constants
WINDOW_WIDTH = 600
WINDOW_HEIGHT = 400
BLOCK_SIZE = 20
FPS = 30
HIGH_SCORE_FILE = "snake_highscore.txt"

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)

def load_high_score():
    if os.path.exists(HIGH_SCORE_FILE):
        with open(HIGH_SCORE_FILE, 'r') as f:
            try:
                return int(f.read())
            except ValueError:
                return 0
    return 0

def save_high_score(score):
    with open(HIGH_SCORE_FILE, 'w') as f:
        f.write(str(score))

def draw_snake(screen, snake, snake_style):
    for i, segment in enumerate(snake):
        if snake_style == 0:
            color = GREEN
        elif snake_style == 1:
            color = (0, 200, 255) if i == 0 else (0, 100, 200)
        elif snake_style == 2:
            color = (255, 200, 0) if i == 0 else (200, 150, 0)
        else:
            color = GREEN
        pygame.draw.rect(screen, color, (segment[0], segment[1], BLOCK_SIZE, BLOCK_SIZE))

def draw_food(screen, food):
    pygame.draw.rect(screen, RED, (food[0], food[1], BLOCK_SIZE, BLOCK_SIZE))

def random_food(snake):
    while True:
        x = random.randrange(0, WINDOW_WIDTH - 10, BLOCK_SIZE)
        y = random.randrange(0, WINDOW_HEIGHT - 10, BLOCK_SIZE)
        if (x, y) not in snake:
            return (x, y)

def draw_text_center(screen, text, color, y, font):
    text_surface = font.render(text, True, color)
    x = (WINDOW_WIDTH - text_surface.get_width()) // 2
    screen.blit(text_surface, (x, y))

def choose_menu(screen, font, font_small, title, options, bg_color):
    selected = 0
    while True:
        screen.fill(bg_color)
        draw_text_center(screen, title, WHITE, 60, font)
        for i, opt in enumerate(options):
            color = BLUE if i == selected else WHITE
            draw_text_center(screen, opt, color, 140 + i * 40, font_small)
        draw_text_center(screen, 'Use UP/DOWN to select, ENTER to confirm', WHITE, WINDOW_HEIGHT - 60, font_small)
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected = (selected - 1) % len(options)
                elif event.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(options)
                elif event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER:
                    return selected



def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption('Snake Game')
    clock = pygame.time.Clock()
    font = pygame.font.SysFont('Arial', 28)
    font_small = pygame.font.SysFont('Arial', 20)

    # Background options
    backgrounds = [BLACK, (30, 30, 60), (60, 30, 30), (30, 60, 30)]
    bg_names = ['Classic Black', 'Night Blue', 'Brown', 'Forest']
    # Snake style options
    snake_names = ['Classic Green', 'Blue Gradient', 'Gold Gradient']

    # Choose background
    bg_idx = choose_menu(screen, font, font_small, 'Choose Background', bg_names, BLACK)
    bg_color = backgrounds[bg_idx]
    # Choose snake
    snake_idx = choose_menu(screen, font, font_small, 'Choose Snake Style', snake_names, bg_color)

    high_score = load_high_score()

    while True:
        # Game state
        snake = [(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)]
        direction = (BLOCK_SIZE, 0)
        food = random_food(snake)
        score = 0
        running = True
        paused = False

        # Speed control
        base_speed = 8  # Start slower than before
        max_speed = 20  # Cap the speed
        speed_increment = 0.2  # Very small increment per point

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_p:
                        paused = not paused
                    if paused:
                        if event.key == pygame.K_r:
                            paused = False
                        continue
                    if event.key == pygame.K_UP and direction != (0, BLOCK_SIZE):
                        direction = (0, -BLOCK_SIZE)
                    elif event.key == pygame.K_DOWN and direction != (0, -BLOCK_SIZE):
                        direction = (0, BLOCK_SIZE)
                    elif event.key == pygame.K_LEFT and direction != (BLOCK_SIZE, 0):
                        direction = (-BLOCK_SIZE, 0)
                    elif event.key == pygame.K_RIGHT and direction != (-BLOCK_SIZE, 0):
                        direction = (BLOCK_SIZE, 0)

            if paused:
                screen.fill(bg_color)
                draw_text_center(screen, 'Paused', BLUE, WINDOW_HEIGHT // 2 - 40, font)
                draw_text_center(screen, 'Press P to Resume', WHITE, WINDOW_HEIGHT // 2 + 10, font_small)
                pygame.display.flip()
                clock.tick(5)
                continue

            # Move snake
            new_head = (snake[0][0] + direction[0], snake[0][1] + direction[1])

            # Collision detection
            if (
                new_head[0] < 0 or new_head[0] >= WINDOW_WIDTH or
                new_head[1] < 0 or new_head[1] >= WINDOW_HEIGHT or
                new_head in snake
            ):
                running = False
                break

            snake.insert(0, new_head)
            if new_head == food:
                score += 1
                food = random_food(snake)
            else:
                snake.pop()

            screen.fill(bg_color)
            draw_snake(screen, snake, snake_idx)
            draw_food(screen, food)
            score_text = font_small.render(f'Score: {score}', True, WHITE)
            high_score_text = font_small.render(f'High Score: {high_score}', True, WHITE)
            screen.blit(score_text, (10, 10))
            screen.blit(high_score_text, (10, 35))
            pygame.display.flip()

            # Gradually increase speed
            current_speed = min(base_speed + speed_increment * score, max_speed)
            clock.tick(current_speed)


        # Update high score
        if score > high_score:
            high_score = score
            save_high_score(high_score)

        # Game over screen
        screen.fill(bg_color)
        draw_text_center(screen, 'Game Over!', BLUE, WINDOW_HEIGHT // 2 - 60, font)
        draw_text_center(screen, f'Final Score: {score}', WHITE, WINDOW_HEIGHT // 2 - 10, font)
        draw_text_center(screen, f'High Score: {high_score}', WHITE, WINDOW_HEIGHT // 2 + 30, font)
        draw_text_center(screen, 'Press any key to play again or close window to exit.', WHITE, WINDOW_HEIGHT // 2 + 70, font_small)
        pygame.display.flip()

        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                elif event.type == pygame.KEYDOWN:
                    waiting = False

if __name__ == "__main__":
    main()