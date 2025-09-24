
import tkinter as tk
from tkinter import ttk, messagebox
import random
import time
import threading

# -----------------------------
# Backtracking solver with optional step-through
# -----------------------------

def solve_n_queens_backtracking(n, step_callback=None, delay=0.1):
    cols = [-1] * n
    solution = []

    def is_safe(r, c):
        for pr in range(r):
            pc = cols[pr]
            if pc == c or abs(pc - c) == abs(pr - r):
                return False
        return True

    def place(r):
        if r == n:
            solution.extend(cols.copy())
            return True
        for c in range(n):
            if is_safe(r, c):
                cols[r] = c
                if step_callback:
                    step_callback(cols)
                    time.sleep(delay)
                if place(r + 1):
                    return True
                cols[r] = -1
                if step_callback:
                    step_callback(cols)
                    time.sleep(delay)
        return False

    place(0)
    if solution:
        return solution
    return None

# -----------------------------
# Genetic Algorithm solver
# -----------------------------

def fitness(board):
    n = len(board)
    non_attacking = 0
    for i in range(n):
        for j in range(i + 1, n):
            if board[i] != board[j] and abs(board[i] - board[j]) != j - i:
                non_attacking += 1
    return non_attacking

def max_non_attacking(n):
    return n * (n - 1) // 2

def generate_individual(n):
    perm = list(range(n))
    random.shuffle(perm)
    return perm

def tournament_selection(population, scores, k=3):
    selected = random.sample(list(range(len(population))), k)
    best = selected[0]
    for idx in selected[1:]:
        if scores[idx] > scores[best]:
            best = idx
    return population[best]

def order_crossover(a, b):
    n = len(a)
    start = random.randint(0, n - 2)
    end = random.randint(start + 1, n - 1)
    child = [-1] * n
    child[start:end+1] = a[start:end+1]
    cur = 0
    for val in b:
        if val in child:
            continue
        while child[cur] != -1:
            cur += 1
        child[cur] = val
    return child

def mutate_swap(ind, mutation_rate=0.2):
    n = len(ind)
    if random.random() < mutation_rate:
        i, j = random.sample(range(n), 2)
        ind[i], ind[j] = ind[j], ind[i]

def solve_n_queens_genetic(n, pop_size=200, generations=1000, mutation_rate=0.2, timeout_seconds=10):
    target = max_non_attacking(n)
    population = [generate_individual(n) for _ in range(pop_size)]
    start_time = time.time()

    for gen in range(generations):
        scores = [fitness(ind) for ind in population]
        for idx, s in enumerate(scores):
            if s == target:
                return population[idx], gen
        if time.time() - start_time > timeout_seconds:
            best_idx = max(range(len(scores)), key=lambda i: scores[i])
            return population[best_idx], gen
        new_pop = []
        elite_idx = max(range(len(scores)), key=lambda i: scores[i])
        new_pop.append(population[elite_idx][:])
        while len(new_pop) < pop_size:
            parent1 = tournament_selection(population, scores)
            parent2 = tournament_selection(population, scores)
            child = order_crossover(parent1, parent2)
            mutate_swap(child, mutation_rate)
            new_pop.append(child)
        population = new_pop
    scores = [fitness(ind) for ind in population]
    best_idx = max(range(len(scores)), key=lambda i: scores[i])
    return population[best_idx], generations

# -----------------------------
# GUI
# -----------------------------

class NQueensApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('N-Queens Solver')
        self.resizable(False, False)
        self.n = tk.IntVar(value=8)
        self.algorithm = tk.StringVar(value='backtracking')
        self.step_mode = tk.BooleanVar(value=False)
        self.status = tk.StringVar(value='Ready')
        self._build_ui()
        self.solution = None

    def _build_ui(self):
        frm = ttk.Frame(self, padding=10)
        frm.grid(row=0, column=0)

        ttk.Label(frm, text='N:').grid(row=0, column=0, sticky='w')
        self.n_entry = ttk.Entry(frm, textvariable=self.n, width=6)
        self.n_entry.grid(row=0, column=1, sticky='w')

        ttk.Label(frm, text='Algorithm:').grid(row=0, column=2, padx=(10,0))
        algo_combo = ttk.Combobox(frm, textvariable=self.algorithm, values=['backtracking','genetic'], state='readonly', width=12)
        algo_combo.grid(row=0, column=3)

        run_btn = ttk.Button(frm, text='Run', command=self.on_run)
        run_btn.grid(row=0, column=4, padx=(10,0))

        step_chk = ttk.Checkbutton(frm, text='Step-through', variable=self.step_mode)
        step_chk.grid(row=0, column=5, padx=(10,0))

        ttk.Label(frm, textvariable=self.status).grid(row=1, column=0, columnspan=6, sticky='w', pady=(6,0))

        self.canvas_size = 480
        self.canvas = tk.Canvas(frm, width=self.canvas_size, height=self.canvas_size, bg='white')
        self.canvas.grid(row=2, column=0, columnspan=6, pady=(10,0))

    def draw_board(self, cols):
        self.canvas.delete('all')
        n = len(cols)
        if n <= 0:
            return
        cell = self.canvas_size / n
        for r in range(n):
            for c in range(n):
                x1 = c * cell
                y1 = r * cell
                x2 = x1 + cell
                y2 = y1 + cell
                fill = 'white' if (r + c) % 2 == 0 else 'gray'
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=fill, outline='black')
        for r, c in enumerate(cols):
            if c == -1:
                continue
            x = c * cell + cell/2
            y = r * cell + cell/2
            radius = cell * 0.35
            self.canvas.create_oval(x-radius, y-radius, x+radius, y+radius, fill='red')

    def on_run(self):
        try:
            n_val = int(self.n.get())
        except Exception:
            messagebox.showerror('Error', 'N must be an integer')
            return
        if n_val < 1:
            messagebox.showerror('Error', 'N must be >= 1')
            return
        algo = self.algorithm.get()
        self.status.set('Running...')
        self.update_idletasks()
        thread = threading.Thread(target=self._run_solver, args=(n_val, algo, self.step_mode.get()), daemon=True)
        thread.start()

    def _run_solver(self, n_val, algo, step_mode):
        start = time.time()
        if algo == 'backtracking':
            if step_mode:
                sol = solve_n_queens_backtracking(n_val, step_callback=self.draw_board, delay=0.3)
            else:
                sol = solve_n_queens_backtracking(n_val)
            if sol is None:
                self.status.set('No solution found')
                self.draw_board([-1]*n_val)
                return
            self.solution = sol
            elapsed = time.time() - start
            self.status.set(f'Backtracking: solution found in {elapsed:.3f}s')
            self.draw_board(sol)
        else:
            sol, gens = solve_n_queens_genetic(n_val, pop_size=300, generations=2000, mutation_rate=0.25, timeout_seconds=6)
            elapsed = time.time() - start
            self.solution = sol
            if fitness(sol) == max_non_attacking(n_val):
                self.status.set(f'Genetic: perfect solution in {elapsed:.3f}s (gens={gens})')
            else:
                self.status.set(f'Genetic: best found in {elapsed:.3f}s (gens={gens})')
            self.draw_board(sol)

if __name__ == '__main__':
    app = NQueensApp()
    app.mainloop()
