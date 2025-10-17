import os
import re
import requests
from tkinter import messagebox
from mutagen import File
from mutagen.id3 import ID3, USLT


class LyricsManager:
    def __init__(self):
        self.current_lyrics = {}
        self.current_index = -1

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
                    return True
            except UnicodeDecodeError:
                try:
                    with open(lrc_file, 'r', encoding='gbk') as f:
                        content = f.read()
                    self.current_lyrics = self.parse_lrc_content(content)
                    if self.current_lyrics:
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
                    return True

        print("未找到歌词")
        return False

    def get_current_lyric(self, current_time):
        """根据当前时间获取对应歌词"""
        if not self.current_lyrics:
            return ""

        # 找到小于等于当前时间的最大时间戳对应的歌词
        valid_times = [t for t in self.current_lyrics.keys() if t <= current_time]
        if valid_times:
            latest_time = max(valid_times)
            return self.current_lyrics[latest_time]

        return ""