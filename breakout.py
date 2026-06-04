import tkinter as tk
import random

WIDTH = 600
HEIGHT = 480
PADDLE_WIDTH = 100
PADDLE_HEIGHT = 12
BALL_RADIUS = 8
BRICK_ROWS = 5
BRICK_COLS = 8
BRICK_WIDTH = (WIDTH - 40) // BRICK_COLS
BRICK_HEIGHT = 20


class BreakoutGame:
    def __init__(self, root):
        self.root = root
        root.title("Breakout - tkinter")

        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg='black')
        self.canvas.pack()

        self.score = 0
        self.lives = 3
        self.running = False

        self._create_hud()
        self._create_bricks()
        self._create_paddle()
        self._create_ball()

        self.root.bind('<Left>', lambda e: self.move_paddle(-30))
        self.root.bind('<Right>', lambda e: self.move_paddle(30))
        self.canvas.bind('<Motion>', self.mouse_move)
        self.canvas.bind('<Button-1>', lambda e: self.start())

        self._game_loop()

    def _create_hud(self):
        self.score_text = self.canvas.create_text(10, HEIGHT-10, anchor='w', fill='white',
                                                  font=('Helvetica', 12), text=f'Score: {self.score}')
        self.lives_text = self.canvas.create_text(WIDTH-10, HEIGHT-10, anchor='e', fill='white',
                                                  font=('Helvetica', 12), text=f'Lives: {self.lives}')

    def _create_bricks(self):
        self.bricks = []
        colors = ['#FF6B6B', '#FFD93D', '#6BCB77', '#4D96FF', '#9D4EDD']
        offset_x = 20
        offset_y = 40
        padding = 5
        for row in range(BRICK_ROWS):
            for col in range(BRICK_COLS):
                x1 = offset_x + col * BRICK_WIDTH + padding
                y1 = offset_y + row * (BRICK_HEIGHT + padding)
                x2 = x1 + BRICK_WIDTH - padding * 2
                y2 = y1 + BRICK_HEIGHT
                brick = self.canvas.create_rectangle(x1, y1, x2, y2, fill=colors[row % len(colors)], width=1,
                                                     outline='black', tags='brick')
                self.bricks.append(brick)

    def _create_paddle(self):
        x = WIDTH // 2
        y = HEIGHT - 60
        self.paddle = self.canvas.create_rectangle(x - PADDLE_WIDTH // 2, y - PADDLE_HEIGHT // 2,
                                                   x + PADDLE_WIDTH // 2, y + PADDLE_HEIGHT // 2,
                                                   fill='white', tags='paddle')

    def _create_ball(self):
        x = WIDTH // 2
        y = HEIGHT - 80
        self.ball = self.canvas.create_oval(x - BALL_RADIUS, y - BALL_RADIUS,
                                            x + BALL_RADIUS, y + BALL_RADIUS,
                                            fill='white', tags='ball')
        self.ball_dx = random.choice([-3, 3])
        self.ball_dy = -3

    def start(self):
        if not self.running:
            self.running = True

    def move_paddle(self, dx):
        x1, y1, x2, y2 = self.canvas.coords(self.paddle)
        if x1 + dx < 0:
            dx = -x1
        if x2 + dx > WIDTH:
            dx = WIDTH - x2
        self.canvas.move(self.paddle, dx, 0)

    def mouse_move(self, event):
        px = event.x
        half = PADDLE_WIDTH // 2
        x1 = max(0, min(WIDTH - PADDLE_WIDTH, px - half))
        self.canvas.coords(self.paddle, x1, HEIGHT - 60 - PADDLE_HEIGHT // 2,
                           x1 + PADDLE_WIDTH, HEIGHT - 60 + PADDLE_HEIGHT // 2)

    def _game_loop(self):
        if self.running:
            self._move_ball()
            self._check_collisions()
            if not self.bricks:
                self._win()
        self.root.after(16, self._game_loop)

    def _move_ball(self):
        self.canvas.move(self.ball, self.ball_dx, self.ball_dy)
        x1, y1, x2, y2 = self.canvas.coords(self.ball)
        if x1 <= 0:
            self.ball_dx = abs(self.ball_dx)
        if x2 >= WIDTH:
            self.ball_dx = -abs(self.ball_dx)
        if y1 <= 0:
            self.ball_dy = abs(self.ball_dy)
        if y2 >= HEIGHT:
            self._lose_life()

    def _check_collisions(self):
        x1, y1, x2, y2 = self.canvas.coords(self.ball)
        hits = self.canvas.find_overlapping(x1, y1, x2, y2)
        for item in hits:
            tags = self.canvas.gettags(item)
            if 'paddle' in tags:
                self.ball_dy = -abs(self.ball_dy)
                # adjust horizontal speed based on where it hit the paddle
                px1, py1, px2, py2 = self.canvas.coords(self.paddle)
                paddle_center = (px1 + px2) / 2
                ball_center = (x1 + x2) / 2
                diff = (ball_center - paddle_center) / (PADDLE_WIDTH / 2)
                self.ball_dx += diff * 2
                # clamp speed
                self.ball_dx = max(-6, min(6, self.ball_dx))
            if 'brick' in tags:
                try:
                    self.canvas.delete(item)
                except tk.TclError:
                    pass
                if item in self.bricks:
                    self.bricks.remove(item)
                self.ball_dy *= -1
                self.score += 10
                self.canvas.itemconfigure(self.score_text, text=f'Score: {self.score}')
                break

    def _lose_life(self):
        self.lives -= 1
        self.canvas.itemconfigure(self.lives_text, text=f'Lives: {self.lives}')
        if self.lives <= 0:
            self._game_over()
        else:
            # reset ball and paddle
            self.running = False
            self.canvas.coords(self.ball, WIDTH // 2 - BALL_RADIUS, HEIGHT - 80 - BALL_RADIUS,
                               WIDTH // 2 + BALL_RADIUS, HEIGHT - 80 + BALL_RADIUS)
            self.ball_dx = random.choice([-3, 3])
            self.ball_dy = -3

    def _game_over(self):
        self.running = False
        self.canvas.create_text(WIDTH/2, HEIGHT/2, text='GAME OVER', fill='red', font=('Helvetica', 36))
        self.canvas.create_text(WIDTH/2, HEIGHT/2 + 40, text='Click to restart', fill='white', font=('Helvetica', 14))
        self.canvas.bind('<Button-1>', lambda e: self._restart())

    def _win(self):
        self.running = False
        self.canvas.create_text(WIDTH/2, HEIGHT/2, text='YOU WIN!', fill='lime', font=('Helvetica', 36))
        self.canvas.create_text(WIDTH/2, HEIGHT/2 + 40, text=f'Score: {self.score}', fill='white', font=('Helvetica', 14))
        self.canvas.bind('<Button-1>', lambda e: self._restart())

    def _restart(self):
        self.canvas.delete('all')
        self.score = 0
        self.lives = 3
        self.running = False
        self._create_hud()
        self._create_bricks()
        self._create_paddle()
        self._create_ball()
        self.canvas.bind('<Button-1>', lambda e: self.start())


if __name__ == '__main__':
    root = tk.Tk()
    game = BreakoutGame(root)
    root.mainloop()
