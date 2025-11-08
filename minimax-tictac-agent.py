"""
Tic-Tac-Toe (GUI) with Minimax + Alpha-Beta pruning
File: tic_tac_toe_pygame_minimax.py

How to run:
1. Install pygame: pip install pygame
2. Run: python tic_tac_toe_pygame_minimax.py

Controls:
- Click a cell to place your move (you are 'X').
- Press R to restart the game.
- Toggle who goes first via the "First: Human/AI" button on screen.

The AI uses Minimax with Alpha-Beta pruning and plays optimally.
"""
import pygame
import sys
import math
from typing import List, Optional, Tuple

# --- Config ---
WIDTH, HEIGHT = 600, 700
BOARD_TOP = 100
CELL_SIZE = WIDTH // 3
LINE_WIDTH = 6
CIRCLE_RADIUS = CELL_SIZE // 4
PADDING = 20
FPS = 30

# Colors
BG_COLOR = (28, 28, 30)
LINE_COLOR = (230, 230, 230)
X_COLOR = (239, 71, 111)
O_COLOR = (129, 199, 132)
TEXT_COLOR = (245, 245, 245)
HIGHLIGHT_COLOR = (255, 195, 0)

# Players
HUMAN = 'X'
AI = 'O'
EMPTY = None

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Tic-Tac-Toe: Human (X) vs AI (O) — Minimax + Alpha-Beta')
clock = pygame.time.Clock()

FONT_BIG = pygame.font.SysFont(None, 40)
FONT_MED = pygame.font.SysFont(None, 28)
FONT_SMALL = pygame.font.SysFont(None, 20)

# --- Game state ---
board: List[List[Optional[str]]] = [[EMPTY] * 3 for _ in range(3)]
current_player = HUMAN
running = True
winner: Optional[str] = None
winning_line: Optional[Tuple[Tuple[int,int], Tuple[int,int]]] = None
human_starts = True

# --- Utility functions ---

def reset_game():
    global board, current_player, winner, winning_line
    board = [[EMPTY] * 3 for _ in range(3)]
    winner = None
    winning_line = None
    current_player = HUMAN if human_starts else AI


def available_moves(bd: List[List[Optional[str]]]) -> List[Tuple[int,int]]:
    moves = []
    for r in range(3):
        for c in range(3):
            if bd[r][c] is EMPTY:
                moves.append((r,c))
    return moves


def check_winner(bd: List[List[Optional[str]]]) -> Tuple[Optional[str], Optional[Tuple[Tuple[int,int], Tuple[int,int]]]]:
    # rows
    for r in range(3):
        if bd[r][0] and bd[r][0] == bd[r][1] == bd[r][2]:
            return bd[r][0], ((r,0),(r,2))
    # cols
    for c in range(3):
        if bd[0][c] and bd[0][c] == bd[1][c] == bd[2][c]:
            return bd[0][c], ((0,c),(2,c))
    # diagonals
    if bd[0][0] and bd[0][0] == bd[1][1] == bd[2][2]:
        return bd[0][0], ((0,0),(2,2))
    if bd[0][2] and bd[0][2] == bd[1][1] == bd[2][0]:
        return bd[0][2], ((0,2),(2,0))
    # draw
    if all(bd[r][c] is not EMPTY for r in range(3) for c in range(3)):
        return 'Draw', None
    return None, None

# --- Minimax with Alpha-Beta ---

def minimax(bd: List[List[Optional[str]]], depth: int, is_max: bool, alpha: int, beta: int) -> int:
    win, _ = check_winner(bd)
    if win == AI:
        return 10 - depth
    elif win == HUMAN:
        return depth - 10
    elif win == 'Draw':
        return 0

    if is_max:
        max_eval = -math.inf
        for (r,c) in available_moves(bd):
            bd[r][c] = AI
            eval = minimax(bd, depth+1, False, alpha, beta)
            bd[r][c] = EMPTY
            max_eval = max(max_eval, eval)
            alpha = max(alpha, eval)
            if beta <= alpha:
                break
        return max_eval
    else:
        min_eval = math.inf
        for (r,c) in available_moves(bd):
            bd[r][c] = HUMAN
            eval = minimax(bd, depth+1, True, alpha, beta)
            bd[r][c] = EMPTY
            min_eval = min(min_eval, eval)
            beta = min(beta, eval)
            if beta <= alpha:
                break
        return min_eval


def ai_best_move(bd: List[List[Optional[str]]]) -> Tuple[int,int]:
    best_score = -math.inf
    best_move = (-1,-1)
    for (r,c) in available_moves(bd):
        bd[r][c] = AI
        score = minimax(bd, 0, False, -math.inf, math.inf)
        bd[r][c] = EMPTY
        if score > best_score:
            best_score = score
            best_move = (r,c)
    return best_move

