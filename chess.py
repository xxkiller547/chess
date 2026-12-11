#the cords format that this code will follow is (y,x) instead of (x,y) to make working with lists simple
#==============================================================================================================================================================
from __future__ import annotations
from typing import TypeAlias
import copy
import os
from time import sleep
#==============================================================================================================================================================
def move(board: list, start: tuple, target: tuple):
    y1, x1 = start
    y2, x2 = target

    target_is_empty = board[y2][x2] is None
    moving_piece = board[y1][x1]

    for row in board:
        for piece in row:
            if isinstance(piece, Pawn):
                piece.can_be_enpassanted = False


    if isinstance(moving_piece, Pawn) and x1 != x2 and target_is_empty:
        board[y1][x2] = None
        
    
    board[y2][x2] = moving_piece
    board[y1][x1] = None

    moving_piece.y_pos, moving_piece.x_pos = y2, x2

    if isinstance(moving_piece,Pawn):
        if not moving_piece.has_moved and abs(y2-y1) == 2:
            moving_piece.has_moved ,moving_piece.can_be_enpassanted = True,True
        elif not moving_piece.has_moved:
            moving_piece.has_moved = True

    if isinstance(moving_piece, ( King, Rook)):
        moving_piece.has_moved = True

    if isinstance(moving_piece, King) and abs(x2 - x1) == 2:
        if x2 == 6:  # Kingside
            rook_start = (y2, 7)
            rook_target = (y2, 5)
        elif x2 == 2:  # Queenside
            rook_start = (y2, 0)
            rook_target = (y2, 3)
        else:
            return

        rook = board[rook_start[0]][rook_start[1]]
        board[rook_target[0]][rook_target[1]] = rook
        board[rook_start[0]][rook_start[1]] = None
        if rook is not None:
            rook.y_pos, rook.x_pos = rook_target
            rook.has_moved = True

#==============================================================================================================================================================

class Piece:
    def __init__(self,y_pos:int,x_pos:int,color,belonging_board:Game ):
        self.y_pos = y_pos
        self.x_pos = x_pos
        self.color = color
        self.legal_moves = []
        self.belonging_board = belonging_board
        self.symbol = "P"

    def validate_square(self,square:tuple):
        white_army = []
        black_army = []
        # we construct both army lists
        for row in self.belonging_board.board:
            for piece in row:
                if piece is None:
                    continue
                if piece.color == "white":
                    white_army.append(piece)
                else:
                    black_army.append(piece)

        target_y,target_x = square[0],square[1]

        #first: check if square is out of bound
        if target_y < 0 or target_x < 0 or  target_y >= len(self.belonging_board.board) or target_x >= len(self.belonging_board.board[0]):
            return "square is out of bound" 
        
        #second: check if square is occupied by another piece
        if self.color == "white":
            for piece in white_army:
                if piece.y_pos == target_y and piece.x_pos == target_x:
                    return "square occupied by a friendly piece"

            for piece in black_army:
                if piece.y_pos == target_y and piece.x_pos == target_x:
                    return "square occupied by an enemy piece"
        elif self.color == "black":
            for piece in black_army:
                if piece.y_pos == target_y and piece.x_pos == target_x:
                    return "square occupied by a friendly piece"

            for piece in white_army:
                if piece.y_pos == target_y and piece.x_pos == target_x:
                    return "square occupied by an enemy piece"
        return "Empty square"


