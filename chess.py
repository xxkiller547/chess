#the cords format that this code will follow is (y,x) instead of (x,y) to make working with lists simple
#==============================================================================================================================================================
from typing import TypeAlias
#==============================================================================================================================================================
class Piece:
    def __init__(self,y_pos:int,x_pos:int,color,belonging_board:Game):
        self.y_pos = y_pos
        self.x_pos = x_pos
        self.color = color
        self.legal_moves = []
        self.belonging_board = belonging_board
        self.symbol = "P"

    def validate_square(self,square:tuple):
        target_y,target_x = square[0],square[1]

        #first: check if square is out of bound
        if target_y < 0 or target_x < 0 or  target_y >= len(self.belonging_board.board) or target_x >= len(self.belonging_board.board[0]):
            return "square is out of bound" 
        
        #second: check if square is occupied by another piece
        if self.color == "white":
            for piece in self.belonging_board.white_army:
                if piece.y_pos == target_y and piece.x_pos == target_x:
                    return "square occupied by a friendly piece"

            for piece in self.belonging_board.black_army:
                if piece.y_pos == target_y and piece.x_pos == target_x:
                    return "square occupied by an enemy piece"
        elif self.color == "black":
            for piece in self.belonging_board.black_army:
                if piece.y_pos == target_y and piece.x_pos == target_x:
                    return "square occupied by a friendly piece"

            for piece in self.belonging_board.white_army:
                if piece.y_pos == target_y and piece.x_pos == target_x:
                    return "square occupied by an enemy piece"
        return "Empty square"


    def move(self,square:tuple):
        self.belonging_board.board[self.y_pos][self.x_pos] = None
        self.belonging_board.board[square[0]][square[1]] = self.symbol
        self.y_pos = square[0]
        self.x_pos = square[1]

class Pawn(Piece):
    def __init__(self, y_pos:int, x_pos:int, color:str, belonging_board:Game):
        super().__init__(y_pos, x_pos, color, belonging_board)
        self.symbol = "♟" if self.color == "white" else "♙"
        self.belonging_board.board[self.y_pos][self.x_pos] = self.symbol


class Knight(Piece):
    def __init__(self, y_pos, x_pos, color, belonging_board):
        super().__init__(y_pos, x_pos, color, belonging_board)
        self.symbol = "♞" if self.color == "white" else "♘"
        self.belonging_board.board[self.y_pos][self.x_pos] = self.symbol

    def get_legal_moves(self):
        changes = [(2,1),(2,-1),(-2,1),(-2,-1),(1,2),(1,-2),(-1,2),(-1,-2)]
        self.legal_moves = []
        for change in changes:
            square = (self.y_pos + change[0],self.x_pos + change[1])
            validation_result = self.validate_square(square=square)
            if validation_result != "square occupied by a friendly piece" and validation_result != "square is out of bound":
                self.legal_moves.append(square)


class Bishop(Piece):
    def __init__(self, y_pos, x_pos, color, belonging_board):
        super().__init__(y_pos, x_pos, color, belonging_board)
        self.symbol = "♝" if self.color == "white" else "♗"
        self.belonging_board.board[self.y_pos][self.x_pos] = self.symbol


class Rook(Piece):
    def __init__(self, y_pos, x_pos, color, belonging_board):
        super().__init__(y_pos, x_pos, color, belonging_board)
        self.symbol = "♜" if self.color == "white" else "♖"
        self.belonging_board.board[self.y_pos][self.x_pos] = self.symbol


class Queen(Piece):
    def __init__(self, y_pos, x_pos, color, belonging_board):
        super().__init__(y_pos, x_pos, color, belonging_board)
        self.symbol = "♛" if self.color == "white" else "♕"
        self.belonging_board.board[self.y_pos][self.x_pos] = self.symbol


class King(Piece):
    def __init__(self, y_pos, x_pos, color, belonging_board):
        super().__init__(y_pos, x_pos, color, belonging_board)
        self.symbol = "♚" if self.color == "white" else "♔"
        self.belonging_board.board[self.y_pos][self.x_pos] = self.symbol


BACK_RANK = [Rook, Knight, Bishop, Queen, King, Bishop, Knight, Rook]
#==============================================================================================================================================================
vanilla_pieces: TypeAlias = Pawn | Knight | Bishop | Rook | Queen | King
class Game:
    def __init__(self):
        self.board: list[list[str | None]] = [[None, None, None, None, None, None, None, None] for _ in range(8)]
        self.white_army:list[vanilla_pieces] = []
        self.black_army:list[vanilla_pieces] = []

    def render_board(self):
        row_index = len(self.board)
        for row in self.board[::-1]: #to print the board from whites prespective and that white becomes on the first rows
            print(f" {row_index} ",end="")
            for square in row:
                if square is None:
                    print(" * ",end="")
                else:
                    print(f" {square} ",end="")
            print() # to break at every row
            row_index -= 1 

        for column_index in " abcdefgh":
            print(f" {column_index} ",end="")

    def translate_move(self,move):
        columns = "abcdefgh"
        starting_square = move[0:2]
        target_square = move[2:4]

        starting_y = int(starting_square[1]) - 1
        starting_x = columns.index(starting_square[0]) 

        target_y = int(target_square[1])-1 
        target_x = columns.index(target_square[0]) 

        return [(starting_y,starting_x),(target_y,target_x)]
    
    def set_default_board(self):
        rows = len(self.board)
        cols = len(self.board[0])

        # Reset grid and army lists before placing pieces
        self.board = [[None for _ in range(cols)] for _ in range(rows)]
        self.white_army = []
        self.black_army = []

        def spawn_piece(piece_cls, y: int, x: int, color: str):
            piece = piece_cls(y, x, color, self)
            if color == "white":
                self.white_army.append(piece)
            else:
                self.black_army.append(piece)

        # White starts at y=0 (back rank) and y=1 (pawns) so render_board() shows White at bottom
        for x, piece_cls in enumerate(BACK_RANK):
            spawn_piece(piece_cls, y=0, x=x, color="white")
        for x in range(cols):
            spawn_piece(Pawn, y=1, x=x, color="white")

        # Black starts at y=6 (pawns) and y=7 (back rank)
        for x in range(cols):
            spawn_piece(Pawn, y=6, x=x, color="black")
        for x, piece_cls in enumerate(BACK_RANK):
            spawn_piece(piece_cls, y=7, x=x, color="black")
        
#==============================================================================================================================================================
#TODO
# make the bishhop and rook classes
game = Game()