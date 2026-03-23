import tkinter as tk
import random

# --- Constants ---
CELL = 25
COLS = 24
ROWS = 24
W = COLS * CELL
H = ROWS * CELL
FPS_START = 150   # ms between moves (lower = faster)

BG        = "#1a1a2e"
GRID      = "#2a2a3e"
SNAKE_HEAD= "#00e676"
SNAKE_BODY= "#00c853"
FOOD      = "#ff1744"
TEXT      = "#ffffff"
OVERLAY   = "#000000"


class SnakeGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Snake")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(root, width=W, height=H, bg=BG, highlightthickness=0)
        self.canvas.pack()

        self.high_score = 0
        self._after_id = None

        self.root.bind("<KeyPress>", self.on_key)
        self.show_start_screen()

    # ---------- screens ----------

    def show_start_screen(self):
        self.canvas.delete("all")
        self._draw_grid()
        self._overlay("SNAKE", f"High Score: {self.high_score}", "Press SPACE to play")
        self.state = "start"

    def show_game_over(self):
        self._overlay("GAME OVER", f"Score: {self.score}   High: {self.high_score}",
                      "SPACE to restart  |  Q to quit")
        self.state = "over"

    # ---------- game lifecycle ----------

    def start_game(self):
        if self._after_id:
            self.root.after_cancel(self._after_id)

        cx, cy = COLS // 2, ROWS // 2
        self.snake     = [(cx, cy), (cx-1, cy), (cx-2, cy)]
        self.direction = (1, 0)
        self.next_dir  = (1, 0)
        self.score     = 0
        self.speed     = FPS_START
        self.food      = self._spawn_food()
        self.state     = "playing"
        self.tick()

    def tick(self):
        self.direction = self.next_dir
        dx, dy = self.direction
        hx, hy = self.snake[0]
        new_head = (hx + dx, hy + dy)

        # Wall collision
        if not (0 <= new_head[0] < COLS and 0 <= new_head[1] < ROWS):
            self._end_game(); return

        # Self collision
        if new_head in self.snake:
            self._end_game(); return

        self.snake.insert(0, new_head)

        if new_head == self.food:
            self.score += 10
            if self.score > self.high_score:
                self.high_score = self.score
            self.speed = max(60, FPS_START - self.score * 2)
            self.food = self._spawn_food()
        else:
            self.snake.pop()

        self._draw_frame()
        self._after_id = self.root.after(self.speed, self.tick)

    def _end_game(self):
        self._draw_frame()
        self.show_game_over()

    # ---------- input ----------

    def on_key(self, event):
        k = event.keysym
        if self.state == "start" and k == "space":
            self.start_game()
        elif self.state == "over":
            if k == "space":
                self.start_game()
            elif k in ("q", "Q"):
                self.root.quit()
        elif self.state == "playing":
            if k in ("Up",    "w", "W") and self.direction != (0,  1): self.next_dir = (0, -1)
            elif k in ("Down",  "s", "S") and self.direction != (0, -1): self.next_dir = (0,  1)
            elif k in ("Left",  "a", "A") and self.direction != (1,  0): self.next_dir = (-1, 0)
            elif k in ("Right", "d", "D") and self.direction != (-1, 0): self.next_dir = (1,  0)
            elif k == "Escape": self.root.quit()

    # ---------- drawing ----------

    def _draw_frame(self):
        self.canvas.delete("all")
        self._draw_grid()

        # Food
        fx, fy = self.food
        self.canvas.create_oval(
            fx*CELL+4, fy*CELL+4, fx*CELL+CELL-4, fy*CELL+CELL-4,
            fill=FOOD, outline=""
        )

        # Snake
        for i, (x, y) in enumerate(self.snake):
            color = SNAKE_HEAD if i == 0 else SNAKE_BODY
            self.canvas.create_rectangle(
                x*CELL+2, y*CELL+2, x*CELL+CELL-2, y*CELL+CELL-2,
                fill=color, outline="", tags="snake"
            )

        # HUD
        self.canvas.create_text(
            8, 6, anchor="nw",
            text=f"Score: {self.score}   High: {self.high_score}",
            fill=TEXT, font=("Consolas", 13)
        )

    def _draw_grid(self):
        for c in range(0, W, CELL):
            self.canvas.create_line(c, 0, c, H, fill=GRID)
        for r in range(0, H, CELL):
            self.canvas.create_line(0, r, W, r, fill=GRID)

    def _overlay(self, title, middle, hint):
        self.canvas.create_rectangle(W//2-180, H//2-80, W//2+180, H//2+80,
                                     fill="#0d0d1a", outline="#00e676", width=2)
        self.canvas.create_text(W//2, H//2-48, text=title,
                                fill=SNAKE_HEAD, font=("Consolas", 36, "bold"))
        self.canvas.create_text(W//2, H//2,    text=middle,
                                fill=TEXT,       font=("Consolas", 14))
        self.canvas.create_text(W//2, H//2+38, text=hint,
                                fill="#aaaaaa",  font=("Consolas", 12))

    # ---------- helpers ----------

    def _spawn_food(self):
        while True:
            pos = (random.randint(0, COLS-1), random.randint(0, ROWS-1))
            if pos not in self.snake:
                return pos


if __name__ == "__main__":
    root = tk.Tk()
    SnakeGame(root)
    root.mainloop()
