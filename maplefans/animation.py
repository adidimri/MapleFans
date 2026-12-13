"""Animation timing. Knows which frame to show, but nothing about images."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Animation:
    action: str  # the start of the image names, such as "walk1" for walk1_0.png
    frames: tuple[int, ...]  # image numbers, in the order they are shown
    ticks: int  # game frames each image stays on screen
    loop: bool = True
    loop_from: int = 0  # position in `frames` to continue from after the first round
    # How many pixels ahead of the body each image in `frames` starts, such as for an
    # outstretched sword. Only for drawing. Empty means 0 for every image.
    ahead: tuple[int, ...] = ()
    # How many pixels each image in `frames` reaches below the feet, such as for a sword
    # that points down. Only for drawing. Empty means 0 for every image.
    below: tuple[int, ...] = ()

    @property
    def length(self) -> int:
        return len(self.frames) * self.ticks


class Animator:
    """Plays one animation at a time."""

    def __init__(self, animation: Animation) -> None:
        self.animation = animation
        self.tick = 0

    def play(self, animation: Animation) -> None:
        """Switch to an animation. Does nothing if it is already playing."""
        if animation != self.animation:
            self.restart(animation)

    def restart(self, animation: Animation) -> None:
        self.animation = animation
        self.tick = 0

    def advance(self) -> None:
        self.tick += 1
        if self.tick >= self.animation.length:
            if self.animation.loop:
                self.tick = self.animation.loop_from * self.animation.ticks
            else:
                self.tick = self.animation.length

    @property
    def finished(self) -> bool:
        """True when an animation that does not loop has shown all its frames."""
        return not self.animation.loop and self.tick >= self.animation.length

    @property
    def position(self) -> int:
        """Where the animation is in its `frames`."""
        return min(self.tick // self.animation.ticks, len(self.animation.frames) - 1)

    @property
    def frame(self) -> int:
        return self.animation.frames[self.position]

    @property
    def ahead(self) -> int:
        return self.animation.ahead[self.position] if self.animation.ahead else 0

    @property
    def below(self) -> int:
        return self.animation.below[self.position] if self.animation.below else 0
