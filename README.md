# Code for HRI Final Project
This repository contains the code used for the final assignment in the human-robot interaction class.

## MDP
We define all possible states of the robot in ```State.py``` and transition, definition of the MDP and the algorithm solving it can be found in ```MDP.py```

## Game
TO start the game, tun ```HRI.py``` and add option ```-robot``` to start it with the MDP tutor in background.

### Logic
The logic of the game itself, including solving algorithm hints, etc. can be found in ```LightSwitchPuzzle.py```. ```gaus.py``` contains a simple implementation of gaussian elimination algorithm (to check if a puzzle does have a solution).

### Level generation
The levels for the game where randomly generated using ```puzzle_gen.py``` and are stored in ```gen_levels.json```. The generation must therefore not be performed again.

### UI
The UI is done with tkinter in ```HRI.py```.

## Combination of MDP and UI
If the option ```-robot``` is given when starting the UI, the class ```Robot.py``` will start the MDP and act as tutor.

