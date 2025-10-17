import tkinter as tk
import json
import os


class WindowManager:
    def __init__(self):
        self.windows = {}
        self.main_window = None
        self.window_positions = {}
        self.magnet_distance = 15  # 磁吸距离
        self.is_dragging = False
        self.drag_start_pos = None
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
        """创建主播放窗口"""
        self.main_window = tk.Tk()
        self.main_window.title(title)
        self.main_window.configure(bg='#2D2D2D')

        # 设置窗口样式
        width, height = 300, 150

        if 'main' in self.window_positions:
            self.main_window.geometry(self.window_positions['main'])
        else:
            screen_width = self.main_window.winfo_screenwidth()
            screen_height = self.main_window.winfo_screenheight()
            x = (screen_width - (width + 400 + 50)) // 2
            y = (screen_height - (height + 300 + 50)) // 2
            self.main_window.geometry(f"{width}x{height}+{x}+{y}")

        self.main_window.minsize(280, 130)
        self.main_window.resizable(False, False)
        self.main_window.overrideredirect(False)  # 保留标题栏

        # 绑定窗口移动事件
        self.main_window.bind('<Configure>', self.on_window_configure)

        self.windows['main'] = self.main_window
        return self.main_window

    def create_lyrics_window(self, title="歌词秀"):
        """创建歌词秀窗口"""
        lyrics_window = tk.Toplevel()
        lyrics_window.title(title)
        lyrics_window.configure(bg='#1E1E1E')

        width, height = 450, 120

        if 'lyrics' in self.window_positions:
            lyrics_window.geometry(self.window_positions['lyrics'])
        else:
            main_x = self.main_window.winfo_x()
            main_y = self.main_window.winfo_y()
            main_width = self.main_window.winfo_width()
            lyrics_window.geometry(f"{width}x{height}+{main_x + main_width + 5}+{main_y}")

        lyrics_window.minsize(350, 80)
        lyrics_window.resizable(True, True)  # 允许调整大小
        lyrics_window.transient(self.main_window)

        # 歌词显示标签 - 使用更美观的样式
        self.lyrics_label = tk.Label(
            lyrics_window,
            text="歌词秀",
            font=('微软雅黑', 12, 'bold'),
            bg='#000000',
            fg='#00FF00',
            justify='center',
            relief='flat'
        )
        self.lyrics_label.pack(expand=True, fill='both', padx=2, pady=2)

        self.windows['lyrics'] = lyrics_window

        # 绑定窗口事件
        lyrics_window.bind('<Configure>', self.on_window_configure)

        return lyrics_window, self.lyrics_label

    def create_playlist_window(self, title="播放列表"):
        """创建播放列表窗口"""
        playlist_window = tk.Toplevel()
        playlist_window.title(title)
        playlist_window.configure(bg='#2D2D2D')

        width, height = 300, 400

        if 'playlist' in self.window_positions:
            playlist_window.geometry(self.window_positions['playlist'])
        else:
            main_x = self.main_window.winfo_x()
            main_y = self.main_window.winfo_y()
            main_height = self.main_window.winfo_height()
            playlist_window.geometry(f"{width}x{height}+{main_x}+{main_y + main_height + 5}")

        playlist_window.minsize(250, 300)
        playlist_window.resizable(True, True)
        playlist_window.transient(self.main_window)

        self.windows['playlist'] = playlist_window

        # 绑定窗口事件
        playlist_window.bind('<Configure>', self.on_window_configure)

        return playlist_window

    def on_window_configure(self, event):
        """窗口配置变化事件 - 实现磁吸效果"""
        if self.is_dragging:
            return

        widget = event.widget
        window_name = None

        # 确定是哪个窗口
        for name, win in self.windows.items():
            if win == widget:
                window_name = name
                break

        if not window_name:
            return

        self.is_dragging = True

        # 获取当前窗口信息
        current_x = widget.winfo_x()
        current_y = widget.winfo_y()
        current_width = widget.winfo_width()
        current_height = widget.winfo_height()

        new_x, new_y = current_x, current_y
        moved = False

        # 检查与其他窗口的磁吸
        for other_name, other_window in self.windows.items():
            if other_name == window_name or not other_window.winfo_viewable():
                continue

            other_x = other_window.winfo_x()
            other_y = other_window.winfo_y()
            other_width = other_window.winfo_width()
            other_height = other_window.winfo_height()

            # 水平磁吸检查
            if (abs(current_x - other_x) < self.magnet_distance or
                    abs((current_x + current_width) - (other_x + other_width)) < self.magnet_distance or
                    abs(current_x - (other_x + other_width)) < self.magnet_distance or
                    abs((current_x + current_width) - other_x) < self.magnet_distance):

                # 对齐到其他窗口
                if window_name == 'lyrics' and other_name == 'main':
                    new_x = other_x + other_width + 5
                    new_y = other_y
                    moved = True
                elif window_name == 'playlist' and other_name == 'main':
                    new_x = other_x
                    new_y = other_y + other_height + 5
                    moved = True
                elif window_name == 'main':
                    if other_name == 'lyrics':
                        new_x = other_x - current_width - 5
                        new_y = other_y
                        moved = True
                    elif other_name == 'playlist':
                        new_x = other_x
                        new_y = other_y - current_height - 5
                        moved = True

        # 屏幕边缘磁吸
        screen_width = widget.winfo_screenwidth()
        screen_height = widget.winfo_screenheight()

        if abs(current_x) < self.magnet_distance:
            new_x = 0
            moved = True
        elif abs(current_x + current_width - screen_width) < self.magnet_distance:
            new_x = screen_width - current_width
            moved = True

        if abs(current_y) < self.magnet_distance:
            new_y = 0
            moved = True
        elif abs(current_y + current_height - screen_height) < self.magnet_distance:
            new_y = screen_height - current_height
            moved = True

        # 应用磁吸效果
        if moved and (new_x != current_x or new_y != current_y):
            widget.geometry(f"{current_width}x{current_height}+{new_x}+{new_y}")

        # 保存窗口位置
        self.window_positions[window_name] = f"{current_width}x{current_height}+{new_x}+{new_y}"

        self.is_dragging = False

    def arrange_windows_classic(self):
        """经典排列方式 - 主窗口和歌词窗口水平，播放列表在下方"""
        self.is_dragging = True

        screen_width = self.main_window.winfo_screenwidth()
        screen_height = self.main_window.winfo_screenheight()

        # 计算居中位置
        total_width = 300 + 5 + 450  # 主窗口 + 间距 + 歌词窗口
        start_x = (screen_width - total_width) // 2
        start_y = (screen_height - 150 - 5 - 400) // 2  # 主窗口高度 + 间距 + 播放列表高度

        # 设置主窗口
        self.main_window.geometry(f"300x150+{start_x}+{start_y}")

        # 设置歌词窗口
        if 'lyrics' in self.windows:
            self.windows['lyrics'].geometry(f"450x120+{start_x + 300 + 5}+{start_y}")

        # 设置播放列表
        if 'playlist' in self.windows:
            self.windows['playlist'].geometry(f"{total_width}x400+{start_x}+{start_y + 150 + 5}")

        self.is_dragging = False

    def close_all_windows(self):
        """关闭所有窗口"""
        self.save_window_positions()
        for window in self.windows.values():
            try:
                window.destroy()
            except:
                pass