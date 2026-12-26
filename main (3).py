"""The Lost Treasure - An Anime Fantasy Adventure (Python + Tkinter, OOP)"""
import math
import random
import struct
import tkinter as tk
import wave
from pathlib import Path
from tkinter import messagebox

try:
    import winsound                      # built into Python on Windows
except ImportError:
    winsound = None
try:
    from PIL import Image, ImageTk       # optional, for your own backgrounds
except ImportError:
    Image = ImageTk = None

BASE = Path(__file__).resolve().parent   # relative paths start here
W, H = 880, 640
TIME_LIMIT, MAX_HINTS = 60, 3
GREEN, BROWN, GOLD, CREAM = "#163a2c", "#6b4a35", "#e8c170", "#fbf3df"
LAVENDER, INK, PINK = "#c9b8e8", "#2b2438", "#f0b8c4"
TITLE, BODY = "Georgia", "Segoe UI"


def blend(a, b, t):
    """Mix two hex colours (t=0 gives a, t=1 gives b)."""
    pa, pb = (int(a[i:i + 2], 16) for i in (1, 3, 5)), (int(b[i:i + 2], 16) for i in (1, 3, 5))
    return "#" + "".join(f"{int(x + (y - x) * t):02x}" for x, y in zip(pa, pb))


def rounded(canvas, x1, y1, x2, y2, r=18, **style):
    points = (x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
              x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1)
    return canvas.create_polygon(points, smooth=True, **style)


def sky(canvas, top, bottom):
    for y in range(0, H, 8):
        canvas.create_rectangle(0, y, W, y + 8, fill=blend(top, bottom, y / H), width=0)


def glow(canvas, x, y, radius, colour, back, tags=()):
    for step in range(5):
        r = radius * (1 - step / 6)
        canvas.create_oval(x - r, y - r, x + r, y + r, width=0, tags=tags,
                           fill=blend(back, colour, 0.08 + step * 0.09))


def mountains(canvas, base, colour, snow=True):
    for x, height in ((40, 230), (230, 160), (660, 180), (840, 260)):
        canvas.create_polygon(x - 190, base, x, base - height, x + 190, base, fill=colour)
        if snow:
            canvas.create_polygon(x - 41, base - height + 50, x, base - height, x + 41, base - height + 50,
                                  x + 14, base - height + 40, x - 10, base - height + 56, fill=CREAM)


def explorer(canvas, x, y):
    """A hero with a hat, backpack, scarf and lantern (feet at x, y)."""
    dark = "#14101f"
    glow(canvas, x + 38, y - 48, 34, "#ffd98a", "#4a4050")
    rounded(canvas, x - 30, y - 82, x - 6, y - 40, 10, fill=BROWN)
    canvas.create_polygon(x - 16, y - 80, x + 14, y - 80, x + 20, y - 32, x - 22, y - 32, fill=dark)
    canvas.create_line(x - 9, y - 34, x - 16, y, fill=dark, width=9)
    canvas.create_line(x + 7, y - 34, x + 16, y, fill=dark, width=9)
    canvas.create_line(x + 8, y - 72, x + 38, y - 62, x + 38, y - 54, fill=dark, width=6)
    canvas.create_oval(x - 13, y - 106, x + 13, y - 80, fill=dark, width=0)
    canvas.create_oval(x - 24, y - 103, x + 24, y - 95, fill=BROWN, width=0)
    canvas.create_arc(x - 14, y - 116, x + 14, y - 88, start=0, extent=180, fill=BROWN, width=0)
    canvas.create_polygon(x - 6, y - 80, x - 48, y - 90, x - 38, y - 76, x + 6, y - 74, fill="#b8485a")
    canvas.create_rectangle(x + 31, y - 55, x + 45, y - 39, fill=GOLD, outline=dark, width=2)


