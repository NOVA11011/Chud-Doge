import tkinter as tk
import random
import ctypes
from PIL import Image, ImageTk

PLAYER_SIZE = 60
DEAD_PLAYER_SIZE = 70
ENEMY_SIZE = 80

PLAYER_SPEED = 30
START_ENEMY_SPEED = 5
UPDATE_DELAY = 25
SPAWN_RATE = 10

PLAYER_FILE = "chud 1.jpg"
DEAD_PLAYER_FILE = "chud 2.jpg"
BACKGROUND_FILE = "background.jpg"
MUSIC_FILE = "music.mp3"

ENEMY_FILES = [
    "image 1.png",
    "image 2.gif",
    "image 3.png",
    "image 4.jpg",
    "image 5.webp",
    "image 6.png",
]


class DodgeGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Chud Dodge Game")
        self.root.attributes("-fullscreen", True)
        self.root.bind("<Escape>", lambda e: self.root.attributes("-fullscreen", False))
        self.root.protocol("WM_DELETE_WINDOW", self.close_game)

        self.WIDTH = self.root.winfo_screenwidth()
        self.HEIGHT = self.root.winfo_screenheight()

        self.canvas = tk.Canvas(
            self.root,
            width=self.WIDTH,
            height=self.HEIGHT,
            highlightthickness=0
        )
        self.canvas.pack()

        self.score = 0
        self.game_over = False
        self.frame_count = 0
        self.enemy_speed = START_ENEMY_SPEED
        self.enemies = []

        self.player_x = self.WIDTH // 2 - PLAYER_SIZE // 2
        self.player_y = self.HEIGHT - 120

        self.player_images = {}
        self.enemy_images = []
        self.background_img = None

        self.load_images()
        self.start_music()

        self.bg = self.canvas.create_image(0, 0, image=self.background_img, anchor="nw")

        self.score_text = self.canvas.create_text(
            120,
            40,
            text="Score: 0",
            fill="white",
            font=("Arial", 30, "bold")
        )

        self.player = self.canvas.create_image(
            self.player_x,
            self.player_y,
            image=self.player_images["alive"],
            anchor="nw"
        )

        self.canvas.bind_all("<Left>", self.move_left)
        self.canvas.bind_all("<Right>", self.move_right)
        self.canvas.bind_all("<a>", self.move_left)
        self.canvas.bind_all("<d>", self.move_right)
        self.canvas.bind_all("<A>", self.move_left)
        self.canvas.bind_all("<D>", self.move_right)
        self.canvas.bind_all("<r>", self.restart_game)
        self.canvas.bind_all("<R>", self.restart_game)

        self.update_game()

    def start_music(self):
        try:
            ctypes.windll.winmm.mciSendStringW(
                f'open "{MUSIC_FILE}" type mpegvideo alias bgm',
                None,
                0,
                None
            )
            ctypes.windll.winmm.mciSendStringW(
                "play bgm repeat",
                None,
                0,
                None
            )
        except Exception:
            print("Could not play music.")

    def stop_music(self):
        try:
            ctypes.windll.winmm.mciSendStringW("stop bgm", None, 0, None)
            ctypes.windll.winmm.mciSendStringW("close bgm", None, 0, None)
        except Exception:
            pass

    def close_game(self):
        self.stop_music()
        self.root.destroy()

    def load_and_resize(self, filename, width, height=None):
        if height is None:
            height = width
        img = Image.open(filename)
        img = img.resize((width, height))
        return ImageTk.PhotoImage(img)

    def load_images(self):
        self.background_img = self.load_and_resize(BACKGROUND_FILE, self.WIDTH, self.HEIGHT)
        self.player_images["alive"] = self.load_and_resize(PLAYER_FILE, PLAYER_SIZE, PLAYER_SIZE)
        self.player_images["dead"] = self.load_and_resize(DEAD_PLAYER_FILE, DEAD_PLAYER_SIZE, DEAD_PLAYER_SIZE)

        self.enemy_images = []
        for file in ENEMY_FILES:
            self.enemy_images.append(self.load_and_resize(file, ENEMY_SIZE, ENEMY_SIZE))

    def move_left(self, event=None):
        if self.game_over:
            return
        self.player_x = max(0, self.player_x - PLAYER_SPEED)
        self.canvas.coords(self.player, self.player_x, self.player_y)

    def move_right(self, event=None):
        if self.game_over:
            return
        self.player_x = min(self.WIDTH - PLAYER_SIZE, self.player_x + PLAYER_SPEED)
        self.canvas.coords(self.player, self.player_x, self.player_y)

    def spawn_enemy(self):
        x = random.randint(0, self.WIDTH - ENEMY_SIZE)
        img = random.choice(self.enemy_images)

        enemy = self.canvas.create_image(x, -ENEMY_SIZE, image=img, anchor="nw")

        self.enemies.append({
            "id": enemy,
            "x": x,
            "y": -ENEMY_SIZE,
            "img": img
        })

    def check_collision(self, enemy):
        ex1 = enemy["x"]
        ey1 = enemy["y"]
        ex2 = ex1 + ENEMY_SIZE
        ey2 = ey1 + ENEMY_SIZE

        px1 = self.player_x
        py1 = self.player_y
        size = DEAD_PLAYER_SIZE if self.game_over else PLAYER_SIZE
        px2 = px1 + size
        py2 = py1 + size

        return not (px2 < ex1 or px1 > ex2 or py2 < ey1 or py1 > ey2)

    def end_game(self):
        self.game_over = True

        self.canvas.delete(self.player)

        self.player = self.canvas.create_image(
            self.player_x,
            self.player_y,
            image=self.player_images["dead"],
            anchor="nw"
        )

        self.canvas.create_text(
            self.WIDTH // 2,
            self.HEIGHT // 2,
            text=f"GAME OVER\nScore: {self.score}\nPress R to restart\n(ESC to exit fullscreen)",
            fill="white",
            font=("Arial", 40, "bold"),
            justify="center"
        )

    def restart_game(self, event=None):
        if not self.game_over:
            return

        self.canvas.delete("all")

        self.score = 0
        self.game_over = False
        self.frame_count = 0
        self.enemy_speed = START_ENEMY_SPEED
        self.enemies = []

        self.player_x = self.WIDTH // 2 - PLAYER_SIZE // 2
        self.player_y = self.HEIGHT - 120

        self.bg = self.canvas.create_image(0, 0, image=self.background_img, anchor="nw")

        self.score_text = self.canvas.create_text(
            120,
            40,
            text="Score: 0",
            fill="white",
            font=("Arial", 30, "bold")
        )

        self.player = self.canvas.create_image(
            self.player_x,
            self.player_y,
            image=self.player_images["alive"],
            anchor="nw"
        )

        self.update_game()

    def update_game(self):
        if self.game_over:
            return

        self.frame_count += 1

        if self.frame_count % SPAWN_RATE == 0:
            self.spawn_enemy()

        if self.frame_count % 120 == 0:
            self.enemy_speed += 0.7

        for enemy in self.enemies[:]:
            enemy["y"] += self.enemy_speed
            self.canvas.coords(enemy["id"], enemy["x"], enemy["y"])

            if self.check_collision(enemy):
                self.end_game()
                return

            if enemy["y"] > self.HEIGHT:
                self.canvas.delete(enemy["id"])
                self.enemies.remove(enemy)
                self.score += 1
                self.canvas.itemconfig(self.score_text, text=f"Score: {self.score}")

        self.root.after(UPDATE_DELAY, self.update_game)


root = tk.Tk()
game = DodgeGame(root)
root.mainloop()