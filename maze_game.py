import pygame
from maze_generator import MazeGenerator

pygame.init()

# Screen dimensions
INFO = pygame.display.Info()
SCREEN_WIDTH = INFO.current_w - 100
SCREEN_HEIGHT = INFO.current_h - 100
SCREEN = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Maze Game")

pygame.key.set_repeat(200, 50)

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED   = (255, 0, 0)

# Menu/UI colors
GRAY = (60, 60, 60)
LIGHT_GRAY = (120, 120, 120)
YELLOW = (255, 220, 0)
BLUE = (80, 160, 255)
PURPLE = (170, 90, 255)
PINK = (255, 192, 203)

# Fonts
TITLE_FONT = pygame.font.SysFont(None, 72)
TEXT_FONT = pygame.font.SysFont(None, 36)
SMALL_FONT = pygame.font.SysFont(None, 28)

# --- Level settings ---
level = 1
BASE_W, BASE_H = 31, 21
GROW_EVERY_LEVEL = True
GROW_BY = 2
MAX_W, MAX_H = 71, 51

def make_level(level_num):
    if GROW_EVERY_LEVEL:
        w = min(BASE_W + (level_num - 1) * GROW_BY, MAX_W)
        h = min(BASE_H + (level_num - 1) * GROW_BY, MAX_H)
        if w % 2 == 0: w += 1
        if h % 2 == 0: h += 1
    else:
        w, h = BASE_W, BASE_H

    cell_size = min(SCREEN_WIDTH // w, SCREEN_HEIGHT // h)
    offset_x = (SCREEN_WIDTH - w * cell_size) // 2
    offset_y = (SCREEN_HEIGHT - h * cell_size) // 2

    maze_gen = MazeGenerator(w, h)
    maze = maze_gen.generate(1, 1)

    exit_x, exit_y = w - 2, h - 2
    maze[exit_y][exit_x] = 0

    return maze, w, h, cell_size, offset_x, offset_y, exit_x, exit_y

def draw_button(rect, label, bg_color, text_color=WHITE, outline=False, outline_color=WHITE, outline_width=4):
    pygame.draw.rect(SCREEN, bg_color, rect, border_radius=12)
    if outline:
        pygame.draw.rect(SCREEN, outline_color, rect, outline_width, border_radius=12)

    text_surf = TEXT_FONT.render(label, True, text_color)
    text_rect = text_surf.get_rect(center=rect.center)
    SCREEN.blit(text_surf, text_rect)

def main_menu():
    # 4 player color options
    color_options = [
        ("Pink", PINK),
        ("Blue", BLUE),
        ("Purple", PURPLE),
        ("Yellow", YELLOW),
    ]

    selected_idx = 0  # default selection

    # Layout
    title = TITLE_FONT.render("Maze Game", True, WHITE)
    subtitle = SMALL_FONT.render("Choose your player color, then hit Start", True, LIGHT_GRAY)

    # Buttons positioning
    btn_w, btn_h = 220, 60
    gap = 18

    start_btn = pygame.Rect((SCREEN_WIDTH - btn_w) // 2, int(SCREEN_HEIGHT * 0.75), btn_w, btn_h)

    # color buttons (2x2 grid)
    grid_w = btn_w * 2 + gap
    start_x = (SCREEN_WIDTH - grid_w) // 2
    start_y = int(SCREEN_HEIGHT * 0.40)

    color_btn_rects = []
    for i in range(4):
        row = i // 2
        col = i % 2
        x = start_x + col * (btn_w + gap)
        y = start_y + row * (btn_h + gap)
        color_btn_rects.append(pygame.Rect(x, y, btn_w, btn_h))

    running_menu = True
    while running_menu:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None  # signal quit

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos

                # color selection
                for i, rect in enumerate(color_btn_rects):
                    if rect.collidepoint(mx, my):
                        selected_idx = i

                # start
                if start_btn.collidepoint(mx, my):
                    return color_options[selected_idx][1]

        # draw menu
        SCREEN.fill(BLACK)

        SCREEN.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, int(SCREEN_HEIGHT * 0.20))))
        SCREEN.blit(subtitle, subtitle.get_rect(center=(SCREEN_WIDTH // 2, int(SCREEN_HEIGHT * 0.28))))

        # draw color buttons
        for i, rect in enumerate(color_btn_rects):
            name, color = color_options[i]
            is_selected = (i == selected_idx)

            # filled with the option color
            pygame.draw.rect(SCREEN, color, rect, border_radius=12)

            # selection outline
            if is_selected:
                pygame.draw.rect(SCREEN, WHITE, rect, 5, border_radius=12)
            else:
                pygame.draw.rect(SCREEN, GRAY, rect, 3, border_radius=12)

            # label
            label_surf = TEXT_FONT.render(name, True, BLACK if name == "Yellow" else WHITE)
            SCREEN.blit(label_surf, label_surf.get_rect(center=rect.center))

        # start button (changes on hover)
        mx, my = pygame.mouse.get_pos()
        start_hover = start_btn.collidepoint(mx, my)
        draw_button(start_btn, "Start", LIGHT_GRAY if start_hover else GRAY)

        pygame.display.flip()

# --- MENU FIRST ---
player_color = main_menu()
if player_color is None:
    pygame.quit()
    raise SystemExit

# --- GAME SETUP ---
maze, MAZE_WIDTH, MAZE_HEIGHT, CELL_SIZE, OFFSET_X, OFFSET_Y, exit_x, exit_y = make_level(level)
player_x, player_y = 1, 1

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            new_player_x, new_player_y = player_x, player_y

            if event.key == pygame.K_w:
                new_player_y -= 1
            elif event.key == pygame.K_s:
                new_player_y += 1
            elif event.key == pygame.K_a:
                new_player_x -= 1
            elif event.key == pygame.K_d:
                new_player_x += 1
            elif event.key == pygame.K_ESCAPE:
                running = False

            # move if valid path
            if (0 <= new_player_x < MAZE_WIDTH and
                0 <= new_player_y < MAZE_HEIGHT and
                maze[new_player_y][new_player_x] == 0):
                player_x, player_y = new_player_x, new_player_y

            # level complete
            if (player_x, player_y) == (exit_x, exit_y):
                level += 1
                maze, MAZE_WIDTH, MAZE_HEIGHT, CELL_SIZE, OFFSET_X, OFFSET_Y, exit_x, exit_y = make_level(level)
                player_x, player_y = 1, 1

    # draw
    SCREEN.fill(BLACK)

    for y in range(MAZE_HEIGHT):
        for x in range(MAZE_WIDTH):
            rect = pygame.Rect(x * CELL_SIZE + OFFSET_X, y * CELL_SIZE + OFFSET_Y, CELL_SIZE, CELL_SIZE)
            if maze[y][x] == 1:
                pygame.draw.rect(SCREEN, WHITE, rect)
            elif (x, y) == (exit_x, exit_y):
                pygame.draw.rect(SCREEN, RED, rect)
            elif (x, y) == (1, 1):
                pygame.draw.rect(SCREEN, GREEN, rect)

    # player
    player_center_x = player_x * CELL_SIZE + OFFSET_X + CELL_SIZE // 2
    player_center_y = player_y * CELL_SIZE + OFFSET_Y + CELL_SIZE // 2
    pygame.draw.circle(SCREEN, player_color, (player_center_x, player_center_y), CELL_SIZE // 3)

    pygame.display.flip()

pygame.quit()