def balloon(canvas, x, y):
    canvas.create_line(x - 24, y + 20, x - 10, y + 62, fill=CREAM)
    canvas.create_line(x + 24, y + 20, x + 10, y + 62, fill=CREAM)
    canvas.create_oval(x - 36, y - 45, x + 36, y + 35, fill="#b8485a", outline=GOLD, width=2)
    canvas.create_oval(x - 14, y - 45, x + 14, y + 35, fill=GOLD, width=0)
    canvas.create_rectangle(x - 12, y + 60, x + 12, y + 77, fill=BROWN, outline=GOLD)


def castle(canvas, x, y):
    stone = "#2a2448"
    canvas.create_rectangle(x - 45, y - 55, x + 45, y, fill=stone, width=0)
    for dx, height in ((-45, 95), (0, 135), (45, 80)):
        canvas.create_rectangle(x + dx - 13, y - height, x + dx + 13, y, fill=stone, width=0)
        canvas.create_polygon(x + dx - 19, y - height, x + dx, y - height - 36,
                              x + dx + 19, y - height, fill="#73527a")
        canvas.create_rectangle(x + dx - 4, y - height + 14, x + dx + 4, y - height + 28,
                                fill="#ffd98a", width=0)


def chest(canvas, x, y):
    glow(canvas, x, y - 25, 55, GOLD, "#2a2038")
    rounded(canvas, x - 34, y - 30, x + 34, y + 8, 8, fill=BROWN, outline=GOLD, width=3)
    rounded(canvas, x - 34, y - 52, x + 34, y - 28, 18, fill="#855b3f", outline=GOLD, width=3)
    canvas.create_rectangle(x - 7, y - 34, x + 7, y - 18, fill=GOLD, outline=INK)


class Treasure:
    def __init__(self, name, points):
        self.name = name
        self.points = points


class Player:
    def __init__(self, name):
        self.__name = name          # private data (encapsulation)
        self.__score = 0
        self.__treasures = []

    def get_name(self):
        return self.__name

    def get_score(self):
        return self.__score

    def collect(self, treasure):    # the only way to gain score
        self.__treasures.append(treasure.name)
        self.__score += treasure.points

    def has(self, treasure_name):
        return treasure_name in self.__treasures

    def get_treasures(self):
        return ", ".join(self.__treasures) or "none"


class Level:
    """Parent class. Each puzzle is (question, answers, clue)."""
    name = image = ""
    particle = GOLD
    puzzles = []
    reward = None

    def __init__(self):
        question, answers, clue = random.choice(self.puzzles)
        self.question = question
        self.clue = clue
        self.__answers = answers.split("/")   # private
        self.__attempts = 3

    def get_attempts(self):
        return self.__attempts

    def get_answer(self):
        return self.__answers[0]

    def lose_attempt(self):
        self.__attempts -= 1

    def check_answer(self, text):
        if text in self.__answers:
            return True
        self.lose_attempt()         # only wrong answers cost an attempt
        return False

    def give_hint(self):            # children override this
        return self.clue

    def draw_scene(self, canvas):   # children override this
        sky(canvas, "#2d2a55", GREEN)


class ForestLevel(Level):
    name, image = "Mysterious Forest (Easy)", "forest.png"
    particle = "#f6f0a0"
    reward = Treasure("Emerald Leaf", 10)
    puzzles = [
        ("I have branches but I am not a river. What am I?", "tree", "I grow in soil."),
        ("I follow you in sunlight and vanish in the dark. What am I?", "shadow", "Look near your feet."),
        ("What has many leaves but is not a plant?", "book", "You read me.")]

    def give_hint(self):
        return f"{self.clue} It starts with '{self.get_answer()[0].upper()}'."

    def draw_scene(self, canvas):
        sky(canvas, "#3d3b6e", "#9cc7ad")
        glow(canvas, 720, 100, 90, CREAM, "#525a82")
        mountains(canvas, 430, "#66709a")
        balloon(canvas, 75, 200)
        for base, colour, size in ((470, "#4f8069", 90), (560, "#285441", 130)):
            for x in range(0, W + 80, 80):
                top = base - size - random.randint(0, 60)
                canvas.create_rectangle(x - 6, base - 40, x + 6, H, fill=BROWN, width=0)
                for k in (0, 40, 80):
                    canvas.create_polygon(x, top + k, x - 55, top + k + 90, x + 55, top + k + 90,
                                          fill=colour, smooth=True)
        canvas.create_oval(-150, 540, W + 150, 800, fill=GREEN, width=0)
        for _ in range(60):   # flowers
            x, y = random.randint(0, W), random.randint(565, H)
            canvas.create_oval(x, y, x + 7, y + 7, width=0, fill=random.choice((PINK, LAVENDER, CREAM)))
        castle(canvas, 805, 500)
        explorer(canvas, 70, 615)


