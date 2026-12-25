# Plays the puzzle through a made-up serial port, so it needs pygame and
# pyserial but no Pi, no controller and no window.
import importlib.util
import os
import pathlib
import serial

os.environ['SDL_VIDEODRIVER'] = os.environ['SDL_AUDIODRIVER'] = 'dummy'

# what the Pi sends while one button is held down
UP, DOWN, LEFT, SELECT = '00000010', '00000020', '00000040', '00000004'


class FakePort:
    def __init__(self, numbers):
        self.numbers = numbers

    @property
    def in_waiting(self):
        return len(self.numbers)

    def readline(self):
        return self.numbers.pop(0).encode()


def board_after(*presses):
    """Start on the solved board, with its gap at the bottom right, and play."""
    path = pathlib.Path(__file__).with_name('slidepuzzle-original.py')
    spec = importlib.util.spec_from_file_location('puzzle', path)
    puzzle = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(puzzle)

    board = puzzle.getStartingBoard()
    puzzle.generateNewPuzzle = lambda slides: (board, [])
    serial.Serial = lambda *args, **kwargs: FakePort([*presses, SELECT])
    try:
        puzzle.main()
    except SystemExit:  # Select quits
        return board


untouched = board_after()
assert board_after(DOWN) != untouched, 'the d-pad should slide a tile'
assert board_after(UP) == untouched, 'nothing below the gap to slide up'
assert board_after(LEFT) == untouched, 'nothing right of the gap to slide left'
assert board_after(DOWN, DOWN, DOWN, DOWN) == board_after(DOWN, DOWN, DOWN), 'the gap is at the top by then'
print('ok')
