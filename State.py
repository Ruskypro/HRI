from enum import Enum
from itertools import product

class Mastery(Enum):
    LOW = 0
    MIDDLE = 1
    HIGH = 2

    def next(self, diff):
        return Mastery(max(diff.value, self.value))

    def prev(self):
        members = list(self.__class__)
        return members[max(members.index(self) - 1, 0)]

class Performance(Enum):
    FAILED = 0
    SUCCESS = 1
    UNKNOWN = 2

    def get_fail_prob(self):
        """Probability of user failing, given the performance in previous game."""
        if self == Performance.FAILED: return 0.1
        if self == Performance.SUCCESS: return 0.0
        if self == Performance.UNKNOWN: return 0.0

class Engagement(Enum):
    NONE = 0
    VERY_LOW = 1
    LOW = 2
    MIDDLE = 3
    MODERATE = 4
    HIGH = 5
    VERY_HIGH = 6
    UNKNOWN = 7

    def get_fail_prob(self):
        return max(0.0, (4 - self.value) * 0.1)

    def next(self):
        if self == Engagement.UNKNOWN: return Engagement.HIGH
        members = list(self.__class__)
        return members[min(members.index(self) + 1, len(members) - 2)]

    def prev(self):
        if self == Engagement.UNKNOWN: return Engagement.LOW
        members = list(self.__class__)
        return members[max(members.index(self) - 1, 0)]

class Difficulty(Enum):
    EASY = 0
    MEDIUM = 1
    HARD = 2

    def get_point(self):
        if self == Difficulty.EASY: return 1
        if self == Difficulty.MEDIUM: return 4
        if self == Difficulty.HARD: return 7

    def next(self):
        members = list(self.__class__)
        return members[min(members.index(self) + 1, len(members) - 1)]

    def prev(self):
        members = list(self.__class__)
        return members[max(members.index(self) - 1, 0)]

class Progress(Enum):
    NO = 0
    YES = 1

class Stage(Enum):
    SELECTION = 0
    PLAYING = 1
    PLAYING_HINT = 2
    QUIT = 3

class Actions(Enum):
    WAIT = 0
    SOLVE = 1
    HINT = 2
    SIMPLE = 3
    MEDIUM = 4
    HARD = 5

    def action_valid(self, state):
        return ((Stage.SELECTION in state and self.value >= 3) or
                (Stage.PLAYING in state  and self.value <= 2) or
                (Stage.PLAYING_HINT in state and self.value <= 1))

    def selection_to_diff(self):
        if self == Actions.SIMPLE: return Difficulty.EASY
        if self == Actions.MEDIUM: return Difficulty.MEDIUM
        if self == Actions.HARD: return Difficulty.HARD
        return None

def get_all_states():
    result = []
    result.extend(list(product(
        Mastery,
        Performance,
        Engagement,
        [Stage.SELECTION]
    )))
    result.extend(list(product(
        Mastery,
        Performance,
        Engagement,
        Difficulty,
        Progress,
        [Stage.PLAYING, Stage.PLAYING_HINT]
    )))
    result.append((Stage.QUIT,))
    return result

START_STAGE = (Mastery.LOW, Performance.UNKNOWN, Engagement.UNKNOWN, Stage.SELECTION)
