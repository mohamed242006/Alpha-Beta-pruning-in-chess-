import chess
import pygame
import random
import time
from collections import defaultdict

print("Initializing Pygame...")
pygame.init()

# Screen settings
WIDTH = 640
HEIGHT = 640
SQUARE_SIZE = WIDTH // 8
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Chess: Human (White) vs Alpha-Beta AI (Black)")
print("Pygame window created")

# Colors
WHITE_SQUARE = (240, 217, 181)
BLACK_SQUARE = (181, 136, 99)
HIGHLIGHT = (247, 247, 105)
MOVE_HIGHLIGHT = (106, 168, 79)
LAST_MOVE_HIGHLIGHT = (200, 200, 0)

# Font for text rendering
font = pygame.font.SysFont('Arial', 36)

def load_piece_images():
    print("Loading piece images...")
    pieces = {'pawn': 'p', 'knight': 'n', 'bishop': 'b', 'rook': 'r', 'queen': 'q', 'king': 'k'}
    images = {}
    for color in ['white', 'black']:
        for piece, symbol in pieces.items():
            try:
                image = pygame.image.load(f"{color}-{piece}.png")
                image = pygame.transform.scale(image, (SQUARE_SIZE, SQUARE_SIZE))
                images[f"{color[0]}{symbol}"] = image
            except FileNotFoundError:
                print(f"Image not found: {color}-{piece}.png, using text rendering")
                return None
    print("Images loaded successfully")
    return images

piece_images = load_piece_images()

