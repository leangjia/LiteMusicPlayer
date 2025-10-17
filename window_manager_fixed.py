import tkinter as tk
import json
import os


class WindowManager:
    def __init__(self):
        self.windows = {}
        self.main_window = None
        self.window_positions = {}
        self.load_window_positions()

    def load_window_positions(self):
        """加载窗口位置配置"""
        try:
            if os.path.exists('window_positions.json'):
                with open('window_positions.json', 'r', encoding='utf-8') as f:
                    self.window_positions = json.load(f)
        except:
            self.window_positions = {}

    def save_window_positions(self):
        """保存窗口位置配置"""
        try:
            with open('window_positions.json', 'w', encoding='utf-8') as f:
                json.dump(self.window_positions, f, ensure_ascii=False, indent=2)
        except:
            pass

    def create_main_window(self, title):
        """创建主播放窗口 - 固定大小，不允许调整"""
        self.main_window = tk.Tk()
        self.main_window.title(title)

        # 固定大小
        width, height = 280, 120

        # 设置位置
        if 'main' in self.window_positions:
            self.main_window.geometry(self.window_positions['main'])
        else:
            # 默认位置：屏幕中央偏左
            screen_width = self.main_window.winfo_screenwidth()
            screen_height = self.main_window.winfo_screenheight()
            x = (screen_width - (width + 400 + 50)) // 2  # 留出其他窗口空间
            y = (screen_height - (height + 300 + 50)) // 2
            self.main_window.geometry(f"{width}x{height}+{x}+{y}")

        self.main_window.minsize(width, height)
        self.main_window.resizable(False, False)  # 完全固定大小

        self.windows['main'] = self.main_window
        return self.main_window

    def create_lyrics_window(self, title="歌词秀"):
        """创建歌词秀窗口 - 允许调整宽度，固定高度"""
        lyrics_window = tk.Toplevel()
        lyrics_window.title(title)

        # 默认大小
        width, height = 400, 80

        # 设置位置
        if 'lyrics' in self.window_positions:
            lyrics_window.geometry(self.window_positions['lyrics'])
        else:
            # 默认位置：主窗口右侧
            main_x = self.main_window.winfo_x()
            main_y = self.main_window.winfo_y()
            main_width = self.main_window.winfo_width()
            lyrics_window.geometry(f"{width}x{height}+{main_x + main_width + 5}+{main_y}")

        lyrics_window.minsize(300, 60)
        lyrics_window.resizable(True, False)  # 只允许调整宽度
        lyrics_window.transient(self.main_window)

        # 歌词显示标签
        self.lyrics_label = tk.Label(
            lyrics_window,
            text="歌词秀",
            font=('微软雅黑', 12),
            bg='black',
            fg='#00FF00',
            justify='center'
        )
        self.lyrics_label.pack(expand=True, fill='both', padx=5, pady=5)

        self.windows['lyrics'] = lyrics_window

        # 绑定配置变化事件来保存位置
        lyrics_window.bind('<Configure>', lambda e: self.save_window_state('lyrics'))

        return lyrics_window, self.lyrics_label

    def create_playlist_window(self, title="播放列表"):
        """创建播放列表窗口 - 允许调整大小"""
        playlist_window = tk.Toplevel()
        playlist_window.title(title)

        # 默认大小
        width, height = 685, 300  # 280 + 5 + 400 = 685

        # 设置位置
        if 'playlist' in self.window_positions:
            playlist_window.geometry(self.window_positions['playlist'])
        else:
            # 默认位置：主窗口下方
            main_x = self.main_window.winfo_x()
            main_y = self.main_window.winfo_y()
            main_height = self.main_window.winfo_height()
            playlist_window.geometry(f"{width}x{height}+{main_x}+{main_y + main_height + 5}")

        playlist_window.minsize(400, 200)
        playlist_window.resizable(True, True)  # 允许调整大小
        playlist_window.transient(self.main_window)

        self.windows['playlist'] = playlist_window

        # 绑定配置变化事件来保存位置
        playlist_window.bind('<Configure>', lambda e: self.save_window_state('playlist'))

        return playlist_window

    def save_window_state(self, window_name):
        """保存窗口状态"""
        if window_name in self.windows:
            window = self.windows[window_name]
            if window.winfo_viewable():
                width = window.winfo_width()
                height = window.winfo_height()
                x = window.winfo_x()
                y = window.winfo_y()
                self.window_positions[window_name] = f"{width}x{height}+{x}+{y}"

    def close_all_windows(self):
        """关闭所有窗口"""
        self.save_window_positions()
        for window in self.windows.values():
            try:
                window.destroy()
            except:
                pass