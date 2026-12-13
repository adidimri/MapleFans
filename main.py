"""Starts the game."""
import os

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "hide"

from maplefans.game import Game

if __name__ == "__main__":
    print("All credits go to NEXON Korea Corporation and NEXON America Inc.")
    print("For the real game: https://maplestory.nexon.net/")
    Game().run()
