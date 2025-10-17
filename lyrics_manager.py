import os
import re
import requests
from tkinter import messagebox
from mutagen import File
from mutagen.id3 import ID3, USLT


class LyricsManager:
    def __init__(self):
        self.current_lyrics = {}
        self.lyrics_timeline = []  # 按时间排序的歌词列表
        self.current_lyric_index = -1
        self.scroll_position = 0  # 滚动位置
        self.all_lyrics_text = []  # 所有歌词文本（用于滚动显示）

    def get_embedded_lyrics(self, music_file):
        """读取音乐文件内嵌的歌词"""
        try:
            audio = File(music_file)
            if audio is None:
                return None

            # 尝试读取ID3标签中的歌词
            if hasattr(audio, 'tags') and audio.tags:
                for tag in audio.tags.values():
                    if hasattr(tag, 'desc') and 'lyric' in str(tag.desc).lower():
                        return str(tag.text[0]) if hasattr(tag, 'text') else str(tag)

            # 尝试读取USLT（Unsynchronized Lyrics）帧
            if hasattr(audio, 'tags') and isinstance(audio.tags, ID3):
                for key in audio.tags.keys():
                    if 'USLT' in key:
                        lyrics_frame = audio.tags[key]
                        return lyrics_frame.text

            return None
        except Exception as e:
            print(f"读取内嵌歌词失败: {e}")
            return None

    def find_lrc_file(self, music_file):
        """查找同目录下的歌词文件"""
        base_name = os.path.splitext(music_file)[0]
        lrc_file = base_name + '.lrc'

        if os.path.exists(lrc_file):
            return lrc_file

        # 尝试其他常见扩展名
        for ext in ['.lrc', '.txt', '.lyric']:
            test_file = base_name + ext
            if os.path.exists(test_file):
                return test_file

        return None

    def parse_lrc_content(self, lrc_content):
        """解析LRC歌词内容"""
        lyrics = {}
        lines = lrc_content.split('\n')

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # 匹配时间标签 [00:00.00] 或 [00:00]
            time_matches = re.findall(r'\[(\d+):(\d+)(?:\.(\d+))?\]', line)
            if time_matches:
                # 提取歌词文本
                lyric_text = re.sub(r'\[\d+:\d+(?:\.\d+)?\]', '', line).strip()
                if lyric_text and not lyric_text.startswith('['):
                    for min_str, sec_str, ms_str in time_matches:
                        try:
                            minutes = int(min_str)
                            seconds = int(sec_str)
                            milliseconds = int(ms_str) if ms_str else 0
                            total_seconds = minutes * 60 + seconds + milliseconds / 100.0
                            lyrics[total_seconds] = lyric_text
                        except ValueError:
                            continue

        return lyrics

    def prepare_lyrics_display(self):
        """准备歌词显示数据"""
        # 按时间排序
        self.lyrics_timeline = sorted([(time, text) for time, text in self.current_lyrics.items()])
        self.all_lyrics_text = [text for _, text in self.lyrics_timeline]
        self.current_lyric_index = -1
        self.scroll_position = 0

    def search_online_lyrics(self, title, artist):
        """在线搜索歌词（示例实现）"""
        try:
            # 这里可以集成多个歌词API
            # 示例：使用模拟数据
            print(f"正在在线搜索歌词: {artist} - {title}")

            # 实际使用时可以调用以下API之一：
            # - 网易云音乐API
            # - QQ音乐API
            # - 歌词迷等第三方歌词网站

            # 返回None表示需要用户自行实现
            return None

        except Exception as e:
            print(f"在线搜索歌词失败: {e}")
            return None

    def load_lyrics(self, music_file, title=None, artist=None):
        """加载歌词（按优先级）"""
        self.current_lyrics = {}

        # 1. 首先尝试读取内嵌歌词
        embedded_lyrics = self.get_embedded_lyrics(music_file)
        if embedded_lyrics:
            print("找到内嵌歌词")
            self.current_lyrics = self.parse_lrc_content(embedded_lyrics)
            if self.current_lyrics:
                self.prepare_lyrics_display()
                return True

        # 2. 尝试读取本地LRC文件
        lrc_file = self.find_lrc_file(music_file)
        if lrc_file:
            try:
                with open(lrc_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                print(f"找到本地歌词文件: {lrc_file}")
                self.current_lyrics = self.parse_lrc_content(content)
                if self.current_lyrics:
                    self.prepare_lyrics_display()
                    return True
            except UnicodeDecodeError:
                try:
                    with open(lrc_file, 'r', encoding='gbk') as f:
                        content = f.read()
                    self.current_lyrics = self.parse_lrc_content(content)
                    if self.current_lyrics:
                        self.prepare_lyrics_display()
                        return True
                except:
                    pass
            except Exception as e:
                print(f"读取歌词文件失败: {e}")

        # 3. 在线搜索歌词（需要用户提供title和artist）
        if title and artist:
            online_lyrics = self.search_online_lyrics(title, artist)
            if online_lyrics:
                self.current_lyrics = self.parse_lrc_content(online_lyrics)
                if self.current_lyrics:
                    self.prepare_lyrics_display()
                    return True

        print("未找到歌词")
        return False

    def get_current_lyric(self, current_time):
        """根据当前时间获取对应歌词"""
        if not self.lyrics_timeline:
            return ""

        # 找到当前应该显示的歌词索引
        new_index = -1
        for i, (time, text) in enumerate(self.lyrics_timeline):
            if current_time >= time:
                new_index = i
            else:
                break

        # 如果歌词索引发生变化，更新滚动位置
        if new_index != self.current_lyric_index and new_index != -1:
            self.current_lyric_index = new_index
            # 设置滚动位置，让当前歌词在底部显示
            self.scroll_position = max(0, new_index - 1)

        return self.get_scrolled_lyrics()

    def get_scrolled_lyrics(self):
        """获取滚动显示的歌词"""
        if not self.all_lyrics_text:
            return "未找到歌词"

        # 显示从滚动位置开始的3行歌词
        start_pos = self.scroll_position
        end_pos = min(start_pos + 3, len(self.all_lyrics_text))

        display_lines = []
        for i in range(start_pos, end_pos):
            if i < len(self.all_lyrics_text):
                # 当前行高亮显示
                if i == self.current_lyric_index:
                    display_lines.append(f"▶ {self.all_lyrics_text[i]}")
                else:
                    display_lines.append(f"  {self.all_lyrics_text[i]}")

        # 如果歌词太少，用空行填充
        while len(display_lines) < 3:
            display_lines.append("")

        return "\n".join(display_lines)

    def scroll_lyrics(self, direction):
        """手动滚动歌词"""
        if direction == 'up':
            self.scroll_position = max(0, self.scroll_position - 1)
        elif direction == 'down':
            self.scroll_position = min(len(self.all_lyrics_text) - 1, self.scroll_position + 1)