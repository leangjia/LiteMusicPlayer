import json
import os
import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox


class SkinManager:
    def __init__(self):
        self.skins_dir = "skins"
        self.user_skins_dir = os.path.join(self.skins_dir, "user")
        self.current_skin = 'classic'

        # 创建目录
        os.makedirs(self.skins_dir, exist_ok=True)
        os.makedirs(self.user_skins_dir, exist_ok=True)

        # 初始化内置皮肤
        self.init_builtin_skins()
        # 加载用户皮肤
        self.load_user_skins()

    def init_builtin_skins(self):
        """初始化内置皮肤"""
        builtin_skins = {
            'classic': {
                'name': '经典灰',
                'type': 'builtin',
                'window_bg': '#2D2D2D',
                'frame_bg': '#3C3C3C',
                'text_fg': '#FFFFFF',
                'lyrics_bg': '#000000',
                'lyrics_fg': '#00FF00',
                'listbox_bg': '#1E1E1E',
                'listbox_fg': '#CCCCCC',
                'button_bg': '#4A4A4A',
                'button_fg': '#FFFFFF',
                'progress_bg': '#404040',
                'progress_fg': '#0078D7',
                'border_color': '#555555'
            },
            'light': {
                'name': '简约白',
                'type': 'builtin',
                'window_bg': '#F0F0F0',
                'frame_bg': '#FFFFFF',
                'text_fg': '#000000',
                'lyrics_bg': '#E8E8E8',
                'lyrics_fg': '#0078D7',
                'listbox_bg': '#FFFFFF',
                'listbox_fg': '#333333',
                'button_bg': '#E0E0E0',
                'button_fg': '#000000',
                'progress_bg': '#D0D0D0',
                'progress_fg': '#0078D7',
                'border_color': '#CCCCCC'
            },
            'dark_blue': {
                'name': '深蓝之夜',
                'type': 'builtin',
                'window_bg': '#1E2B32',
                'frame_bg': '#2C3E50',
                'text_fg': '#ECF0F1',
                'lyrics_bg': '#34495E',
                'lyrics_fg': '#3498DB',
                'listbox_bg': '#2C3E50',
                'listbox_fg': '#BDC3C7',
                'button_bg': '#2980B9',
                'button_fg': '#FFFFFF',
                'progress_bg': '#34495E',
                'progress_fg': '#3498DB',
                'border_color': '#1A252F'
            }
        }

        self.skins = builtin_skins

    def load_user_skins(self):
        """加载用户自定义皮肤"""
        for filename in os.listdir(self.user_skins_dir):
            if filename.endswith('.json'):
                skin_path = os.path.join(self.user_skins_dir, filename)
                try:
                    with open(skin_path, 'r', encoding='utf-8') as f:
                        skin_data = json.load(f)
                    skin_id = os.path.splitext(filename)[0]
                    skin_data['type'] = 'user'
                    skin_data['file_path'] = skin_path
                    self.skins[skin_id] = skin_data
                    print(f"加载用户皮肤: {skin_data.get('name', skin_id)}")
                except Exception as e:
                    print(f"加载皮肤失败 {filename}: {e}")

    def get_skin(self, skin_name=None):
        """获取皮肤配置"""
        if skin_name is None:
            skin_name = self.current_skin
        return self.skins.get(skin_name, self.skins['classic'])

    def apply_skin(self, widget, skin_name=None):
        """应用皮肤到控件"""
        skin = self.get_skin(skin_name)
        self.current_skin = skin_name if skin_name else self.current_skin
        return skin

    def get_skin_list(self):
        """获取皮肤列表（分类显示）"""
        builtin_skins = []
        user_skins = []

        for skin_id, skin_data in self.skins.items():
            item = (skin_id, skin_data['name'])
            if skin_data.get('type') == 'user':
                user_skins.append(item)
            else:
                builtin_skins.append(item)

        return builtin_skins, user_skins

    def create_skin_editor(self, parent):
        """创建皮肤编辑器窗口"""
        self.editor_window = tk.Toplevel(parent)
        self.editor_window.title("皮肤编辑器 - 悦音轻听")
        self.editor_window.geometry("500x600")
        self.editor_window.resizable(True, True)

        # 当前编辑的皮肤数据
        self.editing_skin = self.get_skin().copy()
        self.setup_skin_editor_ui()

    def setup_skin_editor_ui(self):
        """设置皮肤编辑器界面"""
        # 皮肤名称
        name_frame = tk.Frame(self.editor_window)
        name_frame.pack(fill='x', padx=10, pady=5)

        tk.Label(name_frame, text="皮肤名称:").pack(side='left')
        self.skin_name_var = tk.StringVar(value="我的皮肤")
        name_entry = tk.Entry(name_frame, textvariable=self.skin_name_var, width=20)
        name_entry.pack(side='left', padx=5)

        # 颜色选择区域
        color_frame = tk.Frame(self.editor_window)
        color_frame.pack(fill='both', expand=True, padx=10, pady=5)

        # 颜色配置项
        color_settings = [
            ('window_bg', '主窗口背景'),
            ('frame_bg', '面板背景'),
            ('text_fg', '文字颜色'),
            ('lyrics_bg', '歌词背景'),
            ('lyrics_fg', '歌词颜色'),
            ('listbox_bg', '列表背景'),
            ('listbox_fg', '列表文字'),
            ('button_bg', '按钮背景'),
            ('button_fg', '按钮文字'),
            ('progress_bg', '进度条背景'),
            ('progress_fg', '进度条前景'),
            ('border_color', '边框颜色')
        ]

        self.color_vars = {}
        for i, (key, label) in enumerate(color_settings):
            frame = tk.Frame(color_frame)
            frame.grid(row=i // 2, column=i % 2, sticky='ew', padx=5, pady=2)

            tk.Label(frame, text=label, width=12, anchor='w').pack(side='left')

            var = tk.StringVar(value=self.editing_skin.get(key, '#000000'))
            self.color_vars[key] = var

            color_btn = tk.Button(
                frame,
                text="选择",
                command=lambda k=key: self.choose_color(k),
                width=8
            )
            color_btn.pack(side='left', padx=5)

            color_label = tk.Label(frame, bg=var.get(), width=6, relief='sunken')
            color_label.pack(side='left')
            setattr(self, f'{key}_label', color_label)

        # 预览区域
        preview_frame = tk.LabelFrame(self.editor_window, text="实时预览", padx=10, pady=10)
        preview_frame.pack(fill='x', padx=10, pady=10)

        self.setup_preview(preview_frame)

        # 按钮区域
        button_frame = tk.Frame(self.editor_window)
        button_frame.pack(fill='x', padx=10, pady=10)

        tk.Button(button_frame, text="保存皮肤", command=self.save_user_skin,
                  bg='#4CAF50', fg='white').pack(side='left', padx=5)
        tk.Button(button_frame, text="加载皮肤", command=self.load_skin_file,
                  bg='#2196F3', fg='white').pack(side='left', padx=5)
        tk.Button(button_frame, text="应用预览", command=self.apply_preview,
                  bg='#FF9800', fg='white').pack(side='left', padx=5)
        tk.Button(button_frame, text="重置", command=self.reset_editor,
                  bg='#f44336', fg='white').pack(side='left', padx=5)
        tk.Button(button_frame, text="关闭", command=self.editor_window.destroy).pack(side='right', padx=5)

    def setup_preview(self, parent):
        """设置预览区域"""
        # 模拟播放器界面预览
        preview_bg = tk.Frame(parent, bg=self.editing_skin['window_bg'], height=150)
        preview_bg.pack(fill='x', pady=5)

        # 歌词预览
        lyrics_preview = tk.Label(
            preview_bg,
            text="歌词预览 - 这是示例歌词",
            bg=self.editing_skin['lyrics_bg'],
            fg=self.editing_skin['lyrics_fg'],
            font=('微软雅黑', 10),
            width=30,
            height=3
        )
        lyrics_preview.pack(pady=5, padx=10, fill='x')

        # 按钮预览
        btn_frame = tk.Frame(preview_bg, bg=self.editing_skin['frame_bg'])
        btn_frame.pack(fill='x', padx=10, pady=5)

        for i, text in enumerate(["播放", "暂停", "停止"]):
            btn = tk.Button(
                btn_frame,
                text=text,
                bg=self.editing_skin['button_bg'],
                fg=self.editing_skin['button_fg'],
                width=8
            )
            btn.pack(side='left', padx=2)

        # 列表预览
        list_preview = tk.Listbox(
            preview_bg,
            bg=self.editing_skin['listbox_bg'],
            fg=self.editing_skin['listbox_fg'],
            height=3
        )
        list_preview.pack(fill='x', padx=10, pady=5)
        for item in ["歌曲1.mp3", "歌曲2.mp3", "歌曲3.mp3"]:
            list_preview.insert(tk.END, item)

        self.preview_widgets = {
            'preview_bg': preview_bg,
            'lyrics_preview': lyrics_preview,
            'btn_frame': btn_frame,
            'list_preview': list_preview
        }

    def choose_color(self, color_key):
        """选择颜色"""
        current_color = self.color_vars[color_key].get()
        color = colorchooser.askcolor(
            initialcolor=current_color,
            title=f"选择 {color_key} 颜色"
        )
        if color[1]:  # 用户选择了颜色
            self.color_vars[color_key].set(color[1])
            # 更新颜色标签
            color_label = getattr(self, f'{color_key}_label')
            color_label.config(bg=color[1])
            # 更新编辑数据
            self.editing_skin[color_key] = color[1]

    def apply_preview(self):
        """应用预览"""
        for key, var in self.color_vars.items():
            self.editing_skin[key] = var.get()

        # 更新预览界面
        self.update_preview()

    def update_preview(self):
        """更新预览界面"""
        skin = self.editing_skin

        # 更新所有预览控件
        self.preview_widgets['preview_bg'].config(bg=skin['window_bg'])
        self.preview_widgets['lyrics_preview'].config(
            bg=skin['lyrics_bg'],
            fg=skin['lyrics_fg']
        )
        self.preview_widgets['btn_frame'].config(bg=skin['frame_bg'])
        self.preview_widgets['list_preview'].config(
            bg=skin['listbox_bg'],
            fg=skin['listbox_fg']
        )

        # 更新按钮颜色
        for btn in self.preview_widgets['btn_frame'].winfo_children():
            if isinstance(btn, tk.Button):
                btn.config(bg=skin['button_bg'], fg=skin['button_fg'])

    def save_user_skin(self):
        """保存用户皮肤"""
        skin_name = self.skin_name_var.get().strip()
        if not skin_name:
            messagebox.showerror("错误", "请输入皮肤名称")
            return

        # 收集所有颜色设置
        skin_data = {
            'name': skin_name,
            'type': 'user',
            'author': '用户创作'
        }

        for key, var in self.color_vars.items():
            skin_data[key] = var.get()

        # 保存到文件
        filename = f"{skin_name.replace(' ', '_')}.json"
        filepath = os.path.join(self.user_skins_dir, filename)

        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(skin_data, f, ensure_ascii=False, indent=2)

            # 重新加载用户皮肤
            self.load_user_skins()
            messagebox.showinfo("成功", f"皮肤 '{skin_name}' 保存成功！")

        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {e}")

    def load_skin_file(self):
        """从文件加载皮肤"""
        filepath = filedialog.askopenfilename(
            title="选择皮肤文件",
            filetypes=[("皮肤文件", "*.json"), ("所有文件", "*.*")],
            initialdir=self.user_skins_dir
        )

        if filepath and filepath.endswith('.json'):
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    skin_data = json.load(f)

                # 更新编辑器
                self.skin_name_var.set(skin_data.get('name', '导入的皮肤'))
                for key, var in self.color_vars.items():
                    if key in skin_data:
                        var.set(skin_data[key])
                        color_label = getattr(self, f'{key}_label')
                        color_label.config(bg=skin_data[key])

                self.editing_skin.update(skin_data)
                self.apply_preview()
                messagebox.showinfo("成功", "皮肤加载成功！")

            except Exception as e:
                messagebox.showerror("错误", f"加载失败: {e}")

    def reset_editor(self):
        """重置编辑器"""
        default_skin = self.skins['classic'].copy()
        self.skin_name_var.set("我的皮肤")

        for key, var in self.color_vars.items():
            if key in default_skin:
                var.set(default_skin[key])
                color_label = getattr(self, f'{key}_label')
                color_label.config(bg=default_skin[key])

        self.editing_skin = default_skin.copy()
        self.apply_preview()

    def export_skin(self, skin_name):
        """导出皮肤文件"""
        skin = self.get_skin(skin_name)
        if skin.get('type') == 'builtin':
            # 内置皮肤可以导出为用户皮肤
            export_data = skin.copy()
            export_data['type'] = 'user'
            export_data['name'] = f"导出_{skin['name']}"

            filename = filedialog.asksaveasfilename(
                title="导出皮肤文件",
                defaultextension=".json",
                filetypes=[("皮肤文件", "*.json")],
                initialfile=f"{export_data['name']}.json"
            )

            if filename:
                try:
                    with open(filename, 'w', encoding='utf-8') as f:
                        json.dump(export_data, f, ensure_ascii=False, indent=2)
                    messagebox.showinfo("成功", "皮肤导出成功！")
                except Exception as e:
                    messagebox.showerror("错误", f"导出失败: {e}")