class Pawn(Piece):
    def __init__(self, y_pos:int, x_pos:int, color:str, belonging_board:Game):
        super().__init__(y_pos, x_pos, color, belonging_board)
        self.symbol = "♟" if self.color == "white" else "♙"
        self.can_be_enpassanted = False
        self.has_moved = False

        self.legal_moves = []

    def get_legal_moves(self):
        self.legal_moves = []
        if self.color == "white":
            # detecting captures and enpassant
            directions = [(1,1),(1,-1)]
            for direction in directions:
                y_change = direction[0]
                x_change = direction[1]
                validation_result = self.validate_square((self.y_pos+y_change ,self.x_pos+x_change))
                if validation_result == 'square occupied by an enemy piece':
                    self.legal_moves.append((self.y_pos+y_change ,self.x_pos+x_change))
                elif (
                validation_result == "Empty square"
                and isinstance(self.belonging_board.board[self.y_pos][self.x_pos + x_change], Pawn)
                and self.belonging_board.board[self.y_pos][self.x_pos + x_change].can_be_enpassanted
                ):
                    self.legal_moves.append((self.y_pos + y_change, self.x_pos + x_change))

            

            # detecting normal moves
            y_change = 1
            x_change = 0 # not needed but will do it anyway

            validation_result = self.validate_square((self.y_pos+y_change ,self.x_pos+x_change))
            if validation_result not in ['square is out of bound', 'square occupied by a friendly piece', 'square occupied by an enemy piece']:
                self.legal_moves.append((self.y_pos+y_change ,self.x_pos+x_change))
            else:
                return # for not to jump over pieces

            if not self.has_moved:
                y_change = 2
                validation_result = self.validate_square((self.y_pos+y_change ,self.x_pos+x_change))
                if validation_result not in ['square is out of bound', 'square occupied by a friendly piece', 'square occupied by an enemy piece']:
                    self.legal_moves.append((self.y_pos+y_change ,self.x_pos+x_change))


        if self.color == "black":
                    # detecting captures
                    directions = [(-1,1),(-1,-1)]
                    for direction in directions:
                        y_change = direction[0]
                        x_change = direction[1]
                        validation_result = self.validate_square((self.y_pos+y_change ,self.x_pos+x_change))
                        if validation_result == 'square occupied by an enemy piece':
                            self.legal_moves.append((self.y_pos+y_change ,self.x_pos+x_change))
                        elif (
                            validation_result == "Empty square"
                            and isinstance(self.belonging_board.board[self.y_pos][self.x_pos + x_change], Pawn)
                            and self.belonging_board.board[self.y_pos][self.x_pos + x_change].can_be_enpassanted
                        ):
                            self.legal_moves.append((self.y_pos + y_change, self.x_pos + x_change))

                
                    # detecting normal moves
                    y_change = -1
                    x_change = 0 # not needed but will do it anyway
        
                    validation_result = self.validate_square((self.y_pos+y_change ,self.x_pos+x_change))
                    if validation_result not in ['square is out of bound', 'square occupied by a friendly piece', 'square occupied by an enemy piece']:
                        self.legal_moves.append((self.y_pos+y_change ,self.x_pos+x_change))
                    else:
                        return # for not to jump over pieces
        
                    if not self.has_moved:
                        y_change = -2
                        validation_result = self.validate_square((self.y_pos+y_change ,self.x_pos+x_change))
                        if validation_result not in ['square is out of bound', 'square occupied by a friendly piece', 'square occupied by an enemy piece']:
                            self.legal_moves.append((self.y_pos+y_change ,self.x_pos+x_change))

    # will implement enpassant later

class Knight(Piece):
    def __init__(self, y_pos, x_pos, color, belonging_board):
        super().__init__(y_pos, x_pos, color, belonging_board)
        self.symbol = "♞" if self.color == "white" else "♘"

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

    def get_legal_moves(self):
        self.legal_moves = []
        directions = [(1,1),(1,-1),(-1,1),(-1,-1)]
        for direction in directions:
            y_change = direction[0]
            x_change = direction[1]
            square = [self.y_pos + y_change,self.x_pos+ x_change]
            while True:
                validation_result = self.validate_square(square=tuple(square))
                if validation_result in ["square is out of bound","square occupied by a friendly piece"]:
                    break

                if validation_result == "square occupied by an enemy piece":
                    self.legal_moves.append(tuple(square))
                    break

                self.legal_moves.append(tuple(square))
                square[0] += y_change
                square[1] += x_change

