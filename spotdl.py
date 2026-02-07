import customtkinter as ctk
from tkinter import filedialog
import yt_dlp
import threading
import os

# Set UI Theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class DownloaderApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Modern YT Downloader")
        self.geometry("700x550")
        self.configure(fg_color="#000000") # Pure Black background

        # Variables
        self.save_path = os.getcwd() # Default to current directory

        # --- UI LAYOUT ---
        self.grid_columnconfigure(0, weight=1)

        # Title
        self.label = ctk.CTkLabel(self, text="YOUTUBE TO MP3", font=("Inter", 26, "bold"), text_color="#FFFFFF")
        self.label.pack(pady=(30, 20))

        # URL Input Field
        self.url_entry = ctk.CTkEntry(self, placeholder_text="Paste Playlist Link Here...", 
                                      width=500, height=45, corner_radius=15,
                                      fg_color="#1a1a1a", border_color="#333333", text_color="white")
        self.url_entry.pack(pady=5)

        # Folder Selection Section
        self.folder_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.folder_frame.pack(pady=10)

        self.path_label = ctk.CTkLabel(self.folder_frame, text=f"Save to: ...{self.save_path[-30:]}", 
                                       text_color="#666666", font=("Inter", 11))
        self.path_label.pack(side="left", padx=10)

        self.browse_btn = ctk.CTkButton(self.folder_frame, text="SELECT FOLDER", command=self.browse_folder,
                                        width=120, height=30, corner_radius=10,
                                        fg_color="transparent", border_width=1, border_color="#FFFFFF",
                                        text_color="#FFFFFF", hover_color="#333333")
        self.browse_btn.pack(side="left")

        # Start Download Button
        self.download_btn = ctk.CTkButton(self, text="START DOWNLOAD", command=self.start_download_thread,
                                          width=200, height=50, corner_radius=15,
                                          fg_color="#FFFFFF", text_color="#000000", hover_color="#cccccc",
                                          font=("Inter", 14, "bold"))
        self.download_btn.pack(pady=20)

        # Progress Bar
        self.progress_bar = ctk.CTkProgressBar(self, width=500, height=10, corner_radius=5, 
                                               progress_color="#FFFFFF", fg_color="#333333")
        self.progress_bar.set(0)
        self.progress_bar.pack(pady=10)

        # Integrated Console
        self.console = ctk.CTkTextbox(self, width=600, height=150, corner_radius=15,
                                      fg_color="#0a0a0a", border_color="#222222", border_width=1,
                                      text_color="#888888", font=("Consolas", 12))
        self.console.pack(pady=(10, 30))
        self.console.insert("0.0", "System ready. Select a folder and paste a link to begin.\n")

    def log(self, text):
        self.console.insert("end", f"> {text}\n")
        self.console.see("end")

    def browse_folder(self):
        selected_dir = filedialog.askdirectory()
        if selected_dir:
            self.save_path = selected_dir
            # Update label to show the end of the path
            display_path = (selected_dir[:27] + '...') if len(selected_dir) > 30 else selected_dir
            self.path_label.configure(text=f"Save to: {display_path}")
            self.log(f"Path changed to: {selected_dir}")

    def progress_hook(self, d):
        if d['status'] == 'downloading':
            # Extract percentage from string like ' 10.5%'
            p_str = d.get('_percent_str', '0%').replace('%','').strip()
            try:
                self.progress_bar.set(float(p_str) / 100)
            except:
                pass
        elif d['status'] == 'finished':
            self.log("Converting file to MP3...")

    def run_download(self):
        url = self.url_entry.get().strip()
        if not url:
            self.log("Error: No URL provided.")
            return

        self.download_btn.configure(state="disabled", text="DOWNLOADING...")
        
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': f'{self.save_path}/%(title)s.%(ext)s',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'progress_hooks': [self.progress_hook],
            'quiet': True,
            'no_warnings': True
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                self.log(f"Connecting to YouTube...")
                ydl.download([url])
            self.log("SUCCESS: Playlist download complete.")
        except Exception as e:
            self.log(f"CRITICAL ERROR: {str(e)}")
        
        self.download_btn.configure(state="normal", text="START DOWNLOAD")
        self.progress_bar.set(0)

    def start_download_thread(self):
        # Threading prevents the UI from freezing during the download
        t = threading.Thread(target=self.run_download, daemon=True)
        t.start()

if __name__ == "__main__":
    app = DownloaderApp()
    app.mainloop()
