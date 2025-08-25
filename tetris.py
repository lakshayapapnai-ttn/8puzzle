
import pygame
import random

# Initialize Pygame
pygame.init()

# Constants
BLOCK_SIZE = 30
GRID_WIDTH = 10
GRID_HEIGHT = 20
SCREEN_WIDTH = BLOCK_SIZE * GRID_WIDTH
SCREEN_HEIGHT = BLOCK_SIZE * GRID_HEIGHT
FPS = 60
DROP_SPEED = 500  # ms per drop

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
CYAN = (0, 255, 255)
YELLOW = (255, 255, 0)
MAGENTA = (255, 0, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
ORANGE = (255, 165, 0)

# Tetromino shapes
SHAPES = [
    [[1, 1, 1, 1]],  # I
    [[1, 1], [1, 1]],  # O
    [[1, 1, 1], [0, 1, 0]],  # T
    [[1, 1, 1], [1, 0, 0]],  # L
    [[1, 1, 1], [0, 0, 1]],  # J
    [[1, 1, 0], [0, 1, 1]],  # S
    [[0, 1, 1], [1, 1, 0]]   # Z
]

COLORS = [CYAN, YELLOW, MAGENTA, ORANGE, BLUE, GREEN, RED]

def rotate(shape):
    return [list(row) for row in zip(*shape[::-1])]

def create_piece():
    idx = random.randint(0, len(SHAPES) - 1)
    shape = SHAPES[idx]
    color = COLORS[idx]
    return {'shape': shape, 'color': color}

def valid_position(grid, piece, x, y):
    for py, row in enumerate(piece['shape']):
        for px, cell in enumerate(row):
            if cell:
                if x + px < 0 or x + px >= GRID_WIDTH or y + py >= GRID_HEIGHT:
                    return False
                if y + py >= 0 and grid[y + py][x + px] != BLACK:
                    return False
    return True

def merge_piece(grid, piece, x, y):
    for py, row in enumerate(piece['shape']):
        for px, cell in enumerate(row):
            if cell and y + py >= 0:
                grid[y + py][x + px] = piece['color']

def clear_lines(grid):
    new_grid = [row for row in grid if any(cell == BLACK for cell in row) or not all(cell != BLACK for cell in row)]
    lines_cleared = GRID_HEIGHT - len(new_grid)
    for _ in range(lines_cleared):
        new_grid.insert(0, [BLACK for _ in range(GRID_WIDTH)])
    return new_grid, lines_cleared

def draw_grid(screen, grid):
    for y in range(GRID_HEIGHT):
        for x in range(GRID_WIDTH):
            pygame.draw.rect(screen, grid[y][x], (x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE - 1, BLOCK_SIZE - 1))

def draw_piece(screen, piece, x, y):
    for py, row in enumerate(piece['shape']):
        for px, cell in enumerate(row):
            if cell:
                pygame.draw.rect(screen, piece['color'],
                    ((x + px) * BLOCK_SIZE, (y + py) * BLOCK_SIZE, BLOCK_SIZE - 1, BLOCK_SIZE - 1))

def game_over_screen(screen, score):
    font = pygame.font.SysFont('Arial', 36)
    text = font.render('Game Over', True, WHITE)
    score_text = font.render(f'Score: {score}', True, WHITE)
    screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, SCREEN_HEIGHT // 2 - 40))
    screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, SCREEN_HEIGHT // 2 + 10))
    pygame.display.flip()
    pygame.time.wait(2000)

def main():
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Tetris")
    clock = pygame.time.Clock()
    grid = [[BLACK for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
    current_piece = create_piece()
    piece_x = GRID_WIDTH // 2 - len(current_piece['shape'][0]) // 2
    piece_y = 0
    drop_timer = 0
    score = 0
    running = True
    fast_drop = False

    while running:
        dt = clock.tick(FPS)
        drop_timer += dt
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    if valid_position(grid, current_piece, piece_x - 1, piece_y):
                        piece_x -= 1
                elif event.key == pygame.K_RIGHT:
                    if valid_position(grid, current_piece, piece_x + 1, piece_y):
                        piece_x += 1
                elif event.key == pygame.K_DOWN:
                    fast_drop = True
                elif event.key == pygame.K_UP:
                    rotated = {'shape': rotate(current_piece['shape']), 'color': current_piece['color']}
                    if valid_position(grid, rotated, piece_x, piece_y):
                        current_piece = rotated
                elif event.key == pygame.K_SPACE:
                    # Hard drop
                    while valid_position(grid, current_piece, piece_x, piece_y + 1):
                        piece_y += 1
                    merge_piece(grid, current_piece, piece_x, piece_y)
                    grid, lines = clear_lines(grid)
                    score += lines * 100
                    current_piece = create_piece()
                    piece_x = GRID_WIDTH // 2 - len(current_piece['shape'][0]) // 2
                    piece_y = 0
                    if not valid_position(grid, current_piece, piece_x, piece_y):
                        game_over_screen(screen, score)
                        running = False
            elif event.type == pygame.KEYUP:
                if event.key == pygame.K_DOWN:
                    fast_drop = False

        # Piece drop
        speed = 50 if fast_drop else DROP_SPEED
        if drop_timer > speed:
            if valid_position(grid, current_piece, piece_x, piece_y + 1):
                piece_y += 1
            else:
                merge_piece(grid, current_piece, piece_x, piece_y)
                grid, lines = clear_lines(grid)
                score += lines * 100
                current_piece = create_piece()
                piece_x = GRID_WIDTH // 2 - len(current_piece['shape'][0]) // 2
                piece_y = 0
                if not valid_position(grid, current_piece, piece_x, piece_y):
                    game_over_screen(screen, score)
                    running = False
            drop_timer = 0

        screen.fill(BLACK)
        draw_grid(screen, grid)
        draw_piece(screen, current_piece, piece_x, piece_y)
        # Draw score
        font = pygame.font.SysFont('Arial', 24)
        score_text = font.render(f'Score: {score}', True, WHITE)
        screen.blit(score_text, (10, 10))
        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()