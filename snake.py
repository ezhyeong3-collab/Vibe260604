import random
import tkinter as tk

CELL_SIZE = 20
GRID_WIDTH = 30
GRID_HEIGHT = 20

class SnakeGame:
    def __init__(self, root):
        self.root = root
        self.root.title('Snake Game')
        self.canvas = tk.Canvas(root, width=GRID_WIDTH * CELL_SIZE, height=GRID_HEIGHT * CELL_SIZE, bg='black')
        self.canvas.pack()

        self.score = 0
        self.direction = 'Right'
        self.game_over = False

        self.reset_game()
        self.root.bind('<Key>', self.on_key_press)
        self.draw_grid()
        self.run_game()

    def reset_game(self):
        self.score = 0
        self.direction = 'Right'
        self.game_over = False
        self.snake = [(GRID_WIDTH // 2, GRID_HEIGHT // 2),
                      (GRID_WIDTH // 2 - 1, GRID_HEIGHT // 2),
                      (GRID_WIDTH // 2 - 2, GRID_HEIGHT // 2)]
        self.place_food()
        self.canvas.delete('all')
        self.draw_grid()

    def draw_grid(self):
        self.canvas.delete('grid')
        for x in range(GRID_WIDTH):
            self.canvas.create_line(x * CELL_SIZE, 0, x * CELL_SIZE, GRID_HEIGHT * CELL_SIZE, fill='#111', tags='grid')
        for y in range(GRID_HEIGHT):
            self.canvas.create_line(0, y * CELL_SIZE, GRID_WIDTH * CELL_SIZE, y * CELL_SIZE, fill='#111', tags='grid')

    def place_food(self):
        available_positions = [(x, y) for x in range(GRID_WIDTH) for y in range(GRID_HEIGHT) if (x, y) not in self.snake]
        self.food = random.choice(available_positions)

    def on_key_press(self, event):
        key = event.keysym
        if key in ('Up', 'Down', 'Left', 'Right'):
            self.change_direction(key)
        elif key == 'r' and self.game_over:
            self.reset_game()
        elif key == 'Escape':
            self.root.quit()

    def change_direction(self, new_direction):
        opposite = {'Up': 'Down', 'Down': 'Up', 'Left': 'Right', 'Right': 'Left'}
        if new_direction != opposite.get(self.direction):
            self.direction = new_direction

    def run_game(self):
        if not self.game_over:
            self.move_snake()
            self.draw_game()
            self.root.after(100, self.run_game)

    def move_snake(self):
        head_x, head_y = self.snake[0]
        if self.direction == 'Up':
            head_y -= 1
        elif self.direction == 'Down':
            head_y += 1
        elif self.direction == 'Left':
            head_x -= 1
        elif self.direction == 'Right':
            head_x += 1

        new_head = (head_x, head_y)

        if self.check_collision(new_head):
            self.game_over = True
            self.show_game_over()
            return

        self.snake.insert(0, new_head)

        if new_head == self.food:
            self.score += 1
            self.place_food()
        else:
            self.snake.pop()

    def check_collision(self, position):
        x, y = position
        if x < 0 or x >= GRID_WIDTH or y < 0 or y >= GRID_HEIGHT:
            return True
        if position in self.snake:
            return True
        return False

    def draw_game(self):
        self.canvas.delete('snake')
        self.canvas.delete('food')
        self.canvas.delete('score')

        for index, (x, y) in enumerate(self.snake):
            color = '#00FF00' if index == 0 else '#00AA00'
            self.draw_cell(x, y, color, 'snake')

        fx, fy = self.food
        self.draw_cell(fx, fy, '#FF0000', 'food')

        self.canvas.create_text(10, 10, anchor='nw', fill='white', font=('Arial', 14, 'bold'),
                                 text=f'Score: {self.score}', tags='score')

    def draw_cell(self, x, y, color, tag):
        self.canvas.create_rectangle(
            x * CELL_SIZE,
            y * CELL_SIZE,
            (x + 1) * CELL_SIZE,
            (y + 1) * CELL_SIZE,
            fill=color,
            outline='#111',
            tags=tag
        )

    def show_game_over(self):
        self.canvas.create_text(
            GRID_WIDTH * CELL_SIZE // 2,
            GRID_HEIGHT * CELL_SIZE // 2 - 20,
            fill='white',
            font=('Arial', 32, 'bold'),
            text='Game Over',
            tags='gameover'
        )
        self.canvas.create_text(
            GRID_WIDTH * CELL_SIZE // 2,
            GRID_HEIGHT * CELL_SIZE // 2 + 20,
            fill='white',
            font=('Arial', 16),
            text=f'Final Score: {self.score} - Press R to restart',
            tags='gameover'
        )

if __name__ == '__main__':
    root = tk.Tk()
    game = SnakeGame(root)
    root.mainloop()
