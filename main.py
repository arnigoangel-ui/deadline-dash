"""
main.py - The starting point of Deadline Dash.

Start the game from the DeadlineDash folder with:
    python main.py
"""

from src.game import Game  # Bring in the Game class from src/game.py


def main():
    """Create the game and start it."""
    game = Game()  # Build the game object (this opens the window)
    game.run()     # Start the main loop; it returns when the window closes


# This block runs only when you start this file directly (python main.py),
# not when another file imports it.
if __name__ == "__main__":
    main()
