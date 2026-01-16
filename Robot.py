import State, MDP, threading
import logging, sys
from time import sleep, time
from threading import Thread

from State import Stage


class Robot:
    def __init__(self, game):
        self.game = game
        self.mdp = MDP.MDP()
        self.state = None
        self.thread_lock = None

        self._init_loger()
        self.logger.info('Robot initialized')

    def _init_loger(self):
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(logging.DEBUG)

        formatter = logging.Formatter(
            '%(asctime)s %(levelname)s %(message)s',
            datefmt='%m/%d/%Y %I:%M:%S'
        )

        file_handler = logging.FileHandler('example.log')
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)

        stdout_handler = logging.StreamHandler(sys.stdout)
        stdout_handler.setLevel(logging.DEBUG)
        stdout_handler.setFormatter(formatter)

        if not self.logger.handlers:
            self.logger.addHandler(file_handler)
            self.logger.addHandler(stdout_handler)

    def start(self):
        """ Method called when game starts and first action (choosing game difficulty) must be selected."""
        self.logger.info(f'User started playing.')

        # Set start stage and ask mdp what difficulty to select
        self.state = State.START_STAGE
        self.logger.info(f'State changed to {self.state}.')
        action = self.mdp.get_action(self.state)
        self.logger.info(f'Difficulty selected: {action}.')

        # Get the next state (deterministic)
        self.state = MDP.transition_selection_ingame(action, self.state)
        self.logger.info(f'State changed to {self.state}.')

        # Return difficulty and start background thread to help user
        self.start_checker()
        return action.value

    def interrupt(self):
        """ Method called when user managed to solved the puzzle"""
        # First, the background "tutor" thread is stopped
        if self.thread_lock is not None : self.thread_lock.set()
        self.logger.info("User solved the puzzle!")

        # The state is updated and the correct action is selected
        self.state = MDP.transition_ingame_solved(self.state)
        self.logger.info(f'State changed to {self.state}.')
        action = self.mdp.get_action(self.state)
        self.logger.debug(f'Next difficulty: {action}.')

        # The state following the deterministic action is selected and updated
        self.state = MDP.transition_selection_ingame(action, self.state)
        self.logger.info(f'State changed to {self.state}.')

        # Start new background checker and return action
        self.start_checker()
        return action.value

    def start_checker(self):
        """ Start thread running in background and acting as a tutor"""
        if self.thread_lock is not None: self.thread_lock.set()
        self.thread_lock = threading.Event()
        thread = Thread(target=self.checker, args=(self.thread_lock, 15))
        thread.start()

    def checker(self, event, duration):
        """runs in background while player is solving the puzzle to maybe interact"""
        while duration > 0 and not event.is_set():
            duration -= 1
            sleep(1)


        engagement = self.game.get_engagement()
        progress = self.game.puzzle.get_progress()
        self.state = MDP.transition_ingame_ingame(self.state, engagement, progress)
        self.logger.info(f'State changed to {self.state}.')

        # Select new action. In case the user solved the puzzle in that time, stop.
        action = self.mdp.get_action(self.state)
        if event.is_set(): return


        if action == State.Actions.HINT:
            self.game.give_hint()
            self.logger.info(f'Checker gave a hint!')
            self.state = self.state[:-1] + (Stage.PLAYING_HINT,)
            self.logger.info(f'State changed to {self.state}.')
        elif action == State.Actions.SOLVE:
            self.game.show_solution()
            self.logger.info(f'Checker is waiting...!')
        else:
            self.logger.info(f'Checker is waiting...!')

        self.start_checker()

    def action_after_solving(self):
        """ Is called after the solution was shown (since user must press the buttons, not synchronous)"""
        # Update state to a selection modus
        self.state = MDP.transition_ingame_solution(self.state)
        self.logger.info(f'State changed to {self.state}.')

        # Choose new difficultly
        action = self.mdp.get_action(self.state)
        self.logger.debug(f'Next difficulty: {action}.')

        # Transit state
        self.state = MDP.transition_selection_ingame(action, self.state)
        self.logger.info(f'State changed to {self.state}.')

        self.start_checker()
        return action.value

    def terminate(self):
        """ Method called when GUI is closed"""
        self.thread_lock.set()
        self.logger.info(f"User terminated execution.")