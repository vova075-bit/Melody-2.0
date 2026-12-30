
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
import pygame

BG = "#080808"
FG = "#ffffff"
MUTED = "#888888"

class Melody:
    def __init__(self, root):
        self.root = root
        self.root.title("Melody 2.0")
        self.root.geometry("950x650")
        self.root.configure(bg=BG)

        pygame.mixer.init()
        self.tracks = []
        self.index = -1
        self.paused = False

        self.title = tk.Label(
            root, text="Melody",
            bg=BG, fg=FG,
            font=("Segoe UI", 30, "bold")
        )
        self.title.pack(pady=25)

        self.cover = tk.Label(
            root, text="♫",
            bg="#181818", fg="#777777",
            font=("Segoe UI", 90),
            width=8, height=4
        )
        self.cover.pack(pady=10)

        self.song = tk.Label(
            root, text="Добавь свою музыку",
            bg=BG, fg=FG,
            font=("Segoe UI", 17)
        )
        self.song.pack(pady=12)

        controls = tk.Frame(root, bg=BG)
        controls.pack(pady=15)

        tk.Button(
            controls, text="◀",
            command=self.previous,
            font=("Segoe UI", 18),
            bg=BG, fg=FG, bd=0
        ).pack(side="left", padx=20)

        tk.Button(
            controls, text="▶ / ❚❚",
            command=self.play_pause,
            font=("Segoe UI", 20),
            bg=BG, fg=FG, bd=0
        ).pack(side="left", padx=20)

        tk.Button(
            controls, text="▶",
            command=self.next,
            font=("Segoe UI", 18),
            bg=BG, fg=FG, bd=0
        ).pack(side="left", padx=20)

        tk.Button(
            root, text="＋ ДОБАВИТЬ МУЗЫКУ",
            command=self.add_music,
            bg="#222222", fg=FG,
            font=("Segoe UI", 11, "bold"),
            bd=0, padx=25, pady=12
        ).pack(pady=15)

        self.volume = tk.Scale(
            root, from_=0, to=100,
            orient="horizontal",
            command=self.change_volume,
            bg=BG, fg=FG,
            troughcolor="#444444",
            highlightthickness=0
        )
        self.volume.set(75)
        self.volume.pack()

    def add_music(self):
        files = filedialog.askopenfilenames(
            filetypes=[
                ("Музыка", "*.mp3 *.wav *.ogg"),
                ("Все файлы", "*.*")
            ]
        )
        for file in files:
            if file not in self.tracks:
                self.tracks.append(file)

        if self.index == -1 and self.tracks:
            self.index = 0
            self.show_track()

    def show_track(self):
        if self.index >= 0 and self.index < len(self.tracks):
            self.song.config(text=Path(self.tracks[self.index]).stem)

    def play_pause(self):
        if not self.tracks:
            messagebox.showinfo("Melody", "Сначала добавь музыку")
            return

        if self.paused:
            pygame.mixer.music.unpause()
            self.paused = False
        elif pygame.mixer.music.get_busy():
            pygame.mixer.music.pause()
            self.paused = True
        else:
            self.play_current()

    def play_current(self):
        if 0 <= self.index < len(self.tracks):
            try:
                pygame.mixer.music.load(self.tracks[self.index])
                pygame.mixer.music.play()
                self.paused = False
                self.show_track()
            except Exception as error:
                messagebox.showerror("Ошибка", str(error))

    def next(self):
        if self.tracks:
            self.index = (self.index + 1) % len(self.tracks)
            self.play_current()

    def previous(self):
        if self.tracks:
            self.index = (self.index - 1) % len(self.tracks)
            self.play_current()

    def change_volume(self, value):
        pygame.mixer.music.set_volume(float(value) / 100)

if __name__ == "__main__":
    root = tk.Tk()
    app = Melody(root)
    root.mainloop()
