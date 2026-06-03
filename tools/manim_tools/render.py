import os, sys
import argparse

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("-e", "--enigma", nargs="+", help="Run only one enigma (folder name)")
    args = parser.parse_args()
    for e in args.enigma:
        os.system(f'{os.path.dirname(sys.executable)}/python -m manim -r 1024,1024 ../../public/enigmas/{e}/manim/scenes.py Image -o ../../../../../public/enigmas/{e}/image.png')