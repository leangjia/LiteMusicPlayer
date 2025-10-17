import os
import re


class LyricsManager:
    def __init__(self):
        self.current_lyrics = {}
        self.current_index = -1

    def parse_lrc_content(self, lrc_content):
        """解析LRC歌词内容"""
        lyrics = {}
        lines = lrc_content.split('\n')

        for line in lines:
            # 匹配时间标签 [00:00.00]
            time_matches = re.findall(r'\[(\d+):(\d+\.\d+)\]', line)
            if time_matches:
                # 提取歌词文本
                lyric_text = re.sub(r'\[\d+:\d+\.\d+\]', '', line).strip()
                if lyric_text:
                    for min_str, sec_str in time_matches:
                        try:
                            minutes = int(min_str)
                            seconds = float(sec_str)
                            total_seconds = minutes * 60 + seconds
                            lyrics[total_seconds] = lyric_text
                        except ValueError:
                            continue

        return lyrics

    def find_lyrics_file(self, music_file):
        """查找同目录下的歌词文件"""
        base_name = os.path.splitext(music_file)[0]
        lrc_file = base_name + '.lrc'

        if os.path.exists(lrc_file):
            return lrc_file

        return None

    def load_lyrics(self, music_file):
        """加载歌词文件"""
        lrc_file = self.find_lyrics_file(music_file)
        if not lrc_file:
            self.current_lyrics = {}
            return False

        try:
            with open(lrc_file, 'r', encoding='utf-8') as f:
                content = f.read()
            self.current_lyrics = self.parse_lrc_content(content)
            return True
        except:
            self.current_lyrics = {}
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