
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
from PIL import Image, ImageDraw, ImageTk
import pygame
import json
import math

BG = "#121212"
PANEL = "#181818"
GREEN = "#1ed760"
FG = "#ffffff"
MUTED = "#aaaaaa"

# Файл сохранения плейлиста
SAVE_DIR = Path.home() / "Melody2"
SAVE_FILE = SAVE_DIR / "playlist.json"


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
        self.playing = False
        self.volume_value = 75
        self.angle = 0
        self.disk_image = None
        self.disk_photo = None

        self.create_interface()
        self.load_settings()

        self.root.protocol("WM_DELETE_WINDOW", self.close_app)
        self.animate_disk()

    def create_interface(self):
        header = tk.Frame(self.root, bg=BG)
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
            font=("Segoe UI", 11, "bold"),
            bd=0, padx=18, pady=10,
            cursor="hand2"
        ).pack(side="right")

        main = tk.Frame(self.root, bg=BG)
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
        self.playlist.pack(
            fill="both", expand=True,
            padx=10, pady=(0, 10)
        )
        self.playlist.bind(
            "<<ListboxSelect>>", self.select_track
        )

        tk.Button(
            left, text="✖ Удалить выбранный трек",
            command=self.remove_track,
            bg="#292929", fg=FG,
            activebackground="#444444",
            font=("Segoe UI", 10),
            bd=0, pady=10,
            cursor="hand2"
        ).pack(fill="x", padx=10, pady=(0, 12))

        right = tk.Frame(main, bg=BG)
        right.pack(side="left", fill="both", expand=True)

        self.disk_canvas = tk.Canvas(
            right, width=340, height=340,
            bg=BG, highlightthickness=0
        )
        self.disk_canvas.pack(pady=(20, 10))

        self.create_disk()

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
            font=("Segoe UI", 20),
            bd=0, cursor="hand2"
        ).pack(side="left", padx=25)

        self.play_button = tk.Button(
            controls, text="▶",
            command=self.play_pause,
            bg=GREEN, fg="#000000",
            font=("Segoe UI", 18, "bold"),
            bd=0, width=3, height=1,
            cursor="hand2"
        )
        self.play_button.pack(side="left", padx=15)

        tk.Button(
            controls, text="▶|",
            command=self.next,
            bg=BG, fg=FG,
            font=("Segoe UI", 20),
            bd=0, cursor="hand2"
        ).pack(side="left", padx=25)

        bottom = tk.Frame(self.root, bg=PANEL)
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

    def create_disk(self):
        size = 340
        image = Image.new("RGB", (size, size), BG)
        draw = ImageDraw.Draw(image)

        center = size // 2

        # Внешний круг пластинки
        draw.ellipse(
            (10, 10, size - 10, size - 10),
            fill="#090909", outline="#333333", width=2
        )

        # Дорожки виниловой пластинки
        for radius in range(75, 158, 5):
            draw.ellipse(
                (
                    center - radius, center - radius,
                    center + radius, center + radius
                ),
                outline="#292929", width=1
            )

        # Центральная наклейка
        draw.ellipse(
            (center - 58, center - 58,
             center + 58, center + 58),
            fill=GREEN
        )

        draw.ellipse(
            (center - 9, center - 9,
             center + 9, center + 9),
            fill="#111111"
        )

        self.disk_image = image

    def animate_disk(self):
        if self.playing and not self.paused:
            if not pygame.mixer.music.get_busy():
                self.playing = False
                self.play_button.config(text="▶")
            else:
                self.angle = (self.angle + 4) % 360

        rotated = self.disk_image.rotate(
            self.angle, resample=Image.Resampling.BICUBIC
        )

        self.disk_photo = ImageTk.PhotoImage(rotated)
        self.disk_canvas.delete("all")
        self.disk_canvas.create_image(
            170, 170, image=self.disk_photo
        )

        self.root.after(50, self.animate_disk)

    def save_settings(self):
        try:
            SAVE_DIR.mkdir(parents=True, exist_ok=True)

            data = {
                "tracks": self.tracks,
                "volume": self.volume_value
            }

            SAVE_FILE.write_text(
                json.dumps(data, ensure_ascii=False, indent=2),
                encoding="utf-8"
            )
        except Exception as error:
            messagebox.showerror(
                "Ошибка сохранения", str(error)
            )

    def load_settings(self):
        try:
            if SAVE_FILE.exists():
                data = json.loads(
                    SAVE_FILE.read_text(encoding="utf-8")
                )

                for track in data.get("tracks", []):
                    if Path(track).is_file():
                        self.tracks.append(track)
                        self.playlist.insert(
                            "end", Path(track).stem
                        )

                self.volume_value = int(
                    data.get("volume", 75)
                )
                self.volume.set(self.volume_value)

                pygame.mixer.music.set_volume(
                    self.volume_value / 100
                )

                if self.tracks:
                    self.index = 0
                    self.playlist.selection_set(0)
                    self.show_track()

        except Exception as error:
            print("Ошибка загрузки сохранения:", error)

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
                self.playlist.insert(
                    "end", Path(file).stem
                )

        if self.index == -1 and self.tracks:
            self.index = 0
            self.playlist.selection_set(0)
            self.show_track()

        self.save_settings()

    def select_track(self, event=None):
        selection = self.playlist.curselection()

        if selection:
            self.index = selection[0]
            self.play_current()

    def show_track(self):
        if 0 <= self.index < len(self.tracks):
            path = self.tracks[self.index]
            self.song.config(text=Path(path).stem)
            self.artist.config(text="Сейчас выбрано")

    def play_pause(self):
        if not self.tracks:
            messagebox.showinfo(
                "Melody", "Сначала добавь музыку"
            )
            return

        if self.paused:
            pygame.mixer.music.unpause()
            self.paused = False
            self.playing = True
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
                pygame.mixer.music.load(
                    self.tracks[self.index]
                )
                pygame.mixer.music.play()

                self.paused = False
                self.playing = True
                self.play_button.config(text="❚❚")

                self.playlist.selection_clear(0, "end")
                self.playlist.selection_set(self.index)
                self.playlist.see(self.index)

                self.show_track()

            except Exception as error:
                messagebox.showerror(
                    "Ошибка воспроизведения", str(error)
                )

    def next(self):
        if self.tracks:
            self.index = (self.index + 1) % len(self.tracks)
            self.play_current()

    def previous(self):
        if self.tracks:
            self.index = (self.index - 1) % len(self.tracks)
            self.play_current()

    def remove_track(self):
        selection = self.playlist.curselection()

        if not selection:
            messagebox.showinfo(
                "Melody", "Сначала выбери песню в списке"
            )
            return

        remove_index = selection[0]
        name = Path(self.tracks[remove_index]).stem

        answer = messagebox.askyesno(
            "Удаление трека",
            f"Убрать «{name}» из списка?\n"
            "Файл на компьютере останется."
        )

        if not answer:
            return

        if remove_index == self.index:
            pygame.mixer.music.stop()
            self.playing = False
            self.paused = False
            self.play_button.config(text="▶")

            self.song.config(text="Добавь свою музыку")
            self.artist.config(text="Melody 2.0")

            self.index = -1

        elif remove_index < self.index:
            self.index -= 1

        self.tracks.pop(remove_index)
        self.playlist.delete(remove_index)

        if self.tracks and self.index == -1:
            self.index = 0
            self.playlist.selection_set(0)
            self.show_track()

        self.save_settings()

    def change_volume(self, value):
        self.volume_value = int(float(value))
        pygame.mixer.music.set_volume(
            self.volume_value / 100
        )
        self.save_settings()

    def close_app(self):
        self.save_settings()
        pygame.mixer.music.stop()
        pygame.mixer.quit()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = Melody(root)
    root.mainloop()
