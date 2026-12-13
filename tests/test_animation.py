from maplefans.animation import Animation, Animator


def frames_shown(animator: Animator, count: int) -> list[int]:
    shown = []
    for _ in range(count):
        shown.append(animator.frame)
        animator.advance()
    return shown


def test_loop_repeats_from_the_start():
    assert frames_shown(Animator(Animation("a", (0, 1), 2)), 6) == [0, 0, 1, 1, 0, 0]


def test_loop_can_skip_the_first_frames():
    animator = Animator(Animation("a", (0, 1, 2), 1, loop_from=1))
    assert frames_shown(animator, 6) == [0, 1, 2, 1, 2, 1]


def test_animation_without_loop_stops_on_the_last_frame():
    animator = Animator(Animation("a", (0, 1), 2, loop=False))
    assert frames_shown(animator, 6) == [0, 0, 1, 1, 1, 1]
    assert animator.finished


def test_play_restarts_only_when_the_animation_changes():
    first, second = Animation("a", (0, 1), 1), Animation("b", (0, 1), 1)
    animator = Animator(first)
    animator.advance()
    animator.play(first)
    assert animator.frame == 1
    animator.play(second)
    assert animator.frame == 0


def test_ahead_follows_the_image_shown():
    animator = Animator(Animation("a", (0, 1), 1, loop=False, ahead=(3, 5)))
    shown = []
    for _ in range(3):
        shown.append(animator.ahead)
        animator.advance()
    assert shown == [3, 5, 5]


def test_ahead_is_zero_when_not_given():
    assert Animator(Animation("a", (0, 1), 1)).ahead == 0
