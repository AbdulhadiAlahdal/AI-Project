import tkinter as tk
from tkinter import messagebox
import random
import heapq

# Function to check if a puzzle is solvable
def is_solvable(state):
    inversions = 0
    for i in range(len(state)):
        for j in range(i + 1, len(state)):
            if state[i] != 0 and state[j] != 0 and state[i] > state[j]:
                inversions += 1
    return inversions % 2 == 0

# Generate a random, solvable initial state
def generate_random_state():
    while True:
        state = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        random.shuffle(state)
        if is_solvable(state):
            return tuple(state)  # Use tuple for hashability

# Heuristic: Misplaced Tiles
def misplaced_tiles(state, goal_state):
    return sum(1 for i, j in zip(state, goal_state) if i != j and i != 0)

# Heuristic: Manhattan Distance
def manhattan_distance(state, goal_state):
    distance = 0
    for i in range(3):
        for j in range(3):
            if state[i * 3 + j] != 0:
                x, y = divmod(goal_state.index(state[i * 3 + j]), 3)
                distance += abs(x - i) + abs(y - j)
    return distance

# Get neighboring states
def get_neighbors(state):
    neighbors = []
    zero_index = state.index(0)
    row, col = divmod(zero_index, 3)

    for move in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
        new_row, new_col = row + move[0], col + move[1]
        if 0 <= new_row < 3 and 0 <= new_col < 3:
            new_state = list(state)
            new_index = new_row * 3 + new_col
            new_state[zero_index], new_state[new_index] = new_state[new_index], new_state[zero_index]
            neighbors.append(tuple(new_state))  # Use tuple for hashability
    return neighbors

# Puzzle State Class for A* and Greedy
class PuzzleState:
    def __init__(self, state, parent=None, depth=0, heuristic=0, algorithm="A*"):
        self.state = state
        self.parent = parent
        self.depth = depth
        self.heuristic = heuristic
        self.algorithm = algorithm
        self.cost = self.depth + self.heuristic if algorithm == "A*" else self.heuristic

    def __lt__(self, other):
        return self.cost < other.cost

    def __eq__(self, other):
        return self.state == other.state

    def __hash__(self):
        return hash(self.state)

# A* Algorithm
def a_star_solve(initial_state, goal_state, heuristic):
    open_list = []
    closed_set = set()

    initial_node = PuzzleState(initial_state, heuristic=heuristic(initial_state, goal_state), algorithm="A*")
    heapq.heappush(open_list, initial_node)

    while open_list:
        current_node = heapq.heappop(open_list)

        if current_node.state == goal_state:
            path = []
            while current_node:
                path.append(current_node.state)
                current_node = current_node.parent
            return path[::-1]  # Return reversed path

        closed_set.add(current_node)

        for neighbor_state in get_neighbors(current_node.state):
            neighbor_node = PuzzleState(
                neighbor_state,
                parent=current_node,
                depth=current_node.depth + 1,
                heuristic=heuristic(neighbor_state, goal_state),
                algorithm="A*"
            )

            if neighbor_node in closed_set:
                continue

            heapq.heappush(open_list, neighbor_node)

    return None  # No solution found

# Greedy Algorithm
def greedy_solve(initial_state, goal_state, heuristic):
    open_list = []
    closed_set = set()

    initial_node = PuzzleState(initial_state, heuristic=heuristic(initial_state, goal_state), algorithm="Greedy")
    heapq.heappush(open_list, initial_node)

    while open_list:
        current_node = heapq.heappop(open_list)

        if current_node.state == goal_state:
            path = []
            while current_node:
                path.append(current_node.state)
                current_node = current_node.parent
            return path[::-1]  # Return reversed path

        closed_set.add(current_node)

        for neighbor_state in get_neighbors(current_node.state):
            neighbor_node = PuzzleState(
                neighbor_state,
                parent=current_node,
                heuristic=heuristic(neighbor_state, goal_state),
                algorithm="Greedy"
            )

            if neighbor_node in closed_set:
                continue

            heapq.heappush(open_list, neighbor_node)

    return None  # No solution found

# Tkinter GUI
class PuzzleGame:
    def __init__(self, root):
        self.root = root
        self.root.title("8-Puzzle Game")
        self.state = generate_random_state()
        self.goal_state = (1, 2, 3, 4, 5, 6, 7, 8, 0)
        self.tiles = []
        self.empty_pos = self.state.index(0)
        self.create_widgets()
        self.update_board()

    # Create the GUI widgets
    def create_widgets(self):
        self.frame = tk.Frame(self.root)
        self.frame.pack()

        for i in range(9):
            tile = tk.Button(
                self.frame,
                text=str(self.state[i]) if self.state[i] != 0 else "",
                font=("Arial", 24),
                width=4,
                height=2,
                command=lambda i=i: self.move_tile(i),
            )
            tile.grid(row=i // 3, column=i % 3)
            self.tiles.append(tile)

        reset_button = tk.Button(self.root, text="Reset", command=self.reset_puzzle)
        reset_button.pack(pady=10)

        solve_a_star_button = tk.Button(self.root, text="Solve with A*", command=lambda: self.solve_puzzle("A*"))
        solve_a_star_button.pack(pady=10)

        solve_greedy_button = tk.Button(self.root, text="Solve with Greedy", command=lambda: self.solve_puzzle("Greedy"))
        solve_greedy_button.pack(pady=10)

    # Update the board display
    def update_board(self):
        for i in range(9):
            self.tiles[i].config(text=str(self.state[i]) if self.state[i] != 0 else "")

    # Move a tile
    def move_tile(self, pos):
        if self.is_adjacent(pos, self.empty_pos):
            # Swap the tile with the empty space
            new_state = list(self.state)
            new_state[self.empty_pos], new_state[pos] = new_state[pos], new_state[self.empty_pos]
            self.state = tuple(new_state)
            self.empty_pos = pos
            self.update_board()

            # Check if the puzzle is solved
            if self.state == self.goal_state:
                messagebox.showinfo("Congratulations!", "You solved the puzzle!")
                self.reset_puzzle()

    # Check if two positions are adjacent
    def is_adjacent(self, pos1, pos2):
        row1, col1 = pos1 // 3, pos1 % 3
        row2, col2 = pos2 // 3, pos2 % 3
        return abs(row1 - row2) + abs(col1 - col2) == 1

    # Reset the puzzle to a new random state
    def reset_puzzle(self):
        self.state = generate_random_state()
        self.empty_pos = self.state.index(0)
        self.update_board()

    # Solve the puzzle using A* or Greedy algorithm
    def solve_puzzle(self, algorithm):
        if algorithm == "A*":
            solution = a_star_solve(self.state, self.goal_state, manhattan_distance)
        elif algorithm == "Greedy":
            solution = greedy_solve(self.state, self.goal_state, manhattan_distance)
        else:
            solution = None

        if solution:
            self.display_solution(solution)
        else:
            messagebox.showinfo("No Solution", "No solution found.")

    # Display the solution step-by-step
    def display_solution(self, solution):
        for step in solution:
            self.state = step
            self.empty_pos = self.state.index(0)
            self.update_board()
            self.root.update()
            self.root.after(500)  # Delay between steps (500ms)

        # Check if the puzzle is solved after displaying the solution
        if self.state == self.goal_state:
            messagebox.showinfo("Congratulations!", "The puzzle has been solved!")

# Main function
if __name__ == "__main__":
    root = tk.Tk()
    game = PuzzleGame(root)
    root.mainloop()