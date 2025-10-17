import tkinter as tk
from tkinter import ttk
import json
import os


class WindowManager:
    def __init__(self):
        self.windows = {}
        self.main_window = None
        self.window_positions = {}
        self.magnet_distance = 15  # 磁吸距离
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

    def create_main_window(self, title, geometry="280x120"):
        """创建主播放窗口"""
        self.main_window = tk.Tk()
        self.main_window.title(title)
        self.main_window.geometry(geometry)
        self.main_window.minsize(250, 100)
        self.main_window.resizable(False, False)  # 主窗口固定大小

        # 设置默认位置或加载保存的位置
        if 'main' in self.window_positions:
            self.main_window.geometry(self.window_positions['main'])
        else:
            # 默认位置：屏幕左上角
            self.main_window.geometry("280x120+50+50")

        self.windows['main'] = self.main_window

        # 绑定窗口移动事件
        self.main_window.bind('<Configure>', lambda e: self.on_window_move('main'))

        return self.main_window

    def create_lyrics_window(self, title="歌词秀", geometry="400x80"):
        """创建歌词秀窗口"""
        lyrics_window = tk.Toplevel()
        lyrics_window.title(title)
        lyrics_window.geometry(geometry)
        lyrics_window.minsize(350, 60)
        lyrics_window.resizable(True, False)  # 允许调整宽度，固定高度
        lyrics_window.transient(self.main_window)

        # 设置位置
        if 'lyrics' in self.window_positions:
            lyrics_window.geometry(self.window_positions['lyrics'])
        else:
            # 默认位置：主窗口下方
            main_x = self.main_window.winfo_x()
            main_y = self.main_window.winfo_y()
            main_height = self.main_window.winfo_height()
            lyrics_window.geometry(f"400x80+{main_x}+{main_y + main_height + 10}")

        # 歌词显示标签 - 支持滚动显示
        self.lyrics_label = tk.Label(
            lyrics_window,
            text="歌词秀",
            font=('微软雅黑', 12),
            bg='black',
            fg='#00FF00',
            width=50,
            height=3,
            justify='center'
        )
        self.lyrics_label.pack(expand=True, fill='both', padx=5, pady=5)

        self.windows['lyrics'] = lyrics_window

        # 绑定窗口移动事件
        lyrics_window.bind('<Configure>', lambda e: self.on_window_move('lyrics'))

        return lyrics_window, self.lyrics_label

    def create_playlist_window(self, title="播放列表", geometry="280x300"):
        """创建播放列表窗口"""
        playlist_window = tk.Toplevel()
        playlist_window.title(title)
        playlist_window.geometry(geometry)
        playlist_window.minsize(250, 200)
        playlist_window.resizable(True, True)
        playlist_window.transient(self.main_window)

        # 设置位置
        if 'playlist' in self.window_positions:
            playlist_window.geometry(self.window_positions['playlist'])
        else:
            # 默认位置：主窗口右侧
            main_x = self.main_window.winfo_x()
            main_y = self.main_window.winfo_y()
            main_width = self.main_window.winfo_width()
            playlist_window.geometry(f"280x300+{main_x + main_width + 10}+{main_y}")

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

        clear_btn = tk.Button(btn_frame, text="清空", width=8)
        clear_btn.pack(side='left', padx=2)

        # 播放列表
        listbox_frame = tk.Frame(main_frame)
        listbox_frame.pack(fill='both', expand=True)

        listbox = tk.Listbox(listbox_frame)
        listbox.pack(fill='both', expand=True)

        # 滚动条
        scrollbar = tk.Scrollbar(listbox)
        scrollbar.pack(side='right', fill='y')
        listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=listbox.yview)

        self.windows['playlist'] = playlist_window

        # 绑定窗口移动事件
        playlist_window.bind('<Configure>', lambda e: self.on_window_move('playlist'))

        return playlist_window, listbox, add_btn, remove_btn, clear_btn

    def on_window_move(self, window_name):
        """窗口移动时的磁吸效果"""
        if window_name not in self.windows:
            return

        current_window = self.windows[window_name]

        # 获取当前窗口位置和大小
        x = current_window.winfo_x()
        y = current_window.winfo_y()
        width = current_window.winfo_width()
        height = current_window.winfo_height()

        new_x, new_y = x, y
        moved = False

        # 检查与其他窗口的磁吸
        for other_name, other_window in self.windows.items():
            if other_name == window_name:
                continue

            if other_window.winfo_viewable():  # 只检查可见窗口
                other_x = other_window.winfo_x()
                other_y = other_window.winfo_y()
                other_width = other_window.winfo_width()
                other_height = other_window.winfo_height()

                # 检查水平对齐磁吸
                if abs(x - other_x) < self.magnet_distance:
                    new_x = other_x
                    moved = True
                elif abs((x + width) - (other_x + other_width)) < self.magnet_distance:
                    new_x = other_x + other_width - width
                    moved = True
                elif abs(x - (other_x + other_width)) < self.magnet_distance:
                    new_x = other_x + other_width
                    moved = True
                elif abs((x + width) - other_x) < self.magnet_distance:
                    new_x = other_x - width
                    moved = True

                # 检查垂直对齐磁吸
                if abs(y - other_y) < self.magnet_distance:
                    new_y = other_y
                    moved = True
                elif abs((y + height) - (other_y + other_height)) < self.magnet_distance:
                    new_y = other_y + other_height - height
                    moved = True
                elif abs(y - (other_y + other_height)) < self.magnet_distance:
                    new_y = other_y + other_height
                    moved = True
                elif abs((y + height) - other_y) < self.magnet_distance:
                    new_y = other_y - height
                    moved = True

        # 检查屏幕边缘磁吸
        screen_width = current_window.winfo_screenwidth()
        screen_height = current_window.winfo_screenheight()

        if abs(x) < self.magnet_distance:
            new_x = 0
            moved = True
        elif abs(x + width - screen_width) < self.magnet_distance:
            new_x = screen_width - width
            moved = True

        if abs(y) < self.magnet_distance:
            new_y = 0
            moved = True
        elif abs(y + height - screen_height) < self.magnet_distance:
            new_y = screen_height - height
            moved = True

        # 如果需要移动，更新窗口位置
        if moved and (new_x != x or new_y != y):
            current_window.geometry(f"{width}x{height}+{new_x}+{new_y}")

        # 保存窗口位置
        self.window_positions[window_name] = f"{width}x{height}+{new_x}+{new_y}"

    def arrange_windows(self):
        """自动排列窗口"""
        screen_width = self.main_window.winfo_screenwidth()
        screen_height = self.main_window.winfo_screenheight()

        # 主窗口位置
        main_x = 50
        main_y = 50
        self.main_window.geometry(f"280x120+{main_x}+{main_y}")

        # 歌词窗口位置（主窗口下方）
        lyrics_x = main_x
        lyrics_y = main_y + 120 + 10
        if 'lyrics' in self.windows:
            self.windows['lyrics'].geometry(f"400x80+{lyrics_x}+{lyrics_y}")

        # 播放列表位置（主窗口右侧）
        playlist_x = main_x + 280 + 10
        playlist_y = main_y
        if 'playlist' in self.windows:
            self.windows['playlist'].geometry(f"280x300+{playlist_x}+{playlist_y}")

    def set_window_on_top(self, window_name, on_top=True):
        """设置窗口置顶"""
        if window_name in self.windows:
            self.windows[window_name].attributes('-topmost', on_top)

    def close_all_windows(self):
        """关闭所有窗口"""
        self.save_window_positions()
        for window in self.windows.values():
            try:
                window.destroy()
            except:
                pass