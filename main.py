import tkinter as tk
from tkinter import filedialog, messagebox
import os
import json
from player_core import PlayerCore
from skin_manager import SkinManager
from lyrics_manager import LyricsManager


class LiteMusicPlayer:
    def __init__(self):
        # 初始化核心组件
        self.player = PlayerCore()
        self.skin_manager = SkinManager()
        self.lyrics_manager = LyricsManager()

        # 创建主窗口
        self.root = tk.Tk()
        self.setup_window()
        self.setup_ui()
        self.setup_menu()

        # 加载配置
        self.load_config()

        # 初始化状态
        self.playlist = []
        self.current_index = -1
        self.current_time = 0

    def setup_window(self):
        """设置主窗口"""
        self.root.title("悦音轻听 v1.0 - LiteMusic Player")
        self.root.geometry("300x450")
        self.root.minsize(280, 400)

        # 应用默认皮肤
        self.current_skin = self.skin_manager.apply_skin(self.root)

    def setup_ui(self):
        """设置用户界面"""
        # 歌词显示区域
        self.setup_lyrics_display()

        # 进度条区域
        self.setup_progress_controls()

        # 播放控制区域
        self.setup_playback_controls()

        # 播放列表
        self.setup_playlist()

        # 状态栏
        self.setup_status_bar()

    def setup_lyrics_display(self):
        """设置歌词显示"""
        lyrics_frame = tk.Frame(self.root, bg=self.current_skin['lyrics_bg'], height=80)
        lyrics_frame.pack(fill='x', padx=5, pady=5)
        lyrics_frame.pack_propagate(False)

        self.lyrics_label = tk.Label(
            lyrics_frame,
            text="歌词秀",
            bg=self.current_skin['lyrics_bg'],
            fg=self.current_skin['lyrics_fg'],
            font=('微软雅黑', 11),
            wraplength=280,
            justify='center'
        )
        self.lyrics_label.pack(expand=True, fill='both')

    def setup_progress_controls(self):
        """设置进度控制"""
        progress_frame = tk.Frame(self.root, bg=self.current_skin['frame_bg'])
        progress_frame.pack(fill='x', padx=5, pady=2)

        # 时间显示
        self.time_label = tk.Label(
            progress_frame,
            text="00:00 / 00:00",
            bg=self.current_skin['frame_bg'],
            fg=self.current_skin['text_fg'],
            font=('Arial', 8)
        )
        self.time_label.pack(anchor='w')

        # 进度条 - 使用 tk.Scale 而不是 ttk.Scale
        self.progress_var = tk.DoubleVar()
        self.progress_bar = tk.Scale(
            progress_frame,
            from_=0,
            to=100,
            orient='horizontal',
            variable=self.progress_var,
            command=self.on_progress_drag,
            showvalue=False,
            length=280,
            bg=self.current_skin['progress_bg'],
            fg=self.current_skin['progress_fg'],
            highlightbackground=self.current_skin['frame_bg'],
            sliderrelief='flat'
        )
        self.progress_bar.pack(fill='x', pady=2)

    def setup_playback_controls(self):
        """设置播放控制按钮"""
        control_frame = tk.Frame(self.root, bg=self.current_skin['frame_bg'])
        control_frame.pack(fill='x', padx=5, pady=5)

        # 上一首按钮
        self.prev_btn = tk.Button(
            control_frame,
            text="◀◀",
            command=self.play_previous,
            bg=self.current_skin['button_bg'],
            fg=self.current_skin['button_fg'],
            font=('Arial', 10),
            width=4
        )
        self.prev_btn.pack(side='left', padx=2)

        # 播放/暂停按钮
        self.play_btn = tk.Button(
            control_frame,
            text="▶",
            command=self.toggle_play_pause,
            bg=self.current_skin['button_bg'],
            fg=self.current_skin['button_fg'],
            font=('Arial', 10),
            width=4
        )
        self.play_btn.pack(side='left', padx=2)

        # 下一首按钮
        self.next_btn = tk.Button(
            control_frame,
            text="▶▶",
            command=self.play_next,
            bg=self.current_skin['button_bg'],
            fg=self.current_skin['button_fg'],
            font=('Arial', 10),
            width=4
        )
        self.next_btn.pack(side='left', padx=2)

        # 停止按钮
        self.stop_btn = tk.Button(
            control_frame,
            text="■",
            command=self.stop_playback,
            bg=self.current_skin['button_bg'],
            fg=self.current_skin['button_fg'],
            font=('Arial', 10),
            width=4
        )
        self.stop_btn.pack(side='left', padx=2)

        # 音量控制
        volume_frame = tk.Frame(control_frame, bg=self.current_skin['frame_bg'])
        volume_frame.pack(side='right', padx=5)

        tk.Label(volume_frame, text="音量:",
                 bg=self.current_skin['frame_bg'],
                 fg=self.current_skin['text_fg']).pack(side='left')

        self.volume_var = tk.IntVar(value=80)

        # 使用 tk.Scale 而不是 ttk.Scale
        self.volume_scale = tk.Scale(
            volume_frame,
            from_=0,
            to=100,
            orient='horizontal',
            variable=self.volume_var,
            command=self.on_volume_change,
            length=80,
            showvalue=False,
            bg=self.current_skin['frame_bg'],
            fg=self.current_skin['text_fg'],
            highlightbackground=self.current_skin['frame_bg']
        )
        self.volume_scale.pack(side='left')

        # 音量值显示
        self.volume_label = tk.Label(
            volume_frame,
            text="80",
            bg=self.current_skin['frame_bg'],
            fg=self.current_skin['text_fg'],
            font=('Arial', 8),
            width=3
        )
        self.volume_label.pack(side='left', padx=2)

    def setup_playlist(self):
        """设置播放列表"""
        list_frame = tk.Frame(self.root)
        list_frame.pack(fill='both', expand=True, padx=5, pady=5)

        # 列表标题
        list_header = tk.Frame(list_frame, bg=self.current_skin['frame_bg'])
        list_header.pack(fill='x')

        tk.Label(list_header, text="播放列表",
                 bg=self.current_skin['frame_bg'],
                 fg=self.current_skin['text_fg'],
                 font=('Arial', 9, 'bold')).pack(side='left')

        # 列表操作按钮
        tk.Button(list_header, text="添加", command=self.add_files,
                  bg=self.current_skin['button_bg'],
                  fg=self.current_skin['button_fg'],
                  font=('Arial', 8)).pack(side='right', padx=2)

        tk.Button(list_header, text="删除", command=self.remove_file,
                  bg=self.current_skin['button_bg'],
                  fg=self.current_skin['button_fg'],
                  font=('Arial', 8)).pack(side='right', padx=2)

        # 播放列表
        self.playlist_box = tk.Listbox(
            list_frame,
            bg=self.current_skin['listbox_bg'],
            fg=self.current_skin['listbox_fg'],
            selectbackground='#0078D7',
            selectforeground='white',
            font=('Arial', 9)
        )
        self.playlist_box.pack(fill='both', expand=True)
        self.playlist_box.bind('<Double-Button-1>', self.on_playlist_select)

    def setup_status_bar(self):
        """设置状态栏"""
        self.status_var = tk.StringVar(value="就绪")
        status_bar = tk.Label(
            self.root,
            textvariable=self.status_var,
            bg=self.current_skin['frame_bg'],
            fg=self.current_skin['text_fg'],
            font=('Arial', 8),
            relief='sunken',
            anchor='w'
        )
        status_bar.pack(fill='x', side='bottom')

    def setup_menu(self):
        """设置菜单栏"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="添加文件", command=self.add_files)
        file_menu.add_command(label="添加文件夹", command=self.add_folder)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.quit_app)

        # 皮肤菜单
        skin_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="皮肤", menu=skin_menu)

        # 内置皮肤
        builtin_skins, user_skins = self.skin_manager.get_skin_list()

        builtin_menu = tk.Menu(skin_menu, tearoff=0)
        skin_menu.add_cascade(label="内置皮肤", menu=builtin_menu)
        for skin_id, skin_name in builtin_skins:
            builtin_menu.add_command(
                label=skin_name,
                command=lambda sid=skin_id: self.change_skin(sid)
            )

        # 用户皮肤
        if user_skins:
            user_menu = tk.Menu(skin_menu, tearoff=0)
            skin_menu.add_cascade(label="我的皮肤", menu=user_menu)
            for skin_id, skin_name in user_skins:
                user_menu.add_command(
                    label=skin_name,
                    command=lambda sid=skin_id: self.change_skin(sid)
                )

        # 皮肤工具
        skin_menu.add_separator()
        skin_menu.add_command(label="皮肤编辑器", command=self.open_skin_editor)
        skin_menu.add_command(label="打开皮肤目录", command=self.open_skins_dir)

        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="关于", command=self.show_about)

    def open_skin_editor(self):
        """打开皮肤编辑器"""
        self.skin_manager.create_skin_editor(self.root)

    def open_skins_dir(self):
        """打开皮肤目录"""
        import subprocess
        import platform

        skins_dir = os.path.abspath(self.skin_manager.skins_dir)

        if platform.system() == "Windows":
            subprocess.Popen(f'explorer "{skins_dir}"')
        elif platform.system() == "Darwin":  # macOS
            subprocess.Popen(['open', skins_dir])
        else:  # Linux
            subprocess.Popen(['xdg-open', skins_dir])

    def change_skin(self, skin_name):
        """切换皮肤"""
        self.current_skin = self.skin_manager.apply_skin(self.root, skin_name)
        self.refresh_ui_skin()

    def refresh_ui_skin(self):
        """刷新UI皮肤"""
        # 刷新所有控件的颜色
        widgets = [
            (self.lyrics_label, 'lyrics_bg', 'lyrics_fg'),
            (self.time_label, 'frame_bg', 'text_fg'),
            (self.prev_btn, 'button_bg', 'button_fg'),
            (self.play_btn, 'button_bg', 'button_fg'),
            (self.next_btn, 'button_bg', 'button_fg'),
            (self.stop_btn, 'button_bg', 'button_fg'),
            (self.playlist_box, 'listbox_bg', 'listbox_fg'),
            (self.volume_label, 'frame_bg', 'text_fg'),
        ]

        for widget, bg_key, fg_key in widgets:
            if hasattr(widget, 'configure'):
                widget.configure(
                    bg=self.current_skin[bg_key],
                    fg=self.current_skin[fg_key]
                )

        # 刷新进度条和音量条
        self.progress_bar.config(
            bg=self.current_skin['progress_bg'],
            fg=self.current_skin['progress_fg'],
            highlightbackground=self.current_skin['frame_bg']
        )
        self.volume_scale.config(
            bg=self.current_skin['frame_bg'],
            fg=self.current_skin['text_fg'],
            highlightbackground=self.current_skin['frame_bg']
        )

    # 播放控制方法
    def add_files(self):
        """添加文件到播放列表"""
        files = filedialog.askopenfilenames(
            title="选择音乐文件",
            filetypes=[
                ("音乐文件", "*.mp3 *.wav *.ogg *.m4a *.flac"),
                ("MP3文件", "*.mp3"),
                ("所有文件", "*.*")
            ]
        )

        for file in files:
            if file not in self.playlist:
                self.playlist.append(file)
                self.playlist_box.insert(tk.END, os.path.basename(file))

        self.status_var.set(f"添加了 {len(files)} 个文件")

    def add_folder(self):
        """添加文件夹到播放列表"""
        folder = filedialog.askdirectory(title="选择音乐文件夹")
        if folder:
            files = self.player.scan_music_files(folder)
            for file in files:
                if file not in self.playlist:
                    self.playlist.append(file)
                    self.playlist_box.insert(tk.END, os.path.basename(file))

            self.status_var.set(f"从文件夹添加了 {len(files)} 个文件")

    def remove_file(self):
        """从播放列表移除文件"""
        selection = self.playlist_box.curselection()
        if selection:
            index = selection[0]
            self.playlist_box.delete(index)
            self.playlist.pop(index)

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
                self.player.play()
                self.play_btn.config(text="❚❚")
                self.status_var.set(f"正在播放: {os.path.basename(file_path)}")

                # 加载歌词
                self.lyrics_manager.load_lyrics(file_path)

                # 开始更新UI
                self.start_ui_update()

    def toggle_play_pause(self):
        """切换播放/暂停"""
        if self.player.is_playing:
            self.player.pause()
            self.play_btn.config(text="▶")
            self.status_var.set("已暂停")
        else:
            if self.player.current_file:
                self.player.unpause()
                self.play_btn.config(text="❚❚")
                self.status_var.set("继续播放")
            else:
                self.play_current_file()

    def stop_playback(self):
        """停止播放"""
        self.player.stop()
        self.play_btn.config(text="▶")
        self.status_var.set("已停止")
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
        # 简化实现
        pass

    def start_ui_update(self):
        """开始UI更新循环"""
        self.update_ui()

    def update_ui(self):
        """更新UI状态"""
        if self.player.is_playing:
            # 更新时间显示（简化）
            self.current_time += 0.5
            self.update_time_display()

            # 更新歌词显示
            current_lyric = self.lyrics_manager.get_current_lyric(self.current_time)
            if current_lyric:
                self.lyrics_label.config(text=current_lyric)

        # 继续更新
        self.root.after(500, self.update_ui)

    def update_time_display(self):
        """更新时间显示"""
        current_str = self.format_time(self.current_time)
        # 这里应该获取歌曲总时长，简化显示
        total_str = self.format_time(self.current_time + 180)  # 假设3分钟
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
                    # 加载皮肤设置
                    if 'skin' in config:
                        self.change_skin(config['skin'])
                    # 加载音量设置
                    if 'volume' in config:
                        self.volume_var.set(config['volume'])
                        self.player.set_volume(config['volume'])
                        self.volume_label.config(text=str(config['volume']))
        except:
            pass

    def save_config(self):
        """保存配置"""
        config = {
            'skin': self.skin_manager.current_skin,
            'volume': self.player.get_volume()
        }
        try:
            with open('config.json', 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
        except:
            pass

    def show_about(self):
        """显示关于对话框"""
        about_text = """悦音轻听 v1.0
LiteMusic Player

一款轻量级的本地音乐播放器
致敬经典，重新出发

特点:
• 极致轻量 (< 5MB)
• 支持多种音频格式
• 歌词显示功能
• 多套皮肤切换
• 完全免费开源

开发语言: Python + tkinter"""

        messagebox.showinfo("关于 悦音轻听", about_text)

    def quit_app(self):
        """退出应用程序"""
        self.save_config()
        self.player.stop()
        self.root.quit()

    def run(self):
        """运行应用程序"""
        # 绑定关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.quit_app)

        # 启动主循环
        self.root.mainloop()


if __name__ == "__main__":
    app = LiteMusicPlayer()
    app.run()