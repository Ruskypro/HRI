from copy import deepcopy

import numpy as np
import mdptoolbox
from State import *

state_to_id = {s: i for i, s in enumerate(get_all_states())}
difference_to_prob = {-2:-0.1, -1:0.0, 0:0.1, 1:0.2, 2:0.3}
HINT_PENALTY = 1.0 / 3.0
QUIT_PENALTY = -8.0

def transition_ingame_solved(s):
    return s[0].next(s[3]), Performance.SUCCESS, s[2].next().next(), Stage.SELECTION

def transition_ingame_solution(s):
    return s[0], Performance.FAILED, s[2], Stage.SELECTION

def transition_selection_ingame(a, s):
    return s[:-2] + (s[2].next() , a.selection_to_diff(), Progress.NO, Stage.PLAYING)

def transition_ingame_ingame(s, engagement, progress):
    if engagement : eng = s[2]
    else: eng = s[2].prev()
    return s[0], s[1], eng, s[3], Progress.YES if progress else Progress.NO, Stage.PLAYING


class MDP:
    def __init__(self):
        self.solution = None
        n = len(state_to_id)
        self.P = np.zeros((len(Actions), n, n))
        self.R = np.zeros((len(Actions), n, n))
        self._fill_matrices()
        self._solve_matrices()

    def _fill_matrices(self):
        for a in Actions:
            for s in get_all_states():
                if s == (Stage.QUIT,):
                    self.set_transition(a, s, s, 1.0, 0.0)
                elif not a.action_valid(s):
                    self.set_transition(a, s, s, 1.0, -999.0)
                elif Stage.SELECTION in s:
                    self.set_transition(a, s, transition_selection_ingame(a, s), 1.0, 0.0)
                else:
                    self.define_transitions_ingame(a, s)

    def define_transitions_ingame(self, a : Actions, s):
        # Define the probability of player quitting or solving the puzzle
        success_prob = (0.1 + difference_to_prob[s[0].value - s[3].value] +
                        (0.2 if s[4] == Progress.YES else 0.0)
                        + (0.1 if s[2] == Performance.SUCCESS else 0.0))
        quit_prob   = ((1 - success_prob) * (0.1 +
                                             s[1].get_fail_prob() +
                                             s[2].get_fail_prob() +
                                             (0.1 if s[0].value - s[3].value <= -2 else 0.0)))
        rest_prob = (1 - quit_prob - success_prob)
        suc_rew = s[3].get_point()

        # Defining states of having come closer to a solution or lost engagement
        prog_state = s[:4] + (Progress.YES,) + s[5:]
        lost_state = s[:2] + (s[2].prev(),) + s[3:]

        if a == Actions.WAIT:
            self.set_transition(a, s, transition_ingame_solved(s), success_prob, suc_rew)
            self.set_transition(a, s, (Stage.QUIT,), quit_prob, QUIT_PENALTY)

            self.set_transition(a, s, s, rest_prob * 0.2, -0.1) #Nothing changes
            self.set_transition(a, s, prog_state, rest_prob * 0.2, 0.0) # User is on right way
            self.set_transition(a, s, lost_state, rest_prob * 0.6, 0.0)

        elif a == Actions.HINT:
            hint_penalty = - suc_rew * HINT_PENALTY
            self.set_transition(a, s, transition_ingame_solved(s), success_prob + (quit_prob / 2.0), suc_rew + hint_penalty)
            self.set_transition(a, s, (Stage.QUIT,), quit_prob / 2.0, QUIT_PENALTY)

            self.set_transition(a, s, s[:-1] + (Stage.PLAYING_HINT,), rest_prob * 0.1, hint_penalty)
            self.set_transition(a, s, prog_state[:-1] + (Stage.PLAYING_HINT,), rest_prob * 0.7, hint_penalty)
            self.set_transition(a, s, lost_state[:-1] + (Stage.PLAYING_HINT,), rest_prob * 0.2, hint_penalty)

        elif a == Actions.SOLVE:
            self.set_transition(a, s, transition_ingame_solution(s), 1.0, 0.0)

    def _solve_matrices(self):
        gamma = 0.99
        vi = mdptoolbox.mdp.ValueIteration(self.P, self.R, gamma)
        vi.run()
        self.solution = deepcopy(vi.policy)

    def set_transition(self, action, state, goal_state, prob, rew):
        if prob < 0.0:
            raise Exception(f"Probability must be >= 0.0, {action}, {state}")
        self.P[action.value, state_to_id[state], state_to_id[goal_state]] += prob
        self.R[action.value, state_to_id[state], state_to_id[goal_state]] += rew

    def get_action(self, state):
        return Actions(self.solution[state_to_id[state]])

    def print_solution(self):
        print(self.solution)



if __name__ == '__main__':
    mdp = MDP()
    mdp.print_solution()

    for state in get_all_states():
        if Stage.SELECTION in state:
            print(state ,Actions(mdp.solution[state_to_id[state]]))
