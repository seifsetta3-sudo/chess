import streamlit as st
import chess
import chess.svg
import random
import math
from streamlit.components.v1 import html

# =======================
# Chess AI
# =======================
class ChessAI:
    def __init__(self, depth=2):
        self.depth = depth
        self.piece_values = {
            chess.PAWN: 10,
            chess.KNIGHT: 30,
            chess.BISHOP: 30,
            chess.ROOK: 50,
            chess.QUEEN: 90,
            chess.KING: 900,
        }

    def evaluate_board(self, board):
        if board.is_checkmate():
            return -1000 if board.turn == chess.WHITE else 1000
        if board.is_stalemate() or board.is_insufficient_material():
            return 0

        score = 0
        for piece_type, value in self.piece_values.items():
            score += len(board.pieces(piece_type, chess.WHITE)) * value
            score -= len(board.pieces(piece_type, chess.BLACK)) * value
        return score

    def minimax(self, board, depth, alpha, beta, maximizing_player):
        if depth == 0 or board.is_game_over():
            return self.evaluate_board(board), None

        best_move = None

        if maximizing_player:  # WHITE
            max_eval = -math.inf
            for move in board.legal_moves:
                board.push(move)
                eval_score, _ = self.minimax(board, depth - 1, alpha, beta, False)
                board.pop()
                if eval_score > max_eval:
                    max_eval = eval_score
                    best_move = move
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break
            return max_eval, best_move

        else:  # BLACK
            min_eval = math.inf
            for move in board.legal_moves:
                board.push(move)
                eval_score, _ = self.minimax(board, depth - 1, alpha, beta, True)
                board.pop()
                if eval_score < min_eval:
                    min_eval = eval_score
                    best_move = move
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break
            return min_eval, best_move

    def get_best_move(self, board):
        _, move = self.minimax(board, self.depth, -math.inf, math.inf, board.turn == chess.BLACK)
        return move if move else random.choice(list(board.legal_moves))


# =======================
# Streamlit App
# =======================
st.title("♟️ Chess AI with Minimax & Alpha-Beta")

if "board" not in st.session_state:
    st.session_state.board = chess.Board()

board = st.session_state.board
ai = ChessAI(depth=2)

# Display board
st.write("### Chess Board")
svg_board = chess.svg.board(board=board, size=400)
html(svg_board, height=420)

# Player move input
if not board.is_game_over() and board.turn == chess.WHITE:
    user_move = st.text_input("Enter your move (UCI format, e.g., e2e4):")
    if st.button("Make Move"):
        try:
            move = chess.Move.from_uci(user_move.strip())
            if move in board.legal_moves:
                board.push(move)
            else:
                st.warning("Illegal move!")
        except:
            st.warning("Invalid move format!")

# AI move
if not board.is_game_over() and board.turn == chess.BLACK:
    st.write("AI is thinking...")
    ai_move = ai.get_best_move(board)
    board.push(ai_move)
    st.write(f"AI plays: {ai_move}")

# Game over
if board.is_game_over():
    result = board.result()
    st.write("### Game Over")
    st.write("Result:", result)
