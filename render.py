import pygame
import chess
import sys

# Initialize Pygame
pygame.init()

# Constants
WIDTH = HEIGHT = 640
DIMENSION = 8
SQ_SIZE = HEIGHT // DIMENSION
MAX_FPS = 15

# Colors
WHITE = (238, 238, 210)
GRAY = (118, 150, 86)
HIGHLIGHT = (186, 202, 43)
SELECT = (246, 246, 105)


class ChessGame:
    def __init__(self, screen):
        self.screen = screen
        self.board = chess.Board()
        self.selected_square = None
        self.game_over = False

    def load_fen(self, fen):
        """Load a chess position from FEN code"""
        self.board = chess.Board(fen)
        self.selected_square = None
        self.game_over = False

    def create_piece_surface(self, piece_symbol, size):
        """Create a simple visual representation of a chess piece"""
        surface = pygame.Surface((size, size), pygame.SRCALPHA)

        color = (255, 255, 255) if piece_symbol.isupper() else (0, 0, 0)
        outline = (0, 0, 0) if piece_symbol.isupper() else (255, 255, 255)

        piece_map = {
            'P': '♙', 'p': '♟',
            'R': '♖', 'r': '♜',
            'N': '♘', 'n': '♞',
            'B': '♗', 'b': '♝',
            'Q': '♕', 'q': '♛',
            'K': '♔', 'k': '♚'
        }

        font = pygame.font.Font(None, size)
        text = font.render(piece_map[piece_symbol], True, color)
        text_rect = text.get_rect(center=(size // 2, size // 2))

        outline_text = font.render(piece_map[piece_symbol], True, outline)
        for dx, dy in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
            surface.blit(outline_text, (text_rect.x + dx, text_rect.y + dy))

        surface.blit(text, text_rect)
        return surface

    def draw_board(self):
        """Draw the chess board"""
        colors = [WHITE, GRAY]
        for row in range(DIMENSION):
            for col in range(DIMENSION):
                color = colors[(row + col) % 2]
                pygame.draw.rect(self.screen, color,
                                 pygame.Rect(col * SQ_SIZE, row * SQ_SIZE, SQ_SIZE, SQ_SIZE))

    def draw_pieces(self):
        """Draw pieces on the board"""
        for square in chess.SQUARES:
            piece = self.board.piece_at(square)
            if piece:
                row = 7 - (square // 8)
                col = square % 8
                piece_surface = self.create_piece_surface(piece.symbol(), SQ_SIZE - 10)
                self.screen.blit(piece_surface,
                                 pygame.Rect(col * SQ_SIZE + 5, row * SQ_SIZE + 5, SQ_SIZE, SQ_SIZE))

    def draw_highlights(self):
        """Highlight selected square and legal moves"""
        if self.selected_square is not None:
            row = 7 - (self.selected_square // 8)
            col = self.selected_square % 8
            s = pygame.Surface((SQ_SIZE, SQ_SIZE))
            s.set_alpha(100)
            s.fill(SELECT)
            self.screen.blit(s, (col * SQ_SIZE, row * SQ_SIZE))

            for move in self.board.legal_moves:
                if move.from_square == self.selected_square:
                    to_row = 7 - (move.to_square // 8)
                    to_col = move.to_square % 8
                    s = pygame.Surface((SQ_SIZE, SQ_SIZE))
                    s.set_alpha(100)
                    s.fill(HIGHLIGHT)
                    self.screen.blit(s, (to_col * SQ_SIZE, to_row * SQ_SIZE))

    def draw_text(self, text, position, size=36, color=(255, 0, 0)):
        """Draw text on screen"""
        font = pygame.font.Font(None, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect(center=position)
        self.screen.blit(text_surface, text_rect)

    def draw(self):
        """Draw the complete game state"""
        self.draw_board()
        self.draw_highlights()
        self.draw_pieces()

        if self.game_over:
            if self.board.is_checkmate():
                winner = "White" if not self.board.turn else "Black"
                self.draw_text(f"Checkmate! {winner} Wins!", (WIDTH // 2, HEIGHT // 2))
            elif self.board.is_stalemate():
                self.draw_text("Stalemate!", (WIDTH // 2, HEIGHT // 2))

    def get_square_from_mouse(self, pos):
        """Convert mouse position to chess square"""
        col = pos[0] // SQ_SIZE
        row = pos[1] // SQ_SIZE
        return chess.square(col, 7 - row)

    def handle_click(self, pos):
        """Handle mouse click on the board"""
        if self.game_over:
            return

        square = self.get_square_from_mouse(pos)

        if self.selected_square is None:
            piece = self.board.piece_at(square)
            if piece and ((self.board.turn and piece.color) or
                          (not self.board.turn and not piece.color)):
                self.selected_square = square
        else:
            move = chess.Move(self.selected_square, square)

            piece = self.board.piece_at(self.selected_square)
            if piece and piece.piece_type == chess.PAWN:
                if (piece.color and square >= 56) or (not piece.color and square <= 7):
                    move = chess.Move(self.selected_square, square, promotion=chess.QUEEN)

            if move in self.board.legal_moves:
                self.board.push(move)
                print(f"Move: {move.uci()}")
                print(f"FEN: {self.board.fen()}")
                self.selected_square = None

                if self.board.is_checkmate():
                    self.game_over = True
                    winner = "White" if not self.board.turn else "Black"
                    print(f"Checkmate! {winner} wins!")
                elif self.board.is_stalemate():
                    self.game_over = True
                    print("Stalemate!")
                elif self.board.is_check():
                    print("Check!")
            else:
                self.selected_square = None

    def undo_move(self):
        """Undo the last move"""
        if len(self.board.move_stack) > 0:
            self.board.pop()
            self.selected_square = None
            self.game_over = False
            print("Move undone!")

    def reset(self):
        """Reset to starting position"""
        self.load_fen("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1")
        print("Game reset!")


def main():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption('Chess Game - FEN Loader')
    clock = pygame.time.Clock()

    game = ChessGame(screen)

    # Load initial position
    game.load_fen("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1")

    print("\n=== Chess Game with FEN Loader ===")
    print("Commands:")
    print("  Click: Select and move pieces")
    print("  R: Reset to starting position")
    print("  U: Undo last move")
    print("  1: Load Scholar's Mate position")
    print("  2: Load mid-game position")
    print("  3: Load endgame position")
    print("  ESC: Quit")
    print("\nYou can call game.load_fen('your_fen_here') anytime to load a position!\n")

    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                location = pygame.mouse.get_pos()
                game.handle_click(location)

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    game.reset()
                elif event.key == pygame.K_u:
                    game.undo_move()
                # Example: Load different positions with number keys
                elif event.key == pygame.K_1:
                    game.load_fen("r1bqkb1r/pppp1Qpp/2n2n2/4p3/2B1P3/8/PPPP1PPP/RNB1K1NR b KQkq - 0 4")
                elif event.key == pygame.K_2:
                    game.load_fen("r1bqk2r/pppp1ppp/2n2n2/2b1p3/2B1P3/3P1N2/PPP2PPP/RNBQK2R w KQkq - 4 5")
                elif event.key == pygame.K_3:
                    game.load_fen("8/5k2/3p4/1p1Pp2p/pP2Pp1P/P4P1K/8/8 b - - 99 50")

        game.draw()
        pygame.display.flip()
        clock.tick(MAX_FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()