import json
import os


class SkinManager:
    def __init__(self):
        self.skins = {
            'classic': {
                'name': '经典灰',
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
                'progress_fg': '#0078D7'
            },
            'light': {
                'name': '简约白',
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
                'progress_fg': '#0078D7'
            },
            'dark_blue': {
                'name': '深蓝',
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
                'progress_fg': '#3498DB'
            }
        }
        self.current_skin = 'classic'

    def get_skin(self, skin_name=None):
        """获取皮肤配置"""
        if skin_name is None:
            skin_name = self.current_skin
        return self.skins.get(skin_name, self.skins['classic'])

    def apply_skin(self, widget, skin_name=None):
        """应用皮肤到控件"""
        skin = self.get_skin(skin_name)
        self.current_skin = skin_name if skin_name else self.current_skin

        if hasattr(widget, 'configure'):
            # 主窗口
            widget.configure(bg=skin['window_bg'])

        return skin

    def get_skin_list(self):
        """获取皮肤列表"""
        return [(name, skin['name']) for name, skin in self.skins.items()]