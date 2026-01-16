import sys
import tkinter as tk
from copy import deepcopy
from LightSwitchPuzzle import LightSwitchPuzzle
from time import time
from Robot import Robot
from PIL import Image, ImageTk


class PuzzleUI(tk.Tk):
    def __init__(self, puzzle : LightSwitchPuzzle):
        super().__init__()
        self.puzzle = puzzle
        self.title("Light Switch Puzzle")

        self.light_labels = []
        self.goal_labels = []
        self.switch_buttons = []

        self.pressHistory = []
        self.player_solving_alone = True
        self.lastState = None
        self.robot = None

        def user_exit(event = None):
            if self.robot is not None: self.robot.terminate()
            print(f"User achieved {self.puzzle.point} points in {self.puzzle.games} rounds")
            self.destroy()

        self.after(100, self.build_intro, user_exit)
        self.bind_all("<Control-w>", user_exit)
        self.attributes("-fullscreen", True)

    def build_intro(self, user_exit):
        self.clear_root()
        frame = tk.Frame(self)
        frame.pack(expand=True)

        tk.Label(frame, text="Light Switch Puzzle", font=("Arial", 28, "bold")).pack(pady=20)

        if self.robot is not None:
            image = Image.open("robot_intro.png")
        else:
            image = Image.open("intro.png")
        image = image.resize((900, 600))
        photo = ImageTk.PhotoImage(image)
        label = tk.Label(frame, image=photo, justify=tk.CENTER)
        label.image = photo
        label.pack(pady=20)


        def action():
            self.after(1000 * 60 * 5, user_exit, ())
            self.start_game(self.robot.start()) if self.robot else self.start_game(3)
        tk.Button(frame, text="Start", font=("Arial", 16), command=action).pack(pady=20)

    def build_ui(self, interaction_text=None):
        self.clear_root()

        # Title and robt's text
        tk.Label(self, text="Light Switch Puzzle", font=("Arial", 24, "bold")).pack(pady=10)
        if interaction_text:
            tk.Label(self, text=interaction_text, font=("Arial", 14, "bold")).pack(pady=10)

        # Goal state
        goal_frame = tk.LabelFrame(self, text="Goal State", bg="#F0F0F0", font=("Arial", 14))
        goal_frame.pack(pady=10)
        for val in self.puzzle.goal:
            lbl = tk.Label(goal_frame, text="●", font=("Arial", 24), fg="yellow" if val else "gray", bg="#F0F0F0")
            lbl.pack(side=tk.LEFT, padx=5)
            self.goal_labels.append(lbl)

        # Current state
        lights_frame = tk.LabelFrame(self, text="Current State", bg="#F0F0F0", font=("Arial", 14))
        lights_frame.pack(pady=0)
        for _ in range(self.puzzle.num_lights):
            lbl = tk.Label(lights_frame, text="●", font=("Arial", 24))
            lbl.pack(side=tk.LEFT, padx=5)
            self.light_labels.append(lbl)

        # Switches
        switches_frame = tk.Frame(self)
        switches_frame.pack(pady=10)
        for i in range(self.puzzle.num_switches):
            btn = tk.Button(switches_frame, text=f"Switch {i}", command=lambda ind=i: self.press_switch(ind))
            btn.pack(side=tk.LEFT, padx=5)
            self.switch_buttons.append(btn)

        # Some more buttons
        bottom = tk.Frame(self)
        bottom.pack(pady=10)
        self.status = tk.Label(bottom, text="", font=("Arial", 14))
        self.status.pack(side=tk.LEFT, padx=10)
        self.reset_button = tk.Button(bottom, text="Reset Game", command=self.reset_game)
        self.reset_button.pack(side=tk.BOTTOM, padx=10)
        self.update_lights()

    def start_game(self, difficulty):
        self.player_solving_alone = True
        self.puzzle.load_difficulty(difficulty)
        self.lastState = deepcopy(self.puzzle.state)
        self.build_ui()

    def give_hint(self, point_deduction = True):
        hint = self.puzzle.get_hint()
        if point_deduction: self.puzzle.hint_penalty()

        switches = [i for i,x in enumerate(hint[0]) if x]
        if len(hint[0]) == 0:
            self.build_ui(f"Hint: You are {hint[1]} move{'' if hint[1] <= 1 else 's'} away from the solution")
        else:
            self.build_ui(f"Hint: Try the switche{'' if len(switches) <= 1 else 's'} {','.join(map(str, switches))}."
                          f" {hint[1]} move{'' if hint[1] <= 1 else 's'} are then required.")
        bottom = tk.Frame(self)
        bottom.pack(pady=10)
        tk.Button(bottom, text="Update Hint", command=lambda : self.give_hint(False)).pack(side=tk.LEFT, padx=10)

    def show_solution(self):
        self.player_solving_alone = False
        solution = self.puzzle.get_solution()
        solution = [i for i, x in enumerate(solution) if x]
        self.build_ui(f"This one might have been complicated... \n try {','.join(map(str, solution))}")

    def press_switch(self, switch_id):
        self.puzzle.toggle_switch(switch_id)
        self.pressHistory.append((switch_id, time()))
        self.update_lights()

        if self.puzzle.is_solved():
            self.puzzle.increase_point()
            self.reset_button.destroy()
            for b in self.switch_buttons:
                b.config(state=tk.DISABLED)

            if self.robot is None:
                self.status.config(text="Solved! Which difficulty next?")
                bottom = tk.Frame(self)
                bottom.pack(pady=10)
                tk.Button(bottom, text="Easy", command=lambda: self.start_game(3)).pack(side=tk.LEFT, padx=10)
                tk.Button(bottom, text="Intermediate ", command=lambda: self.start_game(4)).pack(side=tk.LEFT, padx=10)
                tk.Button(bottom, text="Hard ", command=lambda: self.start_game(5)).pack(side=tk.LEFT, padx=10)
            else:
                self.status.config(text="Solved! Loading new game...")
                diff = self.robot.interrupt() if self.player_solving_alone else self.robot.solve()
                self.after(3000, lambda d : self.start_game(d), diff)

    def reset_game(self):
        self.puzzle.reset()
        self.status.config(text="")
        for b in self.switch_buttons:
            b.config(state=tk.NORMAL)
        self.update_lights()

    def update_lights(self):
        for i, val in enumerate(self.puzzle.state):
            self.light_labels[i].config(fg="yellow" if val else "gray")

    def clear_root(self):
        self.light_labels = []
        self.goal_labels = []
        self.switch_buttons = []

        for w in self.winfo_children():
            w.destroy()

    def get_engagement(self):
        self.pressHistory = list(filter(lambda e: (time() - e[1] < 15), self.pressHistory))
        dist_last = sum(x != y for x, y in zip(self.lastState, self.puzzle.state))
        dist_sol = sum(x != y for x, y in zip(self.lastState, self.puzzle.state))
        self.lastState = deepcopy(self.puzzle.state)

        if 6 <= len(self.pressHistory) <= 9 or (dist_sol <= 1 and dist_last > 0):
            return True
        return False

    def set_robot(self, robot : Robot):
        self.robot = robot


if __name__ == "__main__":
    ui = PuzzleUI(LightSwitchPuzzle("gen_levels.json"))
    if len(sys.argv) > 1 and sys.argv[1] == '-robot':
        tutor = Robot(ui)
        ui.set_robot(tutor)
    ui.mainloop()
