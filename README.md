# SNES_Game

I play a slide puzzle on my computer with a Super Nintendo controller, and a Raspberry Pi 4 sits in between. There's no operating system on the Pi. It boots straight into a small C program that reads the buttons and sends them down a serial cable.

https://github.com/user-attachments/assets/1f8f3bde-23d2-4cce-bcc6-2d6b0a7b9bc5

It's from CPSC 359 at the University of Calgary, fall 2024. In the video I slide a few tiles, reset the board, have it solved for me, deal a new one and quit, all from the controller. The row of 16 bits is the number the game reads from the Pi, with a 1 for the button I'm pressing. Dealing the new puzzle runs at four times the speed. [The whole recording](SNES_Game.mp4?raw=true) is 58 seconds long (a 14 MB download).

## How the Pi reads the buttons

The controller has three wires for this. Thirty times a second the Pi raises the latch wire for 12 microseconds, and the controller takes a snapshot of its buttons. Then the Pi pulses the clock wire 16 times and picks one button off the data wire each time the clock drops.

```
latch  _|~~~|______________________________
clock  ~~~~~~~|_|~|_|~|_|~|_|~|_|~|_|~|_|~~  (16 pulses)
data          B   Y   Sel Sta up  dn  lt  ...
```

After left come right, A, X, L and R, and the last four bits are always empty. A button that's held down reads as 0, so the code flips every bit. What comes out is a 16-bit number with a 1 for each button that's pressed. All of that is `get_SNES()` in `main.c`.

The code works the wires through the Pi's registers. `GPFSEL0` and `GPFSEL1` make GPIO 9 (latch) and GPIO 11 (clock) outputs and GPIO 10 (data) an input. Writing a 1 to a pin's bit in `GPSET0` raises that pin, the same bit in `GPCLR0` drops it, and `GPLEV0` is where the data wire gets read. The waits are timed with the Pi's microsecond counter.

When the number changes, the Pi sends it over serial as hex digits and the puzzle turns it into a move. The d-pad slides a tile into the gap, B puts the board back to how it was dealt, Start deals a new one, Y plays the solution and Select quits.

A quick tap gets lost if you press and let go while a tile is still sliding. The two arrive stuck together, and the game reads them as one number.

## Who wrote what

The puzzle is Al Sweigart's, from his book Making Games with Python & Pygame, and his licence line is still at the top of the file. My part of it is opening the serial port, reading the number and turning each button into a move. The file is called `slidepuzzle-original.py`, but it's the copy with my changes.

The Pi side is built on what the course gave us. The Makefile, linker script, start-up code, UART, timer and debugger files are the course's. `main.c` started as an example that reads the controller and prints the buttons, and I changed it to send them to the game.

## Running it

You need a Pi 4, the controller on those three pins and a USB serial adapter. `make sdcard` builds `kernel8.img` with an `aarch64-elf` GCC and copies it to the SD card. If you only have Ubuntu's cross compiler, `make INSTALL_DIRECTORY= PREFIX=aarch64-linux-gnu-` builds it.

On the computer, install `pygame` and `pyserial` with pip and run `python slidepuzzle-original.py`. It looks for the Pi on `/dev/ttyUSB1`.

You can check the computer's half without a Pi. `python test_controller.py` presses the d-pad through a fake serial port and prints `ok`.