# --- Drawing functions ---

def draw_board():
    screen.fill(BG_COLOR)
    # Title area
    title = FONT_BIG.render('Tic-Tac-Toe: Human (X) vs AI (O)', True, TEXT_COLOR)
    screen.blit(title, (WIDTH//2 - title.get_width()//2, 10))

    # Info text
    info = FONT_MED.render(f"Turn: {'Human (X)' if current_player==HUMAN else 'AI (O)'}", True, TEXT_COLOR)
    screen.blit(info, (20, 60))

    first_text = FONT_SMALL.render(f"First: {'Human' if human_starts else 'AI'} (click to toggle)", True, TEXT_COLOR)
    screen.blit(first_text, (WIDTH-240, 60))

    restart_text = FONT_SMALL.render('Press R to restart', True, TEXT_COLOR)
    screen.blit(restart_text, (20, HEIGHT-40))

    # Draw grid
    for i in range(1, 3):
        # vertical
        pygame.draw.line(screen, LINE_COLOR, (i*CELL_SIZE, BOARD_TOP), (i*CELL_SIZE, BOARD_TOP + 3*CELL_SIZE), LINE_WIDTH)
        # horizontal
        pygame.draw.line(screen, LINE_COLOR, (0, BOARD_TOP + i*CELL_SIZE), (WIDTH, BOARD_TOP + i*CELL_SIZE), LINE_WIDTH)

    # Draw moves
    for r in range(3):
        for c in range(3):
            center_x = c*CELL_SIZE + CELL_SIZE//2
            center_y = BOARD_TOP + r*CELL_SIZE + CELL_SIZE//2
            if board[r][c] == HUMAN:
                # draw X
                offset = CELL_SIZE//4
                pygame.draw.line(screen, X_COLOR, (center_x - offset, center_y - offset), (center_x + offset, center_y + offset), LINE_WIDTH)
                pygame.draw.line(screen, X_COLOR, (center_x - offset, center_y + offset), (center_x + offset, center_y - offset), LINE_WIDTH)
            elif board[r][c] == AI:
                pygame.draw.circle(screen, O_COLOR, (center_x, center_y), CIRCLE_RADIUS, LINE_WIDTH)

    # highlight winning line
    if winning_line:
        (r1,c1),(r2,c2) = winning_line
        start_x = c1*CELL_SIZE + CELL_SIZE//2
        start_y = BOARD_TOP + r1*CELL_SIZE + CELL_SIZE//2
        end_x = c2*CELL_SIZE + CELL_SIZE//2
        end_y = BOARD_TOP + r2*CELL_SIZE + CELL_SIZE//2
        pygame.draw.line(screen, HIGHLIGHT_COLOR, (start_x, start_y), (end_x, end_y), LINE_WIDTH+4)

    # Result text
    if winner:
        if winner == 'Draw':
            res_text = FONT_BIG.render('Draw!', True, TEXT_COLOR)
        else:
            res_text = FONT_BIG.render(f'{winner} wins!', True, TEXT_COLOR)
        screen.blit(res_text, (WIDTH//2 - res_text.get_width()//2, BOARD_TOP + 3*CELL_SIZE + 10))

    pygame.display.flip()

# --- Input helpers ---

def pos_to_cell(x: int, y: int) -> Optional[Tuple[int,int]]:
    if y < BOARD_TOP or y > BOARD_TOP + 3*CELL_SIZE:
        return None
    c = x // CELL_SIZE
    r = (y - BOARD_TOP) // CELL_SIZE
    if 0 <= r < 3 and 0 <= c < 3:
        return (r,c)
    return None

# --- Main loop ---
reset_game()

while running:
    clock.tick(FPS)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            break
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                reset_game()
            elif event.key == pygame.K_ESCAPE:
                running = False
                break
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            # toggle who starts if clicking the first area
            if WIDTH-240 <= mx <= WIDTH-20 and 60 <= my <= 90:
                human_starts = not human_starts
                reset_game()
                continue
            if winner is None and current_player == HUMAN:
                cell = pos_to_cell(mx, my)
                if cell:
                    r,c = cell
                    if board[r][c] is EMPTY:
                        board[r][c] = HUMAN
                        # check winner
                        w, wl = check_winner(board)
                        if w:
                            winner = w
                            winning_line = wl
                        else:
                            current_player = AI

    # If it's AI's turn and no winner yet, compute and play
    if winner is None and current_player == AI:
        # AI move
        r,c = ai_best_move(board)
        if (r,c) != (-1,-1):
            board[r][c] = AI
        w, wl = check_winner(board)
        if w:
            winner = w
            winning_line = wl
        else:
            current_player = HUMAN

    draw_board()

pygame.quit()
sys.exit()

