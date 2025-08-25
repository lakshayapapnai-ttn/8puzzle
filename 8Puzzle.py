import pygame
import sys
import random
import heapq

# --- Constants ---
SIZE = 3
TILE_SIZE = 100
MARGIN = 10
BOARD_SIZE = SIZE * TILE_SIZE + (SIZE + 1) * MARGIN
INFO_HEIGHT = 120
WINDOW_WIDTH = BOARD_SIZE + 400  # extra space for goal state
WINDOW_HEIGHT = BOARD_SIZE + INFO_HEIGHT
FONT_SIZE = 50
BG_COLOR = (30, 30, 30)
TILE_COLOR = (200, 200, 200)
EMPTY_COLOR = (60, 60, 60)
TEXT_COLOR = (20, 20, 20)
BUTTON_COLOR = (100, 180, 100)
BUTTON_TEXT_COLOR = (255, 255, 255)
GOAL_COLOR = (180, 180, 255)

# --- Helper Functions ---
def is_solvable(state):
    arr = [n for n in state if n != 0]
    inv = 0
    for i in range(len(arr)):
        for j in range(i+1, len(arr)):
            if arr[i] > arr[j]:
                inv += 1
    return inv % 2 == 0

def shuffle_board():
    state = list(range(1, SIZE*SIZE)) + [0]
    while True:
        random.shuffle(state)
        if is_solvable(state) and state != list(range(1, SIZE*SIZE)) + [0]:
            return tuple(state)

def manhattan(state):
    dist = 0
    for idx, val in enumerate(state):
        if val == 0:
            continue
        x, y = idx % SIZE, idx // SIZE
        gx, gy = (val-1) % SIZE, (val-1) // SIZE
        dist += abs(x - gx) + abs(y - gy)
    return dist

# --- A* Solver ---
def get_neighbors(state):
    idx = state.index(0)
    x, y = idx % SIZE, idx // SIZE
    moves = []
    for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
        nx, ny = x+dx, y+dy
        if 0 <= nx < SIZE and 0 <= ny < SIZE:
            nidx = ny*SIZE + nx
            new = list(state)
            new[idx], new[nidx] = new[nidx], new[idx]
            moves.append(tuple(new))
    return moves

def a_star(start):
    goal = tuple(range(1, SIZE*SIZE)) + (0,)
    heap = [(manhattan(start), 0, start, [])]
    seen = {start: 0}
    while heap:
        est, cost, state, path = heapq.heappop(heap)
        if state == goal:
            return path + [state]
        for neighbor in get_neighbors(state):
            ncost = cost + 1
            if neighbor not in seen or ncost < seen[neighbor]:
                seen[neighbor] = ncost
                heapq.heappush(heap, (ncost + manhattan(neighbor), ncost, neighbor, path + [state]))
    return None

