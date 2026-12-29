"""What `ae` says when it refuses or can't go on."""


class AeError(Exception):
    """A plain sentence about what went wrong, and what to do next."""

    def __init__(self, message: str, next_step: str = "") -> None:
        super().__init__(message)
        self.next_step = next_step


class MadeInPart(AeError):
    """A ticket was made, and something after that failed. Its number is in `made`, as whoever asked has to keep it."""

    def __init__(self, message: str, next_step: str, made: str) -> None:
        super().__init__(message, next_step)
        self.made = made


class NotBuilt(AeError):
    """A choice in the design that this version of `ae` doesn't have yet."""


class CannotDo(AeError):
    """A module was asked for something it said it can't do."""
