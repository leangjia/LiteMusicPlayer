import pygame.mixer
import os
import glob
import time
import threading


class PlayerCore:
    def __init__(self):
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        self.current_file = ""
        self.is_playing = False
        self.volume = 80
        self.duration = 0
        self.position = 0
        self.update_thread = None
        self.stop_thread = False

    def load_file(self, file_path):
        """加载音频文件"""
        try:
            self.current_file = file_path
            pygame.mixer.music.load(file_path)

            # 获取音乐时长（估算）
            self.duration = self.estimate_duration(file_path)
            self.position = 0
            return True
        except Exception as e:
            print(f"加载文件失败: {e}")
            return False

    def estimate_duration(self, file_path):
        """估算音乐文件时长"""
        try:
            # 通过文件大小粗略估算时长（MP3大约 1MB ≈ 1分钟）
            file_size = os.path.getsize(file_path)  # 字节
            # MP3: 128kbps ≈ 1MB/分钟
            if file_path.lower().endswith('.mp3'):
                return max(30, file_size / (1024 * 1024) * 60)  # 至少30秒
            else:
                return 180  # 默认3分钟
        except:
            return 180  # 默认3分钟

    def play(self):
        """开始播放"""
        if self.current_file:
            pygame.mixer.music.play()
            self.is_playing = True
            pygame.mixer.music.set_volume(self.volume / 100.0)
            self.position = 0
            self.stop_thread = False
            self.start_position_update()

    def start_position_update(self):
        """启动位置更新线程"""
        if self.update_thread is None or not self.update_thread.is_alive():
            self.update_thread = threading.Thread(target=self.update_position)
            self.update_thread.daemon = True
            self.update_thread.start()

    def update_position(self):
        """更新播放位置"""
        while self.is_playing and not self.stop_thread:
            if pygame.mixer.music.get_busy():
                self.position += 0.5
            time.sleep(0.5)

    def pause(self):
        """暂停播放"""
        if self.is_playing:
            pygame.mixer.music.pause()
            self.is_playing = False

    def unpause(self):
        """恢复播放"""
        if not self.is_playing and self.current_file:
            pygame.mixer.music.unpause()
            self.is_playing = True
            self.start_position_update()

    def stop(self):
        """停止播放"""
        self.stop_thread = True
        pygame.mixer.music.stop()
        self.is_playing = False
        self.position = 0

    def set_volume(self, volume):
        """设置音量 0-100"""
        self.volume = max(0, min(100, volume))
        pygame.mixer.music.set_volume(self.volume / 100.0)

    def get_volume(self):
        """获取当前音量"""
        return self.volume

    def get_position(self):
        """获取播放位置"""
        return self.position

    def get_duration(self):
        """获取总时长"""
        return self.duration

    def set_position(self, position):
        """设置播放位置"""
        if self.current_file and self.duration > 0:
            # 计算跳转位置（百分比转秒）
            new_position = (position / 100.0) * self.duration
            self.position = new_position

            # 重新从指定位置播放
            pygame.mixer.music.stop()
            pygame.mixer.music.play(start=new_position)
            if not self.is_playing:
                self.is_playing = True
                self.start_position_update()

    def scan_music_files(self, directory="."):
        """扫描目录中的音乐文件"""
        music_files = []
        formats = ("*.mp3", "*.wav", "*.ogg", "*.m4a", "*.flac")

        for format in formats:
            music_files.extend(glob.glob(os.path.join(directory, format)))
            music_files.extend(glob.glob(os.path.join(directory, "**", format)))

        return music_files