from random import randint, sample, shuffle
import numpy as np
from gaus import solve_gf2
import json


def generate_easy_puzzle():
    lights = randint(3,4)
    switches = randint(lights - 1, lights + 1)
    double_effect_switch = randint(0, switches)

    result = []
    for i in range(switches):
        if i == double_effect_switch:
            arr = [1, 1] + [0] * (lights - 2)
        else:
            arr = [1] + [0] * (lights - 1)
        shuffle(arr)
        result.append(arr)
    return result, [0] * len(result[0]), [1] * len(result[0])

def generate_mid_puzzle():
    lights = randint(4,5)
    switches = randint(lights - 1, lights + 1)
    double_effect_switch = sample(range(0, switches), randint(2,3))

    result = []
    for i in range(switches):
        if i in double_effect_switch:
            arr = [1, 1] + [0] * (lights - 2)
        else:
            arr = [1] + [0] * (lights - 1)
        shuffle(arr)
        result.append(arr)
    goal = [1] * len(result[0])
    goal[randint(0, lights - 1)] = 0
    return result, [0] * len(result[0]), goal

def generate_hard_puzzle():
    lights = randint(6,7)
    switches = randint(lights - 1, lights + 1)

    result = []
    for i in range(switches):
        num_effect = randint(1, 3)
        arr = [1] * num_effect + [0] * (lights - num_effect)
        shuffle(arr)
        result.append(arr)
    r_num = randint(1, 3)
    goal = [1] * r_num + [0] * (lights - r_num)
    shuffle(goal)
    return result, [0] * len(result[0]), goal



if __name__ == '__main__':
    all_puzzles = []
    counter = 0
    while len(all_puzzles) <= 150:
        if len(all_puzzles) <= 50:
            effects, start, goal = generate_easy_puzzle()
            dif = "easy"
            min_length = 2
        elif len(all_puzzles) <= 100:
            effects, start, goal = generate_mid_puzzle()
            dif = "medium"
            min_length = 3
        else:
            effects, start, goal = generate_hard_puzzle()
            dif = "hard"
            min_length = 4

        sol = solve_gf2(np.array(effects).T, np.array(goal) ^ np.array(start))
        if sol is not None and sum(sol) >= min_length:
            counter += 1
            puzzle = {"id": f"{dif}_{counter}", "difficulty": f"{dif}",
                      "lights": len(effects[0]),"switches": len(effects),
                      "effects": effects, "initial": start, "goal": goal}
            if puzzle not in all_puzzles:
                all_puzzles.append(puzzle)

    with open("gen_levels.json", "w", encoding="utf-8") as f:
        json.dump(all_puzzles, f, indent=2)