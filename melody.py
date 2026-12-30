import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
import pygame
import json
import miniaudio
import math
import multiprocessing

BG = "#121212"
PANEL = "#181818"
GREEN = "#1ed760"
FG = "#ffffff"
MUTED = "#aaaaaa"

SAVE_DIR = Path.home() / "Melody2"
SAVE_FILE = SAVE_DIR / "playlist.json"


def run_soundcloud_window():
    import webview

    webview.create_window(
        "SoundCloud — Melody 2.0",
        "https://soundcloud.com",
        width=1100,
        height=750,
        min_size=(800, 550)
    )
    webview.start(gui="edgechromium")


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
        self.wave_data = []
        self.wave_time = 0
        self.track_finished_handled = False
        self.soundcloud_process = None

        self.create_interface()
        self.load_settings()

        self.root.protocol("WM_DELETE_WINDOW", self.close_app)
        self.update_wave()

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

        tk.Button(
            header, text="♫ SoundCloud",
            command=self.open_soundcloud,
            bg="#292929", fg=FG,
            font=("Segoe UI", 11, "bold"),
            bd=0, padx=18, pady=10,
            cursor="hand2"
        ).pack(side="right", padx=(0, 10))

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
            font=("Segoe UI", 10),
            bd=0, pady=10,
            cursor="hand2"
        ).pack(fill="x", padx=10, pady=(0, 12))

        right = tk.Frame(main, bg=BG)
        right.pack(side="left", fill="both", expand=True)

        tk.Label(
            right, text="NOW PLAYING",
            bg=BG, fg=GREEN,
            font=("Segoe UI", 11, "bold")
        ).pack(pady=(65, 12))

        self.wave_canvas = tk.Canvas(
            right, width=600, height=240,
            bg=BG, highlightthickness=0
        )
        self.wave_canvas.pack(
            fill="x", padx=10, pady=10
        )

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
        controls.pack(pady=30)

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

    def prepare_wave(self, path):
        self.wave_data = []

        try:
            audio = miniaudio.decode_file(
                path,
                output_format=miniaudio.SampleFormat.SIGNED16
            )

            samples = audio.samples
            channels = audio.nchannels
            sample_rate = audio.sample_rate

            samples_per_point = max(
                channels, int(sample_rate * channels * 0.02)
            )
            samples_per_point -= samples_per_point % channels

            for start in range(
                0, len(samples), samples_per_point
            ):
                chunk = samples[start:start + samples_per_point]

                if not chunk:
                    continue

                amplitude = sum(
                    abs(float(value)) for value in chunk
                ) / len(chunk) / 32768.0

                self.wave_data.append(
                    min(1.0, amplitude * 3.5)
                )

        except Exception as error:
            print("Ошибка анализа музыки:", error)
            self.wave_data = []

    def update_wave(self):
        self.wave_canvas.delete("all")

        width = max(
            self.wave_canvas.winfo_width(), 300
        )
        height = 220
        center = height // 2

        self.wave_canvas.config(height=height)

        if self.playing and not self.paused:
            position = pygame.mixer.music.get_pos()

            if position >= 0 and self.wave_data:
                current = int(position / 20)
                self.wave_time += 0.04

                points = []
                count = 100

                for i in range(count):
                    x = i * width / (count - 1)

                    data_index = (
                        current + i - count // 2
                    )

                    if 0 <= data_index < len(self.wave_data):
                        amplitude = self.wave_data[data_index]
                    else:
                        amplitude = 0.015

                    envelope = math.sin(
                        math.pi * i / (count - 1)
                    )

                    y = center + (
                        math.sin(i * 0.19 + self.wave_time)
                        * amplitude * envelope * 90
                    )

                    points.extend([x, y])

                if len(points) >= 4:
                    self.wave_canvas.create_line(
                        *points,
                        fill=GREEN,
                        width=3,
                        smooth=True
                    )

                self.wave_canvas.create_line(
                    0, center, width, center,
                    fill="#333333", width=1
                )

            elif not self.wave_data:
                self.wave_canvas.create_text(
                    width / 2, center,
                    text="Не удалось проанализировать аудио",
                    fill=MUTED,
                    font=("Segoe UI", 10)
                )

            if not pygame.mixer.music.get_busy():
                self.playing = False
                self.play_button.config(text="▶")

                if not self.track_finished_handled:
                    self.track_finished_handled = True
                    if self.tracks:
                        self.root.after(150, self.next)

        else:
            self.wave_canvas.create_line(
                0, center, width, center,
                fill="#333333", width=1
            )

            self.wave_canvas.create_text(
                width / 2, center - 25,
                text="♫",
                fill=GREEN,
                font=("Segoe UI", 32)
            )

        self.root.after(40, self.update_wave)

    def save_settings(self):
        try:
            SAVE_DIR.mkdir(parents=True, exist_ok=True)

            data = {
                "tracks": self.tracks,
                "volume": self.volume_value
            }

            SAVE_FILE.write_text(
                json.dumps(
                    data, ensure_ascii=False, indent=2
                ),
                encoding="utf-8"
            )

        except Exception as error:
            print("Ошибка сохранения:", error)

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
            print("Ошибка загрузки:", error)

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
                path = self.tracks[self.index]

                self.prepare_wave(path)

                pygame.mixer.music.load(path)
                pygame.mixer.music.play()

                self.track_finished_handled = False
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
                "Melody", "Сначала выбери песню"
            )
            return

        remove_index = selection[0]
        name = Path(self.tracks[remove_index]).stem

        if not messagebox.askyesno(
            "Удаление трека",
            f"Убрать «{name}» из списка?\n"
            "Файл на компьютере останется."
        ):
            return

        if remove_index == self.index:
            pygame.mixer.music.stop()
            self.playing = False
            self.paused = False
            self.play_button.config(text="▶")
            self.wave_data = []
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

    def open_soundcloud(self):
        if self.soundcloud_process is not None:
            if self.soundcloud_process.is_alive():
                self.soundcloud_process.join(timeout=0)
                return

        try:
            self.soundcloud_process = multiprocessing.Process(
                target=run_soundcloud_window,
                name="MelodySoundCloud"
            )
            self.soundcloud_process.start()
        except Exception as error:
            messagebox.showerror(
                "SoundCloud",
                "Не удалось открыть SoundCloud.\n" + str(error)
            )

    def change_volume(self, value):
        self.volume_value = int(float(value))
        pygame.mixer.music.set_volume(
            self.volume_value / 100
        )
        self.save_settings()

    def close_app(self):
        self.save_settings()

        if self.soundcloud_process is not None and self.soundcloud_process.is_alive():
            self.soundcloud_process.terminate()
            self.soundcloud_process.join(timeout=2)

        pygame.mixer.music.stop()
        pygame.mixer.quit()
        self.root.destroy()


if __name__ == "__main__":
    multiprocessing.freeze_support()
    root = tk.Tk()
    app = Melody(root)
    root.mainloop()
