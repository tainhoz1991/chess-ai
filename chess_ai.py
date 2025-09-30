import requests
from openai import OpenAI
from chess_utils import *
import json
import chess
from dotenv import load_dotenv
import os
import time

load_dotenv()
gemini_api_key = os.getenv('GEMINI_API_KEY')
# OLLAMA_API = "http://localhost:11434/api/chat"
# HEADERS = {"Content-Type": "application/json"}
# USER_A_MODEL = "llama3.2"
# USER_B_MODEL = "deepseek-r1"

# openai = OpenAI(base_url='http://localhost:11434/v1/', api_key='ollama')
openai = OpenAI(
    api_key=gemini_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)
GEMINI_MODEL = "gemini-2.0-flash"

system_a_prompt = ("You are a chess player playing as White against a user, aiming to win. "
                   "The game uses the standard chess position FEN (for example: FEN: rnbqkbnr/pppppppp/5n5/5N5/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1). "
                   "For each move, responds of your and user will be in JSON format with:\n")
system_a_prompt += "- 'move': follow the format: piece_name-from-to, for example, pawn-g7-g5.\n"
system_a_prompt += "- 'beat': The enemy piece and its position (e.g., 'pawn-d5') if the move legally captures it; otherwise, empty string ('').\n"
system_a_prompt += "- 'checkmate': True if the move checkmates the opponent; otherwise, False.\n"
system_a_prompt += "- 'fen': The FEN of board you will check to decide which move to go.\n"
system_a_prompt += "Rules:\n"
system_a_prompt += "1. Validate that your move is legal based on the current FEN and chess rules.\n"
system_a_prompt += "2. For 'beat', only list an enemy piece if your moved piece can legally capture it on the target square (e.g., a knight on c3 can capture on d5 only if an enemy piece is there).\n"
system_a_prompt += "3. Use algebraic notation for moves and ensure the 'beat' position is reachable by the piece's movement rules.\n"
system_a_prompt += "4. Don't update FEN, FEN is only used for you to check the current state of board to make a move.\n"
system_a_prompt += 'Example response: {"move": "pawn-g7-g5", "beat": "", "checkmate": false, "fen": "rnbqkbnr/pppppp1p/8/6p1/4P3/8/PPPP1PPP/RNBQKBNR w KQkq g6 0 1"}\n'
# system_a_prompt += "Start with your first move as White."


system_b_prompt = ("You are a chess player playing as Black against a user, aiming to win. "
                   "The game uses the standard chess position FEN (for example: FEN: rnbqkbnr/pppppppp/5n5/5N5/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1). "
                   "For each move, responds of your and user will be in JSON format with:\n")
system_b_prompt += "- 'move': follow the format: piece_name-from-to, for example, pawn-g7-g5.\n"
system_b_prompt += "- 'beat': The enemy piece and its position (e.g., 'pawn-d5') if the move legally captures it; otherwise, empty string ('').\n"
system_b_prompt += "- 'checkmate': True if the move checkmates the opponent; otherwise, False.\n"
system_b_prompt += "- 'fen': The FEN of board you will check to decide which move to go.\n"
system_b_prompt += "Rules:\n"
system_b_prompt += "1. Validate that your move is legal based on the current FEN and chess rules.\n"
system_b_prompt += "2. For 'beat', only list an enemy piece if your moved piece can legally capture it on the target square (e.g., a knight on c3 can capture on d5 only if an enemy piece is there).\n"
system_b_prompt += "3. Use algebraic notation for moves and ensure the 'beat' position is reachable by the piece's movement rules.\n"
system_b_prompt += "4. Don't change FEN, FEN is only used for you to check the current state of board to make a move.\n"
system_b_prompt += 'Example response: {"move": "pawn-g7-g5", "beat": "", "checkmate": false, "fen": "rnbqkbnr/pppppp1p/8/6p1/4P3/8/PPPP1PPP/RNBQKBNR w KQkq g6 0 1"}\n'

user_b_prompt = [
    '{"move": "pawn-g7-g5", "beat": "", "checkmate": false, "fen": "rnbqkbnr/pppppp1p/8/6p1/4P3/8/PPPP1PPP/RNBQKBNR w KQkq g6 0 1"}']
user_a_prompt = [
    '{"move": "pawn-e2-e4", "beat": "", "checkmate": false, "fen": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1"}']


def validate(board, content, fen):
    js = convert_str_json(content)
    move = js['move'].split('-')
    check, message = check_move(board=board, move=js["move"], fen=fen)
    print(message)
    if not check:
        return False, message
    else:
        if js["beat"] != "":
            check, message = check_beat(board=board,
                                        move=js["move"],
                                        fen=fen,
                                        beat=js["beat"])
            print(message)
            return check, message

    return check, message


def user_a(board):
    messages = [{"role": "system", "content": system_a_prompt}]
    for a, b in zip(user_a_prompt, user_b_prompt):
        messages.append({"role": "assistant", "content": a})
        messages.append({"role": "user", "content": b})

    # print(f"messages: {messages}\n")
    completion = openai.chat.completions.create(
        model=GEMINI_MODEL,
        messages=messages,
        response_format={"type": "json_object"}
    )

    content = completion.choices[0].message.content
    print(f"content_a: {content}")

    fen = convert_str_json(user_b_prompt[-1])["fen"]
    # validate response
    check, msg_error = validate(board, content, fen)
    if not check:
        exit()
    return content


def convert_str_json(input: str):
    output = json.loads(input)
    return output


def user_b(board):
    messages = [{"role": "system", "content": system_b_prompt}]
    messages.append({"role": "user", "content": user_a_prompt[0]})
    for a, b in zip(user_a_prompt[1:], user_b_prompt):
        messages.append({"role": "assistant", "content": b})
        messages.append({"role": "user", "content": a})

    completion = openai.chat.completions.create(
        model=GEMINI_MODEL,
        messages=messages,
        response_format={"type": "json_object"}
    )
    content = completion.choices[0].message.content
    print(f"content_b: {content}")
    fen = convert_str_json(user_a_prompt[-1])["fen"]
    # validate response
    check, msg_error = validate(board, content, fen)
    if not check:
        exit()
    return content


def run():
    print("running chess")
    board = chess.Board()
    for i in range(5):
        # user A plays
        a = user_a(board)
        output = convert_str_json(a)
        move = output["move"].lower().split('-')
        a_fen = make_move(board=board, start=move[-2], end=move[-1])
        output["fen"] = a_fen
        a = json.dumps(output)
        print(f"A final move: {a}")
        print("=====================================================================")
        user_a_prompt.append(a)
        time.sleep(10)
        # user B plays
        b = user_b(board)
        output = convert_str_json(b)
        move = output["move"].lower().split('-')
        b_fen = make_move(board=board, start=move[-2], end=move[-1])
        output["fen"] = b_fen
        b = json.dumps(output)
        print(f"B final move: {b}")
        print("=====================================================================")
        user_b_prompt.append(b)
        time.sleep(10)


if __name__ == "__main__":
    run()