def draw_board(board, selected_square=None, possible_moves=None, last_move=None):
    print("Drawing board...")
    
    # Draw the squares
    for row in range(8):
        for col in range(8):
            color = WHITE_SQUARE if (row + col) % 2 == 0 else BLACK_SQUARE
            pygame.draw.rect(screen, color, (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))
    
    # Highlight last move
    if last_move:
        for square in [last_move.from_square, last_move.to_square]:
            col = chess.square_file(square)
            row = 7 - chess.square_rank(square)
            pygame.draw.rect(screen, LAST_MOVE_HIGHLIGHT, (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE), 3)
    
    # Highlight selected square
    if selected_square is not None:
        col = chess.square_file(selected_square)
        row = 7 - chess.square_rank(selected_square)
        pygame.draw.rect(screen, HIGHLIGHT, (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE), 4)
    
    # Highlight possible moves
    if possible_moves:
        for move in possible_moves:
            col = chess.square_file(move.to_square)
            row = 7 - chess.square_rank(move.to_square)
            s = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
            s.fill((*MOVE_HIGHLIGHT, 150))
            screen.blit(s, (col * SQUARE_SIZE, row * SQUARE_SIZE))
    
    # Draw pieces
    for square in chess.SQUARES:
        piece = board.piece_at(square)
        if piece:
            col = chess.square_file(square)
            row = 7 - chess.square_rank(square)

            if piece_images:
                color_prefix = 'w' if piece.color == chess.WHITE else 'b'
                piece_symbol = piece.symbol().lower()
                key = f"{color_prefix}{piece_symbol}"
                if key in piece_images:
                    screen.blit(piece_images[key], (col * SQUARE_SIZE, row * SQUARE_SIZE))
                    continue  # ✅ Skip letters if image exists

            # Fallback: draw letter if no image
            text_color = (0, 0, 0) if piece.color == chess.WHITE else (255, 255, 255)
            text = font.render(piece.symbol().upper(), True, text_color)
            screen.blit(
                text,
                (col * SQUARE_SIZE + SQUARE_SIZE // 2 - text.get_width() // 2,
                 row * SQUARE_SIZE + SQUARE_SIZE // 2 - text.get_height() // 2)
            )
    
    pygame.display.flip()

def get_human_move(board):
    print("Waiting for human move...")
    selected_square = None
    possible_moves = []
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                print("Quit event detected")
                return None
            if event.type == pygame.MOUSEBUTTONDOWN:
                print(f"Mouse click at {event.pos}")
                col = event.pos[0] // SQUARE_SIZE
                row = 7 - (event.pos[1] // SQUARE_SIZE)
                if 0 <= col < 8 and 0 <= row < 8:
                    square = chess.square(col, row)
                    print(f"Clicked square: {chess.square_name(square)}")
                    
                    if selected_square is None:
                        piece = board.piece_at(square)
                        if piece and piece.color == chess.WHITE:
                            selected_square = square
                            possible_moves = [move for move in board.legal_moves if move.from_square == selected_square]
                            print(f"Selected piece at {chess.square_name(square)}, possible moves: {[str(m) for m in possible_moves]}")
                    else:
                        move = chess.Move(selected_square, square)
                        if (board.piece_at(selected_square).piece_type == chess.PAWN and 
                            chess.square_rank(square) in [0, 7]):
                            move = chess.Move(selected_square, square, promotion=chess.QUEEN)
                        
                        if move in board.legal_moves:
                            print(f"Valid move: {str(move)}")
                            return move
                        else:
                            piece = board.piece_at(square)
                            if piece and piece.color == chess.WHITE:
                                selected_square = square
                                possible_moves = [move for move in board.legal_moves if move.from_square == selected_square]
                                print(f"Switched selection to {chess.square_name(square)}")
                            else:
                                selected_square = None
                                possible_moves = []
                                print("Deselected piece")
                
                draw_board(board, selected_square, possible_moves)
        
        time.sleep(0.01)

piece_values = {
    chess.PAWN: 100,
    chess.KNIGHT: 300,
    chess.BISHOP: 300,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0
}

def evaluate_board(board):
    if board.is_checkmate():
        return -1000000 if board.turn == chess.WHITE else 1000000
    if board.is_stalemate() or board.is_insufficient_material() or board.can_claim_draw():
        return 0
    
    white_score = 0
    black_score = 0
    for piece in board.piece_map().values():
        value = piece_values[piece.piece_type]
        if piece.color == chess.WHITE:
            white_score += value
        else:
            black_score += value
    
    return white_score - black_score

def get_ordered_moves(board):
    moves = list(board.legal_moves)
    def move_priority(move):
        score = 0
        if board.is_capture(move):
            captured = board.piece_at(move.to_square)
            attacker = board.piece_at(move.from_square)
            if captured and attacker:
                score += piece_values[captured.piece_type] - piece_values[attacker.piece_type] / 100
        board.push(move)
        if board.is_check():
            score += 1000
        board.pop()
        return score
    moves.sort(key=move_priority, reverse=True)
    return moves

def alphabeta(board, depth, alpha, beta, is_maximizing, use_ordering):
    if depth == 0 or board.is_game_over():
        return evaluate_board(board)
    
    moves = get_ordered_moves(board) if use_ordering else list(board.legal_moves)
    
    if is_maximizing:
        max_eval = -float('inf')
        for move in moves:
            board.push(move)
            eval = alphabeta(board, depth - 1, alpha, beta, False, use_ordering)
            board.pop()
            max_eval = max(max_eval, eval)
            alpha = max(alpha, eval)
            if beta <= alpha:
                break
        return max_eval
    else:
        min_eval = float('inf')
        for move in moves:
            board.push(move)
            eval = alphabeta(board, depth - 1, alpha, beta, True, use_ordering)
            board.pop()
            min_eval = min(min_eval, eval)
            beta = min(beta, eval)
            if beta <= alpha:
                break
        return min_eval

def get_best_move(board, max_depth, use_ordering, time_limit=1.0):
    print("Calculating AI move...")
    start_time = time.time()
    is_maximizing = board.turn == chess.WHITE
    best_move = None
    best_value = -float('inf') if is_maximizing else float('inf')
    
    for depth in range(1, max_depth + 1):
        if time.time() - start_time > time_limit:
            print(f"Time limit reached at depth {depth}")
            break
        moves = get_ordered_moves(board) if use_ordering else list(board.legal_moves)
        current_best_move = None
        current_best_value = -float('inf') if is_maximizing else float('inf')
        
        for move in moves:
            board.push(move)
            move_value = alphabeta(board, depth - 1, -float('inf'), float('inf'), not is_maximizing, use_ordering)
            board.pop()
            
            if is_maximizing:
                if move_value > current_best_value:
                    current_best_value = move_value
                    current_best_move = move
            else:
                if move_value < current_best_value:
                    current_best_value = move_value
                    current_best_move = move
        
        if current_best_move:
            best_move = current_best_move
            best_value = current_best_value
    
    print(f"AI selected move: {best_move}")
    return best_move if best_move else random.choice(list(board.legal_moves)) if board.legal_moves else None

def random_ai_move(board):
    legal_moves = list(board.legal_moves)
    return random.choice(legal_moves) if legal_moves else None

def alpha_beta_ai_move(board, depth=4, use_ordering=True):
    return get_best_move(board, depth, use_ordering, time_limit=1.0)

def simulate_game(agent_white, agent_black, max_moves=200):
    print("Starting simulation...")
    board = chess.Board()
    move_count = 0
    try:
        while not board.is_game_over() and move_count < max_moves:
            agent = agent_white if board.turn == chess.WHITE else agent_black
            move = agent(board)
            if move and move in board.legal_moves:
                board.push(move)
                move_count += 1
            else:
                print("Invalid move in simulation")
                return "1/2-1/2"
        result = board.result()
        print(f"Simulation ended with result: {result}")
        return result
    except Exception as e:
        print(f"Simulation error: {e}")
        return "1/2-1/2"

def run_simulations(num_games=10):
    print("\nSimulating Alpha-Beta (depth=4, ordering=True) vs Random:")
    results_ab_vs_random = defaultdict(int)
    for i in range(num_games):
        print(f"Simulation {i+1}/{num_games} (AB vs Random)")
        result = simulate_game(lambda b: alpha_beta_ai_move(b, 4, True), random_ai_move)
        results_ab_vs_random[result] += 1
        result = simulate_game(random_ai_move, lambda b: alpha_beta_ai_move(b, 4, True))
        results_ab_vs_random['0-1' if result == '1-0' else '1-0' if result == '0-1' else result] += 1
    ab_wins = results_ab_vs_random['1-0'] + results_ab_vs_random['0-1']
    total = num_games * 2
    print(f"Alpha-Beta wins: {ab_wins / total * 100:.2f}%")
    print(f"Draws: {results_ab_vs_random['1/2-1/2'] / total * 100:.2f}%")
    
    print("\nSimulating Alpha-Beta Simple (depth=3, no ordering) vs Optimized (depth=4, ordering):")
    results_simple_vs_opt = defaultdict(int)
    for i in range(num_games):
        print(f"Simulation {i+1}/{num_games} (Simple vs Optimized)")
        result = simulate_game(lambda b: alpha_beta_ai_move(b, 3, False), lambda b: alpha_beta_ai_move(b, 4, True))
        results_simple_vs_opt[result] += 1
        result = simulate_game(lambda b: alpha_beta_ai_move(b, 4, True), lambda b: alpha_beta_ai_move(b, 3, False))
        results_simple_vs_opt['0-1' if result == '1-0' else '1-0' if result == '0-1' else result] += 1
    opt_wins = results_simple_vs_opt['0-1'] + results_simple_vs_opt['1-0']
    print(f"Optimized wins: {opt_wins / total * 100:.2f}%")
    print(f"Draws: {results_simple_vs_opt['1/2-1/2'] / total * 100:.2f}%")

def main():
    print("Starting chess game...")
    board = chess.Board()
    clock = pygame.time.Clock()
    last_move = None

    try:
        while not board.is_game_over():
            draw_board(board, last_move=last_move)
            
            if board.turn == chess.WHITE:
                print("Human's turn (White)")
                move = get_human_move(board)
                if move is None:
                    print("Game exited by user")
                    break
                if move in board.legal_moves:
                    print(f"Pushing human move: {str(move)}")
                    board.push(move)
                    last_move = move
                else:
                    print("Invalid move attempted")
            else:
                print("AI's turn (Black)")
                try:
                    move = alpha_beta_ai_move(board, depth=4, use_ordering=True)
                    if move and move in board.legal_moves:
                        print(f"Pushing AI move: {str(move)}")
                        board.push(move)
                        last_move = move
                    else:
                        print("AI returned invalid move")
                        break
                except Exception as e:
                    print(f"AI error: {e}")
                    break
            
            if board.is_check():
                print("Check!")
            if board.is_checkmate():
                print("Checkmate!")
            if board.is_stalemate():
                print("Stalemate!")
            if board.is_insufficient_material():
                print("Draw by insufficient material!")
            
            clock.tick(60)

        result = board.result()
        print("Game over! Result:", result)
        draw_board(board, last_move=last_move)
        time.sleep(3)
    
    except Exception as e:
        print(f"Game crashed: {e}")
    finally:
        print("Closing Pygame...")
        pygame.quit()

if __name__ == "__main__":
    main()