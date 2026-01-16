from copy import deepcopy
import numpy as np
import MDP
from State import  Actions
from gaus import solve_gf2
import json, random
from collections import deque


def load_puzzles(path="puzzles.json"):
    with open(path, "r") as f:
        return json.load(f)


class LightSwitchPuzzle:
    def __init__(self, path):
        self.puzzles = load_puzzles(path)
        self.check_for_incorrect_puzzle()
        self.puzzles_by_diff = {}
        self.fill_queues()

        # Stats for the session
        self.games = 0
        self.point = 0

        # States about the selected game
        self.id = None
        self.effects = None
        self.initial = None
        self.state = None
        self.goal = None
        self.difficulty = 0
        self.num_switches = 0
        self.num_lights = 0

    def check_for_incorrect_puzzle(self):
        for p in self.puzzles:
            effects = p["effects"]
            initial = p["initial"]
            goal = p["goal"]
            a = np.array(effects).T
            b = np.array(goal) ^ np.array(initial)
            if solve_gf2(a, b) is None:
                raise Exception(f"Puzzle {p['id']} has no solution")

    def fill_queues(self):
        easy = []
        medium = []
        hard = []
        for p in self.puzzles:
            d = p.get("difficulty")
            if d == "easy":
                easy.append(p)
            elif d == "medium":
                medium.append(p)
            elif d == "hard":
                hard.append(p)
            else:
                raise ValueError(f"Unknown difficulty: {d}")

        # Shuffle for a random order
        random.shuffle(easy)
        random.shuffle(medium)
        random.shuffle(hard)
        self.puzzles_by_diff = {
            3: deque(easy),
            4: deque(medium),
            5: deque(hard),
        }

    def load_difficulty(self, difficulty):
        if not self.puzzles_by_diff[difficulty]:
            raise Exception(f"Out of puzzles for {difficulty}.")

        config = self.puzzles_by_diff[difficulty].popleft()
        self.id = config["id"]
        self.effects = config["effects"]
        self.initial = deepcopy(config["initial"])
        self.state = deepcopy(self.initial)
        self.goal = config["goal"]
        self.num_switches = len(self.effects)
        self.num_lights = len(self.state)

        self.games += 1
        self.difficulty = difficulty
        print(self.get_solution())

    def get_solution(self):
        a = np.array(self.effects).T
        b = np.array(self.goal) ^ np.array(self.state)
        return solve_gf2(a, b)

    def get_hint(self):
        """Hint consists of telling the user how many steps he is away from the solution as well as
        giving him a few moves (if he is not already almost there)"""
        if self.state is None: return None
        solution = self.get_solution()
        diff = sum(solution)
        if (diff <= 2 and self.difficulty != 1) or (diff <= 1 and self.difficulty == 1):
            return [[], diff]
        return [solution[:next(i + 1 for i in range(len(solution)) if sum(solution[:i + 1]) == diff // 2)], ((diff + 1) // 2)]

    def get_progress(self):
        """Progress is considered true if the user neads less than two moves to solve the puzzle
        (only one move for easy puzzles)"""
        if self.state is None: return None

        solution = self.get_solution()
        diff = sum(solution)
        return (diff <= 2 and self.difficulty != 1) or (diff <= 1 and self.difficulty == 1)

    def toggle_switch(self, switch_id):
        for i in range(self.num_lights):
            if self.effects[switch_id][i] == 1:
                self.state[i] ^= 1

    def reset(self):
        self.state = deepcopy(self.initial)

    def hint_penalty(self):
        self.point -= Actions(self.difficulty).selection_to_diff().get_point() * MDP.HINT_PENALTY

    def increase_point(self):
        self.point += Actions(self.difficulty).selection_to_diff().get_point()

    def is_solved(self):
        return (self.state == self.goal) and (self.state is not None)