class CaveLevel(Level):
    name, image = "Ancient Cave (Medium)", "cave.png"
    particle = "#a9e4ef"
    reward = Treasure("Crystal Skull", 20)
    puzzles = [
        ("What comes next: 2, 4, 6, 8, __?", "10/ten", "Add the same number each time."),
        ("What comes next: 3, 9, 27, __?", "81/eighty one", "Multiply each time."),
        ("What has a neck but no head?", "bottle", "It can hold water.")]

    def give_hint(self):
        return "The cave echoes a clue: " + self.clue

    def draw_scene(self, canvas):
        sky(canvas, "#15122b", "#34284a")
        for x in range(0, W, 80):
            canvas.create_polygon(x, 0, x + 40, random.randint(50, 130), x + 80, 0, fill="#0d0b1a")
            canvas.create_polygon(x - 20, H, x + 40, random.randint(520, 600), x + 100, H, fill="#0d0b1a")
        for x, y, colour in ((60, 520, "#8fd8e8"), (820, 500, LAVENDER), (90, 250, PINK), (800, 230, "#8fd8e8")):
            glow(canvas, x, y, 85, colour, "#261f3c")
            for dx, height in ((-22, 45), (0, 80), (22, 55)):
                canvas.create_polygon(x + dx - 11, y + 30, x + dx - 9, y + 30 - height * .7,
                                      x + dx, y + 30 - height, x + dx + 11, y + 30,
                                      fill=colour, outline=CREAM)
        explorer(canvas, 70, 615)
        chest(canvas, 810, 610)


class TempleLevel(Level):
    name, image = "Secret Temple (Hard)", "temple.png"
    particle = "#ffd98a"
    reward = Treasure("Golden Idol", 30)
    puzzles = [
        ("What has keys but cannot open locks?", "piano/keyboard", "Think of typing or music."),
        ("The more you take, the more you leave behind. What are they?", "footsteps/footstep", "Think of walking."),
        ("What has hands but cannot clap?", "clock", "It hangs on a wall.")]

    def give_hint(self):
        return f"{self.clue} The word has {len(self.get_answer())} letters."

    def draw_scene(self, canvas):
        sky(canvas, "#3b2147", "#c9787a")
        glow(canvas, 440, 250, 260, GOLD, "#7c4560")
        mountains(canvas, 500, "#73465f", snow=False)
        for y, half in ((150, 300), (260, 360)):   # pagoda roofs
            canvas.create_polygon(440 - half, y + 45, 440 - half + 70, y + 20, 440, y - 60,
                                  440 + half - 70, y + 20, 440 + half, y + 45,
                                  fill="#3a2030", outline=GOLD, width=2)
        for x in (110, 230, 650, 770):
            canvas.create_rectangle(x - 13, 300, x + 13, 580, fill="#8c3b3b", outline=GOLD)
            glow(canvas, x, 355, 35, "#ffd98a", "#8c3b3b")
        canvas.create_rectangle(0, 570, W, H, fill="#3a2030", width=0)
        for x in (785, 845):     # torii gate
            canvas.create_rectangle(x - 6, 500, x + 6, 610, fill="#c2453f", width=0)
        canvas.create_polygon(755, 488, 815, 500, 875, 488, 875, 502, 815, 514, 755, 502, fill="#c2453f")
        canvas.create_rectangle(773, 525, 857, 535, fill="#c2453f", width=0)
        explorer(canvas, 70, 615)


