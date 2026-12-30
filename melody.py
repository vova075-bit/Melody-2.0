
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
from PIL import Image, ImageTk
from mutagen import File as MutagenFile
import pygame
import io

BG = "#121212"
PANEL = "#181818"
GREEN = "#1ed760"
FG = "#ffffff"
MUTED = "#aaaaaa"


class Melody:
    def __init__(self, root):
        self.root = root
        self.root.title("Melody 2.0")
        self.root.geometry("1050x720")
        self.root.minsize(850, 600)
        self.root.configure(bg=BG)

        pygame.mixer.init()

        self.tracks = []
        self.index = -1
        self.paused = False
        self.cover_image = None

        header = tk.Frame(root, bg=BG)
        header.pack(fill="x", padx=25, pady=18)

        tk.Label(
            header, text="Melody",
            bg=BG, fg=GREEN,
            font=("Segoe UI", 30, "bold")
        ).pack(side="left")

        tk.Button(
            header, text="+ Добавить музыку",
            command=self.add_music,
            bg=GREEN, fg="#000000",
            activebackground="#1fbd59",
            font=("Segoe UI", 11, "bold"),
            bd=0, padx=18, pady=10,
            cursor="hand2"
        ).pack(side="right")

        main = tk.Frame(root, bg=BG)
        main.pack(fill="both", expand=True, padx=25, pady=10)

        left = tk.Frame(main, bg=PANEL, width=320)
        left.pack(side="left", fill="y", padx=(0, 18))
        left.pack_propagate(False)

        tk.Label(
            left, text="ТВОЯ МУЗЫКА",
            bg=PANEL, fg=FG,
            font=("Segoe UI", 14, "bold")
        ).pack(anchor="w", padx=18, pady=18)

        self.playlist = tk.Listbox(
            left,
            bg=PANEL, fg=FG,
            selectbackground=GREEN,
            selectforeground="#000000",
            font=("Segoe UI", 11),
            bd=0, highlightthickness=0,
            activestyle="none"
        )
        self.playlist.pack(fill="both", expand=True, padx=10, pady=(0, 15))
        self.playlist.bind("<<ListboxSelect>>", self.select_track)

        right = tk.Frame(main, bg=BG)
        right.pack(side="left", fill="both", expand=True)

        self.cover = tk.Label(
            right, text="♫",
            bg=PANEL, fg="#777777",
            font=("Segoe UI", 100),
            width=8, height=4
        )
        self.cover.pack(pady=(35, 20))

        self.song = tk.Label(
            right, text="Добавь свою музыку",
            bg=BG, fg=FG,
            font=("Segoe UI", 20, "bold")
        )
        self.song.pack(pady=8)

        self.artist = tk.Label(
            right, text="Melody 2.0",
            bg=BG, fg=MUTED,
            font=("Segoe UI", 11)
        )
        self.artist.pack()

        controls = tk.Frame(right, bg=BG)
        controls.pack(pady=25)

        tk.Button(
            controls, text="◀",
            command=self.previous,
            bg=BG, fg=FG,
            activebackground=BG,
            activeforeground=GREEN,
            font=("Segoe UI", 20),
            bd=0, cursor="hand2"
        ).pack(side="left", padx=25)

        self.play_button = tk.Button(
            controls, text="▶",
            command=self.play_pause,
            bg=GREEN, fg="#000000",
            activebackground="#1fbd59",
            font=("Segoe UI", 18, "bold"),
            bd=0, width=3, height=1,
            cursor="hand2"
        )
        self.play_button.pack(side="left", padx=15)

        tk.Button(
            controls, text="▶|",
            command=self.next,
            bg=BG, fg=FG,
            activebackground=BG,
            activeforeground=GREEN,
            font=("Segoe UI", 20),
            bd=0, cursor="hand2"
        ).pack(side="left", padx=25)

        bottom = tk.Frame(root, bg=PANEL)
        bottom.pack(fill="x", side="bottom")

        tk.Label(
            bottom, text="Громкость",
            bg=PANEL, fg=MUTED,
            font=("Segoe UI", 10)
        ).pack(side="left", padx=(25, 8), pady=12)

        self.volume = tk.Scale(
            bottom, from_=0, to=100,
            orient="horizontal",
            command=self.change_volume,
            bg=PANEL, fg=FG,
            troughcolor="#555555",
            activebackground=GREEN,
            highlightthickness=0,
            bd=0, length=180
        )
        self.volume.set(75)
        self.volume.pack(side="left", pady=5)

        pygame.mixer.music.set_volume(0.75)

    def add_music(self):
        files = filedialog.askopenfilenames(
            filetypes=[
                ("Музыка", "*.mp3 *.wav *.ogg *.flac"),
                ("Все файлы", "*.*")
            ]
        )

        for file in files:
            if file not in self.tracks:
                self.tracks.append(file)
                self.playlist.insert("end", Path(file).stem)

        if self.index == -1 and self.tracks:
            self.index = 0
            self.playlist.selection_set(0)
            self.show_track()

    def select_track(self, event=None):
        selection = self.playlist.curselection()
        if selection:
            self.index = selection[0]
            self.play_current()

    def show_track(self):
        if not (0 <= self.index < len(self.tracks)):
            return

        path = self.tracks[self.index]
        self.song.config(text=Path(path).stem)
        self.artist.config(text="Сейчас выбрано")

        self.cover.config(image="", text="♫")
        self.cover_image = None

        try:
            audio = MutagenFile(path)
            artwork = None

            if audio:
                tags = audio.tags

                if tags:
                    for tag in tags.values():
                        if hasattr(tag, "data") and isinstance(tag.data, bytes):
                            artwork = tag.data
                            break

                if not artwork and hasattr(audio, "pictures"):
                    pictures = audio.pictures
                    if pictures:
                        artwork = pictures[0].data

            if artwork:
                image = Image.open(io.BytesIO(artwork))
                image.thumbnail((330, 330))
                self.cover_image = ImageTk.PhotoImage(image)
                self.cover.config(image=self.cover_image, text="")
        except Exception:
            pass

    def play_pause(self):
        if not self.tracks:
            messagebox.showinfo("Melody", "Сначала добавь музыку")
            return

        if self.paused:
            pygame.mixer.music.unpause()
            self.paused = False
            self.play_button.config(text="❚❚")
        elif pygame.mixer.music.get_busy():
            pygame.mixer.music.pause()
            self.paused = True
            self.play_button.config(text="▶")
        else:
            self.play_current()

    def play_current(self):
        if 0 <= self.index < len(self.tracks):
            try:
                pygame.mixer.music.load(self.tracks[self.index])
                pygame.mixer.music.play()
                self.paused = False
                self.play_button.config(text="❚❚")
                self.playlist.selection_clear(0, "end")
                self.playlist.selection_set(self.index)
                self.playlist.see(self.index)
                self.show_track()
            except Exception as error:
                messagebox.showerror("Ошибка воспроизведения", str(error))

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
