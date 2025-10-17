import tkinter as tk
from tkinter import filedialog, messagebox
import os
import json
from player_core import PlayerCore
from lyrics_manager import LyricsManager
from window_manager_fixed import WindowManager


class LiteMusicPlayer:
    def __init__(self):
        # 初始化核心组件
        self.player = PlayerCore()
        self.lyrics_manager = LyricsManager()
        self.window_manager = WindowManager()

        # 创建分体窗口
        self.create_windows()

        # 初始化状态
        self.playlist = []
        self.current_index = -1
        self.current_file_info = {}
        self.current_time = 0

        # 加载配置
        self.load_config()

        # 开始UI更新
        self.start_ui_update()

    def create_windows(self):
        """创建所有分体窗口"""
        # 主播放窗口 - 首先创建并固定
        self.main_window = self.window_manager.create_main_window("悦音轻听 - 主窗口")
        self.setup_main_window()

        # 歌词秀窗口 - 其次创建，在主窗口右侧
        self.lyrics_window, self.lyrics_label = self.window_manager.create_lyrics_window()
        self.setup_lyrics_window()

        # 播放列表窗口 - 最后创建，在主窗口下方
        self.playlist_window = self.window_manager.create_playlist_window()
        self.setup_playlist_window()

        # 设置关闭事件
        self.setup_close_events()

    def setup_main_window(self):
        """设置主播放窗口"""
        # 使用经典布局
        control_frame = tk.Frame(self.main_window)
        control_frame.pack(fill='x', padx=5, pady=5)

        # 播放控制按钮
        self.prev_btn = tk.Button(control_frame, text="◀◀", command=self.play_previous, width=4)
        self.prev_btn.pack(side='left', padx=2)

        self.play_btn = tk.Button(control_frame, text="▶", command=self.toggle_play_pause, width=4)
        self.play_btn.pack(side='left', padx=2)

        self.next_btn = tk.Button(control_frame, text="▶▶", command=self.play_next, width=4)
        self.next_btn.pack(side='left', padx=2)

        self.stop_btn = tk.Button(control_frame, text="■", command=self.stop_playback, width=4)
        self.stop_btn.pack(side='left', padx=2)

        # 进度条
        progress_frame = tk.Frame(self.main_window)
        progress_frame.pack(fill='x', padx=5, pady=2)

        self.time_label = tk.Label(progress_frame, text="00:00 / 00:00", font=('Arial', 8))
        self.time_label.pack(anchor='w')

        self.progress_var = tk.DoubleVar()
        self.progress_bar = tk.Scale(
            progress_frame,
            from_=0,
            to=100,
            orient='horizontal',
            variable=self.progress_var,
            command=self.on_progress_drag,
            showvalue=False,
            length=270
        )
        self.progress_bar.pack(fill='x', pady=2)

        # 音量控制
        volume_frame = tk.Frame(self.main_window)
        volume_frame.pack(fill='x', padx=5, pady=2)

        tk.Label(volume_frame, text="音量:").pack(side='left')
        self.volume_var = tk.IntVar(value=80)
        self.volume_scale = tk.Scale(
            volume_frame,
            from_=0,
            to=100,
            orient='horizontal',
            variable=self.volume_var,
            command=self.on_volume_change,
            length=150,
            showvalue=False
        )
        self.volume_scale.pack(side='left')

        self.volume_label = tk.Label(volume_frame, text="80", width=3)
        self.volume_label.pack(side='left', padx=2)

        # 菜单
        self.setup_menu()

    def setup_lyrics_window(self):
        """设置歌词秀窗口"""
        # 绑定歌词窗口的鼠标滚轮事件
        self.lyrics_window.bind('<MouseWheel>', self.on_lyrics_scroll)
        self.lyrics_label.bind('<MouseWheel>', self.on_lyrics_scroll)

    def setup_playlist_window(self):
        """设置播放列表窗口 - 带斑马纹"""
        # 主框架
        main_frame = tk.Frame(self.playlist_window)
        main_frame.pack(fill='both', expand=True, padx=5, pady=5)

        # 按钮框架
        btn_frame = tk.Frame(main_frame)
        btn_frame.pack(fill='x', pady=5)

        self.add_btn = tk.Button(btn_frame, text="添加文件", command=self.add_files, width=10)
        self.add_btn.pack(side='left', padx=2)

        self.add_folder_btn = tk.Button(btn_frame, text="添加文件夹", command=self.add_folder, width=10)
        self.add_folder_btn.pack(side='left', padx=2)

        self.remove_btn = tk.Button(btn_frame, text="删除", command=self.remove_file, width=8)
        self.remove_btn.pack(side='left', padx=2)

        self.clear_btn = tk.Button(btn_frame, text="清空", command=self.clear_playlist, width=8)
        self.clear_btn.pack(side='left', padx=2)

        # 播放列表框架
        listbox_frame = tk.Frame(main_frame)
        listbox_frame.pack(fill='both', expand=True)

        # 创建带样式的列表框
        self.playlist_box = tk.Listbox(
            listbox_frame,
            font=('Arial', 10),
            selectbackground='#4A90E2',
            selectforeground='white',
            activestyle='none',  # 移除默认的激活样式
            relief='flat',
            borderwidth=1
        )
        self.playlist_box.pack(fill='both', expand=True)

        # 配置斑马纹颜色
        self.playlist_box.configure(
            bg='white',
            fg='black'
        )

        # 滚动条
        scrollbar = tk.Scrollbar(self.playlist_box)
        scrollbar.pack(side='right', fill='y')
        self.playlist_box.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.playlist_box.yview)

        # 绑定事件
        self.playlist_box.bind('<Double-Button-1>', self.on_playlist_select)
        self.playlist_box.bind('<<ListboxSelect>>', self.on_playlist_select_change)

    def on_playlist_select_change(self, event):
        """播放列表选择变化时更新斑马纹"""
        self.update_playlist_colors()

    def update_playlist_colors(self):
        """更新播放列表的斑马纹颜色"""
        self.playlist_box.configure(bg='white')  # 重置背景

        for i in range(self.playlist_box.size()):
            if i % 2 == 0:
                # 偶数行 - 浅灰色
                self.playlist_box.itemconfig(i, bg='#F8F8F8')
            else:
                # 奇数行 - 白色
                self.playlist_box.itemconfig(i, bg='white')

            # 如果是当前播放的歌曲，特殊标记
            if i == self.current_index:
                self.playlist_box.itemconfig(i, bg='#E8F4FD', fg='#2E86C1')

    def setup_menu(self):
        """设置菜单"""
        menubar = tk.Menu(self.main_window)
        self.main_window.config(menu=menubar)

        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="添加文件", command=self.add_files)
        file_menu.add_command(label="添加文件夹", command=self.add_folder)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.quit_app)

        # 视图菜单
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="视图", menu=view_menu)
        view_menu.add_command(label="显示歌词秀", command=self.show_lyrics_window)
        view_menu.add_command(label="显示播放列表", command=self.show_playlist_window)
        view_menu.add_separator()
        view_menu.add_command(label="总在最前", command=self.toggle_always_on_top)

        # 歌词菜单
        lyrics_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="歌词", menu=lyrics_menu)
        lyrics_menu.add_command(label="搜索歌词", command=self.search_lyrics_online)
        lyrics_menu.add_command(label="关联歌词", command=self.associate_lyrics_file)
        lyrics_menu.add_separator()
        lyrics_menu.add_command(label="歌词向上滚动", command=lambda: self.on_lyrics_scroll('up'))
        lyrics_menu.add_command(label="歌词向下滚动", command=lambda: self.on_lyrics_scroll('down'))

        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="关于", command=self.show_about)

    def show_lyrics_window(self):
        """显示歌词秀窗口"""
        self.lyrics_window.deiconify()

    def show_playlist_window(self):
        """显示播放列表窗口"""
        self.playlist_window.deiconify()

    def toggle_always_on_top(self):
        """切换总在最前"""
        current_state = self.main_window.attributes('-topmost')
        new_state = not current_state
        self.main_window.attributes('-topmost', new_state)
        self.lyrics_window.attributes('-topmost', new_state)
        self.playlist_window.attributes('-topmost', new_state)

    def search_lyrics_online(self):
        """在线搜索歌词"""
        if not self.current_file_info:
            messagebox.showinfo("提示", "请先播放一首歌曲")
            return

        title = self.current_file_info.get('title', '')
        artist = self.current_file_info.get('artist', '')

        if not title:
            messagebox.showinfo("提示", "无法获取歌曲信息")
            return

        messagebox.showinfo("搜索歌词", f"即将搜索: {artist} - {title}\n\n此功能需要集成歌词API")

    def associate_lyrics_file(self):
        """关联歌词文件"""
        if not self.current_file_info:
            messagebox.showinfo("提示", "请先播放一首歌曲")
            return

        file_path = filedialog.askopenfilename(
            title="选择歌词文件",
            filetypes=[("歌词文件", "*.lrc *.txt"), ("所有文件", "*.*")]
        )

        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                self.lyrics_manager.current_lyrics = self.lyrics_manager.parse_lrc_content(content)
                self.lyrics_manager.prepare_lyrics_display()
                messagebox.showinfo("成功", "歌词文件关联成功")
            except Exception as e:
                messagebox.showerror("错误", f"读取歌词文件失败: {e}")

    # 播放控制方法
    def add_files(self):
        """添加文件到播放列表并自动播放"""
        files = filedialog.askopenfilenames(
            title="选择音乐文件",
            filetypes=[
                ("音乐文件", "*.mp3 *.wav *.ogg *.m4a *.flac"),
                ("MP3文件", "*.mp3"),
                ("所有文件", "*.*")
            ]
        )

        if files:
            for file in files:
                if file not in self.playlist:
                    self.playlist.append(file)
                    display_name = os.path.basename(file)
                    self.playlist_box.insert(tk.END, display_name)

            # 更新斑马纹
            self.update_playlist_colors()

            # 如果是第一次添加歌曲，自动播放第一首
            if len(self.playlist) == len(files):  # 说明是第一次添加
                self.current_index = 0
                self.playlist_box.selection_set(0)
                self.playlist_box.see(0)
                self.play_current_file()

    def add_folder(self):
        """添加文件夹到播放列表并自动播放"""
        folder = filedialog.askdirectory(title="选择音乐文件夹")
        if folder:
            files = self.player.scan_music_files(folder)
            if files:
                for file in files:
                    if file not in self.playlist:
                        self.playlist.append(file)
                        display_name = os.path.basename(file)
                        self.playlist_box.insert(tk.END, display_name)

                # 更新斑马纹
                self.update_playlist_colors()

                # 如果是第一次添加歌曲，自动播放第一首
                if len(self.playlist) == len(files):  # 说明是第一次添加
                    self.current_index = 0
                    self.playlist_box.selection_set(0)
                    self.playlist_box.see(0)
                    self.play_current_file()

    def remove_file(self):
        """从播放列表移除文件"""
        selection = self.playlist_box.curselection()
        if selection:
            index = selection[0]
            self.playlist_box.delete(index)
            removed_file = self.playlist.pop(index)

            # 如果删除的是当前播放的歌曲
            if index == self.current_index:
                self.current_index = -1
                self.stop_playback()
            elif index < self.current_index:
                self.current_index -= 1

            # 更新斑马纹
            self.update_playlist_colors()

    def clear_playlist(self):
        """清空播放列表"""
        if self.playlist:
            if messagebox.askyesno("确认", "确定要清空播放列表吗？"):
                self.playlist_box.delete(0, tk.END)
                self.playlist.clear()
                self.current_index = -1
                self.stop_playback()

    def on_playlist_select(self, event):
        """播放列表双击事件"""
        selection = self.playlist_box.curselection()
        if selection:
            self.current_index = selection[0]
            self.play_current_file()

    def play_current_file(self):
        """播放当前选中的文件"""
        if 0 <= self.current_index < len(self.playlist):
            file_path = self.playlist[self.current_index]
            if self.player.load_file(file_path):
                # 获取歌曲信息
                self.current_file_info = self.get_song_info(file_path)

                self.player.play()
                self.play_btn.config(text="❚❚")

                # 加载歌词
                title = self.current_file_info.get('title', '')
                artist = self.current_file_info.get('artist', '')
                self.lyrics_manager.load_lyrics(file_path, title, artist)

                # 更新播放列表显示
                self.update_playlist_colors()

    def toggle_play_pause(self):
        """切换播放/暂停"""
        if self.player.is_playing:
            self.player.pause()
            self.play_btn.config(text="▶")
        else:
            if self.player.current_file:
                self.player.unpause()
                self.play_btn.config(text="❚❚")
            else:
                self.play_current_file()

    def stop_playback(self):
        """停止播放"""
        self.player.stop()
        self.play_btn.config(text="▶")
        self.current_time = 0
        self.update_time_display()

    def play_previous(self):
        """播放上一首"""
        if self.playlist:
            self.current_index = (self.current_index - 1) % len(self.playlist)
            self.playlist_box.selection_clear(0, tk.END)
            self.playlist_box.select_set(self.current_index)
            self.playlist_box.see(self.current_index)
            self.stop_playback()
            self.play_current_file()

    def play_next(self):
        """播放下一首"""
        if self.playlist:
            self.current_index = (self.current_index + 1) % len(self.playlist)
            self.playlist_box.selection_clear(0, tk.END)
            self.playlist_box.select_set(self.current_index)
            self.playlist_box.see(self.current_index)
            self.stop_playback()
            self.play_current_file()

    def on_volume_change(self, value):
        """音量改变事件"""
        volume = int(float(value))
        self.player.set_volume(volume)
        self.volume_label.config(text=str(volume))

    def on_progress_drag(self, value):
        """进度条拖动事件"""
        if self.player.current_file:
            # 立即跳转到指定位置
            self.player.set_position(float(value))

    def on_lyrics_scroll(self, event):
        """歌词滚动事件"""
        if isinstance(event, str):
            direction = event
        else:
            # Windows 和 Mac 的滚轮事件
            direction = 'up' if event.delta > 0 else 'down'

        self.lyrics_manager.scroll_lyrics(direction)

        # 立即更新显示
        if self.player.is_playing:
            current_time = self.player.get_position()
            current_lyric = self.lyrics_manager.get_current_lyric(current_time)
            self.lyrics_label.config(text=current_lyric)

    def get_song_info(self, file_path):
        """获取歌曲信息"""
        try:
            from mutagen import File
            audio = File(file_path)
            if audio is not None:
                title = audio.get('title', [os.path.basename(file_path)])[0]
                artist = audio.get('artist', ['未知艺术家'])[0]
                return {'title': title, 'artist': artist}
        except:
            pass
        return {'title': os.path.basename(file_path), 'artist': '未知艺术家'}

    def start_ui_update(self):
        """开始UI更新循环"""
        self.update_ui()

    def update_ui(self):
        """更新UI状态"""
        if self.player.is_playing:
            # 获取当前播放位置
            current_time = self.player.get_position()
            duration = self.player.get_duration()

            # 更新进度条
            if duration > 0:
                progress = (current_time / duration) * 100
                self.progress_var.set(progress)

            # 更新时间显示
            current_str = self.format_time(current_time)
            total_str = self.format_time(duration)
            self.time_label.config(text=f"{current_str} / {total_str}")

            # 更新歌词显示
            current_lyric = self.lyrics_manager.get_current_lyric(current_time)
            if current_lyric:
                self.lyrics_label.config(text=current_lyric)
            else:
                self.lyrics_label.config(text="未找到歌词\n\n")

        # 继续更新
        self.main_window.after(500, self.update_ui)

    def update_time_display(self):
        """更新时间显示"""
        current_str = self.format_time(self.current_time)
        total_str = self.format_time(self.current_time + 180)
        self.time_label.config(text=f"{current_str} / {total_str}")

    def format_time(self, seconds):
        """格式化时间显示"""
        minutes = int(seconds // 60)
        seconds = int(seconds % 60)
        return f"{minutes:02d}:{seconds:02d}"

    def load_config(self):
        """加载配置"""
        try:
            if os.path.exists('config.json'):
                with open('config.json', 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    if 'volume' in config:
                        self.volume_var.set(config['volume'])
                        self.player.set_volume(config['volume'])
                        self.volume_label.config(text=str(config['volume']))
        except:
            pass

    def save_config(self):
        """保存配置"""
        config = {
            'volume': self.player.get_volume()
        }
        try:
            with open('config.json', 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
        except:
            pass

    def show_about(self):
        """显示关于对话框"""
        about_text = """悦音轻听 v2.0
LiteMusic Player

分体式音乐播放器
支持歌词显示、播放列表管理

特点:
• 分体窗口，自由布局
• 支持多种音频格式
• 自动搜索歌词文件
• 进度条拖动控制
• 斑马纹播放列表
• 完全免费开源"""

        messagebox.showinfo("关于 悦音轻听", about_text)

    def setup_close_events(self):
        """设置窗口关闭事件"""
        self.main_window.protocol("WM_DELETE_WINDOW", self.quit_app)
        self.lyrics_window.protocol("WM_DELETE_WINDOW", lambda: self.lyrics_window.withdraw())
        self.playlist_window.protocol("WM_DELETE_WINDOW", lambda: self.playlist_window.withdraw())

    def quit_app(self):
        """退出应用程序"""
        self.save_config()
        self.player.stop()
        self.window_manager.close_all_windows()

    def run(self):
        """运行应用程序"""
        self.main_window.mainloop()


if __name__ == "__main__":
    # 安装依赖提示
    try:
        import pygame
        import mutagen
    except ImportError as e:
        print(f"缺少依赖: {e}")
        print("请运行: pip install pygame mutagen")
        exit(1)

    app = LiteMusicPlayer()
    app.run()