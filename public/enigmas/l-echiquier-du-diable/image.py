from manim import *
from pathlib import Path
import os, sys
import random
sys.path.append(str(Path("../../../code")))
from img_lib import characters, objects, img

class Img(img.Img_):
    def construct(self):
        self.init("#B28787")

        board_size = 8
        square_size = 1
        light_color = "#fceecd"
        dark_color = "#4e4c53"
        highlight_color = "#f9d342"
        num_pawns = 30
        pawn_positions = random.sample( [(col, row) for row in range(board_size) for col in range(board_size)], num_pawns)
        position_offset = board_size / 2 - 0.5

        chessboard = objects.ChessBoard(light_color, dark_color, square_size, self.stroke_width, (board_size, board_size))

        special_square_pos = random.choice(list(chessboard.positions_to_squares.keys()))
        special_square = chessboard.positions_to_squares[special_square_pos]
        highlight = SurroundingRectangle(special_square, color=highlight_color, buff=0.05, stroke_width=self.stroke_width + 4)

        pawns = VGroup()
        for position in pawn_positions:
            pawn = objects.Pawn(stroke_width=self.stroke_width).make()
            pawn.move_to(
                RIGHT * (position[0] - position_offset) * square_size +
                UP * (position[1] - position_offset) * square_size  # row 2 in chess notation
            )
            pawns.add(pawn)
        devil = characters.Devil(stroke_width=self.stroke_width).make().move_to((-2.3- position_offset, 3.5- position_offset,0))
        self.add(VGroup(chessboard.make(), pawns, highlight, devil).shift(1.55*RIGHT))

if __name__ == "__main__":
    os.system(f'{os.path.dirname(sys.executable)}/python -m manim -p -r 1024,1024 image.py -o {os.getcwd()}/image.png')
    os.system(f'rm -r {os.getcwd()}/media')