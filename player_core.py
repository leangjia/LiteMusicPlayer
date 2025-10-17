import pygame.mixer
import os
import glob


class PlayerCore:
    def __init__(self):
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        self.current_file = ""
        self.is_playing = False
        self.volume = 80

    def load_file(self, file_path):
        """加载音频文件"""
        try:
            self.current_file = file_path
            pygame.mixer.music.load(file_path)
            return True
        except Exception as e:
            print(f"加载文件失败: {e}")
            return False

    def play(self):
        """开始播放"""
        if self.current_file:
            pygame.mixer.music.play()
            self.is_playing = True
            pygame.mixer.music.set_volume(self.volume / 100.0)

    def pause(self):
        """暂停播放"""
        if self.is_playing:
            pygame.mixer.music.pause()
            self.is_playing = False

    def unpause(self):
        """恢复播放"""
        if not self.is_playing:
            pygame.mixer.music.unpause()
            self.is_playing = True

    def stop(self):
        """停止播放"""
        pygame.mixer.music.stop()
        self.is_playing = False

    def set_volume(self, volume):
        """设置音量 0-100"""
        self.volume = max(0, min(100, volume))
        pygame.mixer.music.set_volume(self.volume / 100.0)

    def get_volume(self):
        """获取当前音量"""
        return self.volume

    def get_position(self):
        """获取播放位置（简化版本）"""
        # 注意：pygame.mixer.music 没有直接获取位置的方法
        # 这是一个简化实现
        return 0

    def scan_music_files(self, directory="."):
        """扫描目录中的音乐文件"""
        music_files = []
        formats = ("*.mp3", "*.wav", "*.ogg", "*.m4a", "*.flac")

        for format in formats:
            music_files.extend(glob.glob(os.path.join(directory, format)))
            music_files.extend(glob.glob(os.path.join(directory, "**", format)))

        return music_files