import tkinter as tk
from tkinter import ttk


class WindowManager:
    def __init__(self):
        self.windows = {}
        self.main_window = None

    def create_main_window(self, title, geometry="300x150"):
        """创建主播放窗口"""
        self.main_window = tk.Tk()
        self.main_window.title(title)
        self.main_window.geometry(geometry)
        self.main_window.minsize(250, 120)

        # 设置窗口图标（可选）
        # self.main_window.iconbitmap('icon.ico')

        self.windows['main'] = self.main_window
        return self.main_window

    def create_lyrics_window(self, title="歌词秀", geometry="400x100"):
        """创建歌词秀窗口"""
        lyrics_window = tk.Toplevel()
        lyrics_window.title(title)
        lyrics_window.geometry(geometry)
        lyrics_window.minsize(350, 80)
        lyrics_window.transient(self.main_window)  # 设置为主窗口的临时窗口

        # 歌词显示标签
        lyrics_label = tk.Label(
            lyrics_window,
            text="歌词秀",
            font=('微软雅黑', 12),
            bg='black',
            fg='#00FF00',
            width=50,
            height=3
        )
        lyrics_label.pack(expand=True, fill='both', padx=5, pady=5)

        self.windows['lyrics'] = lyrics_window
        return lyrics_window, lyrics_label

    def create_playlist_window(self, title="播放列表", geometry="300x400"):
        """创建播放列表窗口"""
        playlist_window = tk.Toplevel()
        playlist_window.title(title)
        playlist_window.geometry(geometry)
        playlist_window.minsize(250, 300)
        playlist_window.transient(self.main_window)

        # 播放列表框架
        main_frame = tk.Frame(playlist_window)
        main_frame.pack(fill='both', expand=True, padx=5, pady=5)

        # 按钮框架
        btn_frame = tk.Frame(main_frame)
        btn_frame.pack(fill='x', pady=5)

        add_btn = tk.Button(btn_frame, text="添加", width=8)
        add_btn.pack(side='left', padx=2)

        remove_btn = tk.Button(btn_frame, text="删除", width=8)
        remove_btn.pack(side='left', padx=2)

        # 播放列表
        listbox = tk.Listbox(main_frame)
        listbox.pack(fill='both', expand=True)

        self.windows['playlist'] = playlist_window
        return playlist_window, listbox, add_btn, remove_btn

    def set_window_on_top(self, window_name, on_top=True):
        """设置窗口置顶"""
        if window_name in self.windows:
            self.windows[window_name].attributes('-topmost', on_top)

    def close_all_windows(self):
        """关闭所有窗口"""
        for window in self.windows.values():
            try:
                window.destroy()
            except:
                pass