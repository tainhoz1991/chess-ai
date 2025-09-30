import chess.svg
from PIL import Image
import io
import cairosvg

PIECE_MAP = {
    "pawn": chess.PAWN,
    "knight": chess.KNIGHT,
    "bishop": chess.BISHOP,
    "rook": chess.ROOK,
    "queen": chess.QUEEN,
    "king": chess.KING
}


def show_board(board):
    # Generate SVG of the board
    svg_data = chess.svg.board(board=board)

    # Convert SVG to PNG in memory
    png_data = cairosvg.svg2png(bytestring=svg_data.encode('utf-8'))

    # Open with Pillow
    image = Image.open(io.BytesIO(png_data))
    image.show()  # Opens in default image viewer


def check_move(board, move, fen):
    """
       Check if a move (like 'pawn-b1-c2') is legal in given FEN.
    """
    print("Checking move...")

    # Reset board to provided FEN
    board.set_fen(fen)

    # Parse input
    unpacked_move = move.split("-")
    start_sq = chess.parse_square(unpacked_move[-2])
    end_sq = chess.parse_square(unpacked_move[-1])

    # Look up piece at start square
    piece = board.piece_at(start_sq)
    if not piece:
        message = f"No piece at {unpacked_move[-2]}"
        return False, message
    # if piece.piece_type != PIECE_MAP[piece_name.lower()]:
    #     message = f"Expected {piece_name} at {start}, found {piece.symbol()}"
    #     return False, message

        # Build UCI move
    uci_move = chess.Move(start_sq, end_sq)

    # Check if legal
    if uci_move in board.legal_moves:
        message = f"Legal move: {piece.symbol()} {unpacked_move[-2]}→{unpacked_move[-1]}"
        return True, message
    else:
        message = f"Illegal move: {piece.symbol()} {unpacked_move[-2]}→{unpacked_move[-1]}"
        return False, message


def check_beat(board, move, beat, fen):
    """
    Check if a given move can capture the beat piece.
    move: e.g. 'knight-b1-c3'
    beat: e.g. 'pawn-d8'
    """
    print("Checking beat...")
    message = ""
    # Reset to given FEN
    board.set_fen(fen)

    # Parse move
    piece_name, start, end = move.split("-")
    start_sq = chess.parse_square(start)
    end_sq = chess.parse_square(end)

    # Parse beat
    beat_name, beat_square = beat.split("-")
    beat_sq = chess.parse_square(beat_square)

    # Check the piece on start square
    piece = board.piece_at(start_sq)
    # if not piece:
    #     return f"No piece at {start}"
    # if piece.piece_type != PIECE_MAP[piece_name.lower()]:
    #     return f"Expected {piece_name} at {start}, found {piece.symbol()}"

    # Check target piece
    target_piece = board.piece_at(beat_sq)
    if not target_piece:
        message = f"No piece to capture at {beat_square}"
        return False, message
    if target_piece.piece_type != PIECE_MAP[beat_name.lower()]:
        message = f"Expected {beat_name} at {beat_square}, found {piece.symbol()}"
        return False, message

    # Build move
    candidate = chess.Move(start_sq, end_sq)

    # Validate if it's legal and if it captures beat
    if candidate in board.legal_moves and end_sq == beat_sq:
        message = f"Legal capture: {piece.symbol()} {start}x{beat_square}"
        return True, message
    else:
        message = f"Illegal capture: {piece.symbol()} {start}→{end} (cannot capture {beat_name} at {beat_square})"
        return False, message


def make_move(board, start: str, end: str):
    """
    Move a piece on the board.

    Args:
        piece_name (str): "pawn", "knight", "bishop", "rook", "queen", "king"
        start (str): starting square, e.g. "e2"
        end (str): destination square, e.g. "e4"
    """
    show_board(board)
    # Convert inputs
    start_sq = chess.parse_square(start)
    end_sq = chess.parse_square(end)

    # Create UCI move
    move = chess.Move(start_sq, end_sq)

    # Push the move
    board.push(move)
    # show_board(board)
    return board.fen()