# --- Pygame UI ---
def draw_board(screen, state, font, offset_x=0, offset_y=0, highlight=None):
    for i, val in enumerate(state):
        x = offset_x + (i % SIZE) * TILE_SIZE + (i % SIZE + 1) * MARGIN
        y = offset_y + (i // SIZE) * TILE_SIZE + (i // SIZE + 1) * MARGIN
        rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
        if highlight and highlight[i]:
            color = GOAL_COLOR
        else:
            color = EMPTY_COLOR if val == 0 else TILE_COLOR
        pygame.draw.rect(screen, color, rect, border_radius=12)
        if val != 0:
            text = font.render(str(val), True, TEXT_COLOR)
            text_rect = text.get_rect(center=rect.center)
            screen.blit(text, text_rect)

def draw_button(screen, rect, text, font):
    pygame.draw.rect(screen, BUTTON_COLOR, rect, border_radius=8)
    label = font.render(text, True, BUTTON_TEXT_COLOR)
    label_rect = label.get_rect(center=rect.center)
    screen.blit(label, label_rect)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption('8-Puzzle Game')
    font = pygame.font.SysFont('Arial', FONT_SIZE)
    font_small = pygame.font.SysFont('Arial', 28)
    font_tiny = pygame.font.SysFont('Arial', 22)
    state = shuffle_board()
    move_count = 0
    solution = []
    show_solution = False
    solution_step = 0
    running = True
    solved = False

    # Button layout
    btn_y = BOARD_SIZE + 20
    shuffle_btn = pygame.Rect(30, btn_y, 160, 50)
    solve_btn = pygame.Rect(220, btn_y, 160, 50)
    show_btn = pygame.Rect(410, btn_y, 200, 50)

    # Goal state for display
    goal_state = tuple(range(1, SIZE*SIZE)) + (0,)
    goal_offset_x = BOARD_SIZE + 40
    goal_offset_y = 40

    while running:
        screen.fill(BG_COLOR)
        # Draw main board
        draw_board(screen, state, font, offset_x=0, offset_y=0)
        # Draw goal state
        draw_board(screen, goal_state, font_tiny, offset_x=goal_offset_x, offset_y=goal_offset_y, highlight=[True]*9)
        goal_label = font_small.render('Goal State', True, (200,200,255))
        screen.blit(goal_label, (goal_offset_x, goal_offset_y - 32))

        # Draw buttons
        draw_button(screen, shuffle_btn, 'Shuffle', font_small)
        draw_button(screen, solve_btn, 'Solve', font_small)
        draw_button(screen, show_btn, 'Show Solution', font_small)

        # Move counter
        moves_label = font_small.render(f'Moves: {move_count}', True, (255,255,255))
        screen.blit(moves_label, (30, BOARD_SIZE + 80))
        if solved:
            win_label = font_small.render('Solved!', True, (0,255,0))
            screen.blit(win_label, (BOARD_SIZE//2 - 40, 10))

        # Solution info
        if solution:
            sol_label = font_tiny.render(f'Solution Length: {len(solution)-1}', True, (255,255,0))
            screen.blit(sol_label, (goal_offset_x, goal_offset_y + BOARD_SIZE + 10))
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                if shuffle_btn.collidepoint(mx, my):
                    state = shuffle_board()
                    move_count = 0
                    solution = []
                    show_solution = False
                    solution_step = 0
                    solved = False
                elif solve_btn.collidepoint(mx, my):
                    solution = a_star(state)
                    show_solution = False
                    solution_step = 0
                elif show_btn.collidepoint(mx, my) and solution:
                    show_solution = True
                    solution_step = 0
                elif my < BOARD_SIZE and mx < BOARD_SIZE:
                    x = mx // (TILE_SIZE + MARGIN)
                    y = my // (TILE_SIZE + MARGIN)
                    idx = y * SIZE + x
                    zero = state.index(0)
                    zx, zy = zero % SIZE, zero // SIZE
                    if abs(zx - x) + abs(zy - y) == 1:
                        new = list(state)
                        new[zero], new[idx] = new[idx], new[zero]
                        state = tuple(new)
                        move_count += 1
                        solved = state == goal_state
                        solution = []
                        show_solution = False
                        solution_step = 0
            elif event.type == pygame.KEYDOWN:
                zero = state.index(0)
                zx, zy = zero % SIZE, zero // SIZE
                if event.key == pygame.K_UP and zy < SIZE - 1:
                    swap = zero + SIZE
                elif event.key == pygame.K_DOWN and zy > 0:
                    swap = zero - SIZE
                elif event.key == pygame.K_LEFT and zx < SIZE - 1:
                    swap = zero + 1
                elif event.key == pygame.K_RIGHT and zx > 0:
                    swap = zero - 1
                else:
                    swap = None
                if swap is not None:
                    new = list(state)
                    new[zero], new[swap] = new[swap], new[zero]
                    state = tuple(new)
                    move_count += 1
                    solved = state == goal_state
                    solution = []
                    show_solution = False
                    solution_step = 0

        if show_solution and solution:
            if solution_step < len(solution):
                pygame.time.wait(350)
                state = solution[solution_step]
                solution_step += 1
                move_count += 1
                solved = state == goal_state
            else:
                show_solution = False

    pygame.quit()

if __name__ == "__main__":
    main()