class SoundManager:
    """Creates small .wav files on first run, then plays them with winsound."""
    def __init__(self, folder):
        self.folder = folder
        self.muted = False
        self.ready = False
        if winsound is None:
            return
        try:
            folder.mkdir(exist_ok=True)
            melody = [523, 659, 784, 880, 784, 659, 587, 659, 440, 523, 587, 784, 659, 587, 523, 392]
            self.make("music.wav", melody, 0.55, 2500)
            self.make("correct.wav", [659, 784, 1047], 0.14, 7000)
            self.make("wrong.wav", [262, 196], 0.2, 7000)
            self.ready = True
        except OSError:
            pass                    # the game still works without sound

    def make(self, filename, notes, seconds, volume, rate=22050):
        path = self.folder / filename
        if path.exists():           # keeps your own music.wav if you add one
            return
        data = bytearray()
        for freq in notes:
            count = int(rate * seconds)
            for i in range(count):
                fade = min(1, i / 500) * (1 - i / count)
                data += struct.pack("<h", int(volume * fade * math.sin(2 * math.pi * freq * i / rate)))
        with wave.open(str(path), "wb") as file:
            file.setnchannels(1)
            file.setsampwidth(2)
            file.setframerate(rate)
            file.writeframes(bytes(data))

    def play(self, filename, loop=False):
        if not self.ready or self.muted:
            return
        flags = winsound.SND_FILENAME | winsound.SND_ASYNC
        if loop:
            flags |= winsound.SND_LOOP
        try:
            winsound.PlaySound(str(self.folder / filename), flags)
        except RuntimeError:
            pass

    def music(self):
        self.play("music.wav", loop=True)

    def stop(self):
        if self.ready:
            winsound.PlaySound(None, 0)