class Rook(Piece):
    def __init__(self, y_pos, x_pos, color, belonging_board):
        super().__init__(y_pos, x_pos, color, belonging_board)
        self.has_moved = False
        self.symbol = "♜" if self.color == "white" else "♖"
        self.has_moved = False

    def get_legal_moves(self):
            self.legal_moves = []
            directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]
            for direction in directions:
                y_change = direction[0]
                x_change = direction[1]
                square = [self.y_pos + y_change,self.x_pos+ x_change]
                while True:
                    validation_result = self.validate_square(square=tuple(square))
                    if validation_result in ["square is out of bound","square occupied by a friendly piece"]:
                        break
    
                    if validation_result == "square occupied by an enemy piece":
                        self.legal_moves.append(tuple(square))
                        break
    
                    self.legal_moves.append(tuple(square))
                    square[0] += y_change
                    square[1] += x_change

class Queen(Piece):
    def __init__(self, y_pos, x_pos, color, belonging_board):
        super().__init__(y_pos, x_pos, color, belonging_board)
        self.symbol = "♛" if self.color == "white" else "♕"

    def get_legal_moves(self):
            self.legal_moves = []
            directions = [(1,1),(1,-1),(-1,1),(-1,-1),(1, 0),(-1, 0),(0, 1),(0, -1)]
            for direction in directions:
                y_change = direction[0]
                x_change = direction[1]
                square = [self.y_pos + y_change,self.x_pos+ x_change]
                while True:
                    validation_result = self.validate_square(square=tuple(square))
                    if validation_result in ["square is out of bound","square occupied by a friendly piece"]:
                        break
    
                    if validation_result == "square occupied by an enemy piece":
                        self.legal_moves.append(tuple(square))
                        break
    
                    self.legal_moves.append(tuple(square))
                    square[0] += y_change
                    square[1] += x_change

class King(Piece):
    def __init__(self, y_pos, x_pos, color, belonging_board):
        super().__init__(y_pos, x_pos, color, belonging_board)
        self.symbol = "♚" if self.color == "white" else "♔"
        self.has_moved = False
        

    def get_legal_moves(self):
        self.legal_moves = []
        square_changes = [(0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)]

        for square_change in square_changes:
            y_change = square_change[0]
            x_change = square_change[1]
            validation_result = self.validate_square((self.y_pos+y_change,self.x_pos+x_change))

            if validation_result in ['square is out of bound','square occupied by a friendly piece']:
                continue

            self.legal_moves.append((self.y_pos+y_change,self.x_pos+x_change))

        if not self.has_moved:
            home_y = 0 if self.color == "white" else 7
            board = self.belonging_board.board

            # Kingside: 
            kingside_rook = board[home_y][7]
            if (
                isinstance(kingside_rook, Rook)
                and kingside_rook.color == self.color
                and not kingside_rook.has_moved
                and board[home_y][5] is None
                and board[home_y][6] is None
            ):
                self.legal_moves.append((home_y, 6))

            # Queenside:
            queenside_rook = board[home_y][0]
            if (
                isinstance(queenside_rook, Rook)
                and queenside_rook.color == self.color
                and not queenside_rook.has_moved
                and board[home_y][1] is None
                and board[home_y][2] is None
                and board[home_y][3] is None
            ):
                self.legal_moves.append((home_y, 2))


#==============================================================================================================================================================

