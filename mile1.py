import chess
import pygame
import random
import time

# Initialize Pygame
pygame.init()

# Screen settings
WIDTH = 640
HEIGHT = 640
SQUARE_SIZE = WIDTH // 8
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Chess: Human (White) vs Random AI (Black)")

# Colors
WHITE_SQUARE = (240, 217, 181)
BLACK_SQUARE = (181, 136, 99)
HIGHLIGHT = (247, 247, 105)  # Yellow highlight for selected piece
MOVE_HIGHLIGHT = (106, 168, 79)  # Green highlight for possible moves
LAST_MOVE_HIGHLIGHT = (200, 200, 0)  # Blue highlight for last move

# Font for displaying piece symbols if images not available
font = pygame.font.SysFont('Arial', 36)

def load_piece_images():
    pieces = ['pawn', 'knight', 'bishop', 'rook', 'queen', 'king']
    images = {}
    for color in ['white', 'black']:
        for piece in pieces:
            try:
                image = pygame.image.load(f"{color}-{piece}.png")
                image = pygame.transform.scale(image, (SQUARE_SIZE, SQUARE_SIZE))
                # Use 'n' for knight instead of 'k' to avoid conflict with king
                piece_prefix = 'n' if piece == 'knight' else piece[0]
                images[f"{color[0]}{piece_prefix}"] = image
            except FileNotFoundError:
                print(f"Image not found: {color}-{piece}.png")
                # Continue loading other images instead of returning None
    return images if images else None

piece_images = load_piece_images()

def draw_board(board, selected_square=None, possible_moves=None, last_move=None):
    # Draw chess board squares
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
            s.fill((*MOVE_HIGHLIGHT, 150))  # Semi-transparent green
            screen.blit(s, (col * SQUARE_SIZE, row * SQUARE_SIZE))
    
    # Draw pieces
    for square in chess.SQUARES:
        piece = board.piece_at(square)
        if piece:
            col = chess.square_file(square)
            row = 7 - chess.square_rank(square)
            if piece_images:
                # Use images if available
                color_prefix = 'w' if piece.color == chess.WHITE else 'b'
                # Use 'n' for knight instead of 'k'
                piece_symbol = 'n' if piece.piece_type == chess.KNIGHT else piece.symbol().lower()
                piece_key = f"{color_prefix}{piece_symbol}"
                if piece_key in piece_images:
                    screen.blit(piece_images[piece_key], (col * SQUARE_SIZE, row * SQUARE_SIZE))
                else:
                    # Fallback to text rendering if image is missing
                    text_color = (0, 0, 0) if piece.color == chess.WHITE else (255, 255, 255)
                    text = font.render(piece.symbol(), True, text_color)
                    screen.blit(text, (col * SQUARE_SIZE + SQUARE_SIZE//2 - text.get_width()//2, 
                                      row * SQUARE_SIZE + SQUARE_SIZE//2 - text.get_height()//2))
            else:
                # Fallback to text rendering
                text_color = (0, 0, 0) if piece.color == chess.WHITE else (255, 255, 255)
                text = font.render(piece.symbol(), True, text_color)
                screen.blit(text, (col * SQUARE_SIZE + SQUARE_SIZE//2 - text.get_width()//2, 
                                  row * SQUARE_SIZE + SQUARE_SIZE//2 - text.get_height()//2))
    
    pygame.display.flip()

def get_human_move(board):
    selected_square = None
    possible_moves = []
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return None
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                col = event.pos[0] // SQUARE_SIZE
                row = 7 - (event.pos[1] // SQUARE_SIZE)
                square = chess.square(col, row)
                
                if selected_square is None:
                    # Select a white piece
                    piece = board.piece_at(square)
                    if piece and piece.color == chess.WHITE:
                        selected_square = square
                        # Get all legal moves for this piece
                        possible_moves = [move for move in board.legal_moves if move.from_square == selected_square]
                else:
                    # Try to make a move
                    move = chess.Move(selected_square, square)
                    
                    # Handle pawn promotion (auto-promote to queen)
                    if (board.piece_at(selected_square).piece_type == chess.PAWN and 
                        chess.square_rank(square) in [0, 7]):
                        move = chess.Move(selected_square, square, promotion=chess.QUEEN)
                    
                    if move in board.legal_moves:
                        return move
                    else:
                        # Clicked on another white piece - select it instead
                        piece = board.piece_at(square)
                        if piece and piece.color == chess.WHITE:
                            selected_square = square
                            possible_moves = [move for move in board.legal_moves if move.from_square == selected_square]
                        else:
                            selected_square = None
                            possible_moves = []
                
                draw_board(board, selected_square, possible_moves)
        
        pygame.time.wait(100)  # Reduce CPU usage

def random_ai_move(board):
    legal_moves = list(board.legal_moves)
    if legal_moves:
        return random.choice(legal_moves)
    return None

def main():
    board = chess.Board()
    clock = pygame.time.Clock()
    last_move = None

    while not board.is_game_over():
        draw_board(board, last_move=last_move)
        
        if board.turn == chess.WHITE:
            # Human's turn (White)
            move = get_human_move(board)
            if move:
                board.push(move)
                last_move = move
        else:
            # AI's turn (Black) - random moves
            pygame.time.delay(500)  # Small delay so AI doesn't move instantly
            move = random_ai_move(board)
            if move:
                board.push(move)
                last_move = move
        
        # Display game status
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
    
    # Show final result for 3 seconds before closing
    draw_board(board, last_move=last_move)
    pygame.time.delay(3000)
    pygame.quit()

if __name__ == "__main__":
    main()