class TreasureGame:
    def __init__(self, root):
        self.root = root
        root.title("The Lost Treasure")
        root.resizable(False, False)
        root.protocol("WM_DELETE_WINDOW", self.confirm_exit)
        self.canvas = tk.Canvas(root, width=W, height=H, highlightthickness=0)
        self.canvas.pack()
        self.level_classes = [ForestLevel, CaveLevel, TempleLevel]
        self.sound = SoundManager(BASE / "sounds")
        self.jobs = {}              # pending after() callbacks, by name
        self.entry = None
        self.paused = False
        self.show_welcome()
        self.sound.music()

    # ---------- helpers ----------
    def later(self, name, ms, action):
        self.cancel(name)
        self.jobs[name] = self.root.after(ms, action)

    def cancel(self, name):
        if name in self.jobs:
            self.root.after_cancel(self.jobs.pop(name))

    def clear(self, scene, particle=GOLD):
        for name in list(self.jobs):
            if name != "music":
                self.cancel(name)
        if self.entry:
            self.entry.destroy()
            self.entry = None
        self.canvas.delete("all")
        self.draw_background(scene)
        self.particles = []
        for _ in range(35):
            x, y, r = random.randint(0, W), random.randint(0, H), random.choice((1, 2, 3))
            item = self.canvas.create_oval(x - r, y - r, x + r, y + r, fill=particle, width=0)
            self.particles.append((item, random.uniform(-.5, .5), random.uniform(-1, -.3)))
        self.sound_button()
        self.animate()
        self.fade(0.4)

    def draw_background(self, scene):
        path = BASE / "images" / scene.image
        if Image and path.is_file():
            try:
                with Image.open(path) as picture:
                    self.photo = ImageTk.PhotoImage(picture.convert("RGB").resize((W, H)))
                self.canvas.create_image(0, 0, image=self.photo, anchor="nw")
                return
            except OSError:
                pass                # damaged image: use the drawn scene
        scene.draw_scene(self.canvas)          # polymorphism

    def animate(self):
        for item, dx, dy in self.particles:
            self.canvas.move(item, dx, dy)
            box = self.canvas.coords(item)
            if box[3] < 0:
                self.canvas.move(item, 0, H)
        self.later("float", 50, self.animate)

    def fade(self, alpha):
        self.root.attributes("-alpha", min(alpha, 1.0))
        if alpha < 1:
            self.later("fade", 25, lambda: self.fade(alpha + 0.12))

    def card(self, x1, y1, x2, y2, fill=CREAM):
        rounded(self.canvas, x1 - 3, y1 - 3, x2 + 3, y2 + 3, 26, fill=GOLD)   # glowing edge
        rounded(self.canvas, x1, y1, x2, y2, 24, fill=fill)

    def text(self, x, y, message, size=13, colour=INK, font=BODY, width=660):
        return self.canvas.create_text(x, y, text=message, fill=colour, justify="center",
                                       font=(font, size, "bold"), width=width)

    def button(self, x, y, label, command, colour=GOLD, width=200):
        tag = f"button{x}_{y}"
        shape = rounded(self.canvas, x - width / 2, y - 21, x + width / 2, y + 21, 20,
                        fill=colour, outline=CREAM, tags=tag)
        caption = self.canvas.create_text(x, y, text=label, fill=INK, tags=tag, font=(BODY, 11, "bold"))
        self.canvas.tag_bind(tag, "<Enter>", lambda e: (self.canvas.itemconfig(shape, fill=blend(colour, "#ffffff", .35)),
                                                        self.canvas.config(cursor="hand2")))
        self.canvas.tag_bind(tag, "<Leave>", lambda e: (self.canvas.itemconfig(shape, fill=colour),
                                                        self.canvas.config(cursor="")))
        self.canvas.tag_bind(tag, "<Button-1>", lambda e: (self.canvas.config(cursor=""), command()))
        return caption

    def sound_button(self):
        label = "Unmute sound" if self.sound.muted else "Mute sound"
        self.mute_text = self.button(800, 30, label, self.toggle_sound, LAVENDER, 130)

    def toggle_sound(self):
        self.sound.muted = not self.sound.muted
        self.cancel("music")
        if self.sound.muted:
            self.sound.stop()
        else:
            self.sound.music()
        self.canvas.itemconfig(self.mute_text, text="Unmute sound" if self.sound.muted else "Mute sound")

    def effect(self, filename):
        self.sound.play(filename)                   # winsound plays one sound at a time,
        self.later("music", 700, self.sound.music)  # so restart the music afterwards

    def input_box(self, y, action):
        self.entry = tk.Entry(self.root, font=(BODY, 16), justify="center", bg="#ffffff", fg=INK,
                              relief="flat", highlightthickness=3, highlightbackground=LAVENDER,
                              highlightcolor=GOLD, width=26)
        self.canvas.create_window(W / 2, y, window=self.entry, height=42)
        self.entry.bind("<Return>", lambda event: action())
        self.entry.focus()

    def confirm_exit(self):
        self.paused = True          # the timer waits while the popup is open
        if messagebox.askyesno("Exit game", "Leave the adventure?", parent=self.root):
            self.sound.stop()
            self.root.destroy()
        else:
            self.paused = False

    def end_buttons(self, y=590):
        self.button(330, y, "Restart", self.show_welcome, LAVENDER)
        self.button(550, y, "Exit", self.confirm_exit, PINK)

    # ---------- screens ----------
    def show_welcome(self):
        self.paused = False
        welcome = ForestLevel()
        welcome.image = "welcome.png"
        self.clear(welcome, "#f6f0a0")
        self.card(160, 80, 720, 560)
        self.text(440, 140, "THE LOST TREASURE", 30, GREEN, TITLE)
        self.text(440, 188, "An Anime Fantasy Adventure", 15, BROWN, TITLE)
        self.text(440, 250, "Welcome, traveller. Three hidden places are waiting.\nWhat is your name?", 12)
        self.input_box(315, self.start_game)
        self.message = self.text(440, 360, "", 11, "#a3384c")
        self.button(440, 405, "Start Adventure", self.start_game, width=250)
        self.button(440, 457, "How to Play", self.show_instructions, LAVENDER, 250)
        self.button(440, 509, "Exit", self.confirm_exit, PINK, 250)

    def show_instructions(self):
        self.clear(CaveLevel())
        self.card(130, 80, 750, 550)
        self.text(440, 130, "How to Play", 26, GREEN, TITLE)
        rules = ("Solve one puzzle in each of the three locations.\n\n"
                 f"You have 3 attempts and {TIME_LIMIT} seconds per attempt.\n"
                 "A wrong answer or running out of time costs one attempt.\n\n"
                 f"You have {MAX_HINTS} hints for the whole adventure.\n\n"
                 "Emerald Leaf: 10 points\nCrystal Skull: 20 points\nGolden Idol: 30 points\n\n"
                 "Press Enter or Submit Answer to reply.")
        self.text(440, 340, rules, 12)
        self.button(440, 510, "Back", self.show_welcome)

    def start_game(self):
        name = self.entry.get().strip()
        if not 1 <= len(name) <= 20:
            self.canvas.itemconfig(self.message, text="Please enter 1 to 20 characters.")
            return
        self.player = Player(name)
        self.hints_left = MAX_HINTS
        self.start_level(0)

    def start_level(self, index):
        self.index = index
        self.level = self.level_classes[index]()   # create a level object
        self.hint_used = False
        self.time_left = TIME_LIMIT
        self.show_level()

    def progress_bar(self, completed):
        for i, place in enumerate(("Forest", "Cave", "Temple")):
            x = 160 + i * 190
            colour = GOLD if i < completed else LAVENDER if i == completed else "#77728a"
            rounded(self.canvas, x, 122, x + 180, 134, 6, fill=colour)
            self.text(x + 90, 150, place, 10, CREAM)

    def treasure_display(self, y):
        for i, level_class in enumerate(self.level_classes):
            reward = level_class.reward
            found = self.player.has(reward.name)
            x = 180 + i * 180
            rounded(self.canvas, x, y - 20, x + 160, y + 20, 16, fill=GOLD if found else "#77728a")
            self.text(x + 80, y, ("✦ " if found else "? ") + (reward.name if found else "Locked"), 10)

    def show_level(self):
        self.clear(self.level, self.level.particle)
        self.card(40, 55, 840, 105, GREEN)
        self.status = self.text(440, 80, "", 11, CREAM, width=780)
        self.update_status()
        rounded(self.canvas, 140, 114, 740, 162, 16, fill=INK)
        self.progress_bar(self.index)
        self.card(100, 180, 780, 500)
        self.text(440, 212, f"Level {self.index + 1}: {self.level.name}", 18, GREEN, TITLE)
        self.text(440, 272, self.level.question, 15)
        self.input_box(345, self.submit)
        self.message = self.text(440, 403, "", 11, BROWN)
        self.button(330, 462, "Submit Answer", self.submit)
        self.hint_text = self.button(550, 462, f"Get Hint ({self.hints_left} left)",
                                     self.show_hint, LAVENDER)
        self.treasure_display(535)
        self.end_buttons()
        self.later("timer", 1000, self.tick)

    def update_status(self):
        self.canvas.itemconfig(self.status, text=(
            f"Hunter: {self.player.get_name()}     Level: {self.index + 1}/3     "
            f"Score: {self.player.get_score()}     Attempts: {self.level.get_attempts()}     "
            f"Time: {self.time_left}s"))

    def tick(self):
        if not self.paused:
            self.time_left -= 1
        if self.time_left <= 0:
            self.level.lose_attempt()
            self.effect("wrong.wav")
            if self.level.get_attempts() == 0:
                self.show_game_over()
                return
            self.time_left = TIME_LIMIT
            self.say("Time ran out and cost one attempt. The timer has restarted.")
        self.update_status()
        self.later("timer", 1000, self.tick)

    def say(self, message):
        self.canvas.itemconfig(self.message, text=message)

    def show_hint(self):
        if not self.hint_used:
            if self.hints_left == 0:
                self.say("No hints left. You can do this!")
                return
            self.hints_left -= 1
            self.hint_used = True
            self.canvas.itemconfig(self.hint_text, text=f"Get Hint ({self.hints_left} left)")
        self.say(self.level.give_hint())            # polymorphism

    def clean(self, text):
        words = text.lower().replace("-", " ").strip(" .!?").split()
        if words and words[0] in ("a", "an", "the"):
            words = words[1:]
        return " ".join(words)

    def submit(self):
        answer = self.clean(self.entry.get())
        if not any(c.isalnum() for c in answer):    # empty or symbols only
            self.say("Type an answer first. No attempt lost.")
            return
        if self.level.check_answer(answer):
            self.player.collect(self.level.reward)
            self.effect("correct.wav")
            self.show_success()
            return
        self.effect("wrong.wav")
        if self.level.get_attempts() == 0:
            self.show_game_over()
        else:
            self.say("Not quite, but don't give up. Try again!")
            self.entry.delete(0, tk.END)
            self.update_status()

    def show_success(self):
        self.clear(self.level, self.level.particle)
        reward = self.level.reward
        self.progress_bar(self.index + 1)
        self.card(160, 185, 720, 470)
        self.text(440, 235, "Correct! Wonderful work.", 24, GREEN, TITLE)
        self.text(440, 290, "✦ ◆ ✦", 34, "#b98522")
        self.text(440, 345, f"You found the {reward.name} (+{reward.points} points).", 14)
        self.text(440, 380, f"Score: {self.player.get_score()}", 13)
        if self.index < 2:
            self.button(440, 430, "Next Level", lambda: self.start_level(self.index + 1))
        else:
            self.button(440, 430, "Open Treasure Chest", self.show_victory)
        self.treasure_display(520)
        self.end_buttons()
        self.sparkle(440, 290)

    def sparkle(self, x, y, step=0, stars=None):
        if stars is None:
            stars = [(self.text(x, y, "✦", random.randint(10, 20), random.choice((GOLD, PINK, LAVENDER))),
                      random.uniform(-9, 9), random.uniform(-8, 6)) for _ in range(24)]
        for item, dx, dy in stars:
            self.canvas.move(item, dx, dy)
            if step == 24:
                self.canvas.delete(item)
        if step < 24:
            self.later("sparkle", 35, lambda: self.sparkle(x, y, step + 1, stars))

    def show_victory(self):
        self.clear(TempleLevel(), "#ffd98a")
        self.card(150, 55, 730, 205)
        self.text(440, 95, "Victory!", 32, GREEN, TITLE)
        self.text(440, 143, f"{self.player.get_name()}, you found the Lost Treasure!", 14)
        self.text(440, 177, f"Final score: {self.player.get_score()} / 60", 14, BROWN)
        self.open_chest(0)
        self.treasure_display(530)
        self.end_buttons()

    def open_chest(self, step):
        c = self.canvas
        c.delete("chest")
        lift = step * 4
        if step:
            glow(c, 440, 350, 40 + step * 6, "#fff0a8", "#9a5a66", "chest")
            for i in range(min(step, 18)):   # coins
                x, y = 350 + (i * 37) % 180, 362 - (i * 13) % 35
                c.create_oval(x - 14, y - 10, x + 14, y + 10, fill=GOLD, outline=BROWN, tags="chest")
        rounded(c, 320, 365, 560, 485, 14, fill=BROWN, outline=GOLD, width=4, tags="chest")
        rounded(c, 320, 305 - lift, 560, 372 - lift, 30, fill="#855b3f", outline=GOLD,
                width=4, tags="chest")
        c.create_rectangle(422, 372, 458, 410, fill=GOLD, outline=INK, tags="chest")
        if step < 20:
            self.later("chest", 60, lambda: self.open_chest(step + 1))
        else:
            self.sparkle(440, 340)

    def show_game_over(self):
        self.clear(CaveLevel(), LAVENDER)
        self.card(160, 130, 720, 450)
        self.text(440, 190, "Game Over", 32, GREEN, TITLE)
        self.text(440, 260, f"The answer was: {self.level.get_answer()}", 15)
        self.text(440, 320, f"Final score: {self.player.get_score()} / 60", 16, BROWN)
        self.text(440, 380, "Collected: " + self.player.get_treasures(), 12)
        self.treasure_display(520)
        self.end_buttons()


if __name__ == "__main__":
    window = tk.Tk()
    game = TreasureGame(window)
    window.mainloop()