pieces: TypeAlias = Pawn | Knight | Bishop | Rook | Queen | King
piece_classes: TypeAlias = type[Pawn] | type[Knight] | type[Bishop] | type[Rook] | type[Queen] | type[King]
BACK_RANK: list[piece_classes] = [Rook, Knight, Bishop, Queen, King, Bishop, Knight, Rook]
class Game:
    def __init__(self):
        self.board: list[list[pieces | None]] = [[None, None, None, None, None, None, None, None] for _ in range(8)]
        self.turn = "white"

    def render_board(self):
        row_index = len(self.board)
        for row in self.board[::-1]: #to print the board from whites prespective and that white becomes on the first rows
            print(f" {row_index} ",end="")
            for square in row:
                if square is None:
                    print(" * ",end="")
                else:
                    print(f" {square.symbol} ",end="")
            print() # to break at every row
            row_index -= 1 

        for column_index in " abcdefgh":
            print(f" {column_index} ",end="")

    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')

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
        self.board: list[list[pieces | None]] = [[None, None, None, None, None, None, None, None] for _ in range(8)]
        for x,piece in enumerate(BACK_RANK):
            self.board[0][x] = piece(y_pos=0, x_pos=x, color="white", belonging_board=self)
            self.board[1][x] =Pawn(y_pos=1,x_pos=x,color="white",belonging_board=self)

            self.board[7][x] = piece(y_pos=7, x_pos=x, color="black", belonging_board=self)
            self.board[6][x] =Pawn(y_pos=6,x_pos=x,color="black",belonging_board=self)


    def check_for_checkmate_and_stalemate(self):
        # first we make a copy
        persoudo_board = copy.deepcopy(self)
        for row in persoudo_board.board:
            for square in row:
                if square is not None:
                    square.belonging_board = persoudo_board
        #second we find the two kings
        for row in persoudo_board.board:
            for square in row:
                if isinstance(square,King):
                    if square.color == "white":
                        white_king_pos = (square.y_pos,square.x_pos)
                    else:
                        black_king_pos = (square.y_pos,square.x_pos)
        #third we get all the legal moves
        white_moves = {}
        black_moves = {}
        for row in persoudo_board.board:
            for square in row:
                if square is not None:
                    square.get_legal_moves()
                    if square.color == "white":
                        white_moves[(square.y_pos,square.x_pos)] = square.legal_moves
                    if square.color == "black":
                        black_moves[(square.y_pos,square.x_pos)] = square.legal_moves
        # fourth we check if either kings is in check
        black_total_moves = [square for piece_moves in black_moves.values() for square in piece_moves]
        white_total_moves = [square for piece_moves in white_moves.values() for square in piece_moves]
           
        if white_king_pos in black_total_moves:
            for piece_pos,legal_moves in white_moves.items():

                for legal_move in legal_moves:
                    black_total_moves = []
                    moved_persoudo_board = copy.deepcopy(persoudo_board)

                    for row in moved_persoudo_board.board:
                        for square in row:
                            if square is not None:
                                square.belonging_board = moved_persoudo_board

                    move(board=moved_persoudo_board.board,start=piece_pos,target=legal_move)
                    # get all the moves of black per the move of the current white piece
                    for row in moved_persoudo_board.board:
                        for square in row:
                            if isinstance(square,King) and square.color == "white":
                                white_king_pos = (square.y_pos,square.x_pos) # we need to get the new white king position every time
                        
                            elif square is not None and square.color == "black":
                                square.get_legal_moves()
                                black_total_moves.extend(square.legal_moves)
                    # check if whites king is still in check
                    if white_king_pos not in black_total_moves:
                        return "white king can be saved"
                        
            return "white king cannot be saved"

        elif black_king_pos in white_total_moves:
            for piece_pos,legal_moves in black_moves.items():

                for legal_move in legal_moves:
                    white_total_moves = []
                    moved_persoudo_board = copy.deepcopy(persoudo_board)

                    for row in moved_persoudo_board.board:
                        for square in row:
                            if square is not None:
                                square.belonging_board = moved_persoudo_board
 
                    move(board=moved_persoudo_board.board,start=piece_pos,target=legal_move)
                    # get all the moves of white per the move of the current black piece
                    for row in moved_persoudo_board.board:
                        for square in row:
                            if isinstance(square,King) and square.color == "black":
                                black_king_pos = (square.y_pos,square.x_pos) # we need to get the new white king position every time
                        
                            elif square is not None and square.color == "white":
                                square.get_legal_moves()
                                white_total_moves.extend(square.legal_moves)
                    # check if whites king is still in check
                    if black_king_pos not in white_total_moves:
                        return "black king can be saved"
                        
            return "black king cannot be saved"
        #stalemate
        else:
            persoudo_board = copy.deepcopy(self)
            for row in persoudo_board.board:
                for square in row:
                    if square is not None:
                        square.belonging_board = persoudo_board
            our_legal_moves = {}
            for row in persoudo_board.board:
                for square in row:
                    if square is not None and square.color == self.turn:
                        square.get_legal_moves()
                        our_legal_moves[(square.y_pos,square.x_pos)] = square.legal_moves
        
            for piece_pos,legal_moves in our_legal_moves.items():
                for legal_move in legal_moves:
                    opponent_moves = []

                    new_persoudo_board = copy.deepcopy(persoudo_board)
                    for row in new_persoudo_board.board:
                        for square in row:
                            if square is not None:
                                square.belonging_board = new_persoudo_board

                    move(board=new_persoudo_board.board,start=piece_pos,target=legal_move)

                    for row in new_persoudo_board.board:
                        for square in row:
                            if isinstance(square,King) and square.color == self.turn:
                                our_king_position = (square.y_pos,square.x_pos)

                            elif square is not None and square.color != self.turn:
                                square.get_legal_moves()
                                opponent_moves.extend(square.legal_moves)

                    if our_king_position not in opponent_moves:
                        return "no stalemate"

            return "stalemate"

    def check_for_promation(self):
        whites_back_rank = self.board[0]
        blacks_back_rank = self.board[-1]
        for square in whites_back_rank:
            if isinstance(square,Pawn) and square.color == "black":
                future_queen_position = (square.y_pos,square.x_pos)
                self.board[future_queen_position[0]][future_queen_position[1]] = Queen(y_pos=future_queen_position[0],x_pos=future_queen_position[1],color="black",belonging_board=self)

        for square in blacks_back_rank:
            if isinstance(square,Pawn) and square.color == "white":
                future_queen_position = (square.y_pos,square.x_pos)
                self.board[future_queen_position[0]][future_queen_position[1]] = Queen(y_pos=future_queen_position[0],x_pos=future_queen_position[1],color="white",belonging_board=self)

      
    def Main(self):
        self.set_default_board()

        while True:
            self.clear_screen()
            self.render_board()
            print()

            status = self.check_for_checkmate_and_stalemate()

            if status == "white king cannot be saved":
                print("Checkmate! Black wins.")
                break
            elif status == "black king cannot be saved":
                print("Checkmate! White wins.")
                break
            elif status == "stalemate":
                print("Draw!")
                break
            elif status == "white king can be saved":
                print("White king is in check!")
            elif status == "black king can be saved":
                print("Black king is in check!")
        

            
            #to make sure that the move is valid
            while True:
                raw_move = input(f"\n{self.turn.capitalize()}'s move: ").strip().lower()
                try:
                    if raw_move == "quit":
                        break
                    start, target = self.translate_move(raw_move)
                    break
                except (ValueError, IndexError) :
                    self.clear_screen()
                    self.render_board()
                    print("invalid move!")

            if raw_move == "quit":
                print("Game ended.")
                break
        
            piece = self.board[start[0]][start[1]]

            if piece is None or piece.color != self.turn:
                print("Invalid start square: no friendly piece there.")
                sleep(1.0)
                continue

            piece.get_legal_moves()
            if target not in piece.legal_moves:
                print("Illegal move for that piece.")
                sleep(1.0)
                continue
            #create a copy of the board to make sure the we dont put our own king in check
            persudo_board = copy.deepcopy(self)
            for row in persudo_board.board:
                for square in row:
                    if square is not None:
                        square.belonging_board = persudo_board

            move(board=persudo_board.board,start=start,target=target)

            opponent_legal_moves = []
            for row in persudo_board.board:
                for square in row:
                    if isinstance(square,King) and square.color == self.turn:
                        our_king_pos = (square.y_pos,square.x_pos)
                    
                    elif square is not None and square.color != self.turn:
                        square.get_legal_moves()
                        opponent_legal_moves.extend(square.legal_moves)

            if our_king_pos in opponent_legal_moves:
                print("that move leaves your king in check!")
                sleep(1.0)
                continue
            
            move(board=self.board, start=start, target=target)
            self.turn = "black" if self.turn == "white" else "white"
            self.check_for_promation()

        
#==============================================================================================================================================================
#TODO
# start on the mainloop
game = Game()
game.Main()