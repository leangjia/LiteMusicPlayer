# 悦音轻听 (LiteMusic Player)

一款致敬经典的极简本地音乐播放器，体积小于5MB。
<img src="https://github.com/leangjia/LiteMusicPlayer/blob/master/LiteMusicPlayer.png">
![LiteMusicPlayer.png](LiteMusicPlayer.png)
## 特点

- 🎵 支持 MP3, WAV, OGG, M4A, FLAC 等格式
- 📝 歌词显示功能
- 🎨 多套可切换皮肤
- 📱 经典播放器界面布局
- ⚡ 极致轻量，快速启动

## 运行要求

- Python 3.6+
- pygame 库

## 最终项目结构
LiteMusicPlayer/
        ├── main.py # 主程序 (重命名)

        ├── player_core.py # 播放器核心

        ├── skin_manager.py # 皮肤管理

        ├── lyrics_manager.py # 歌词管理

        ├── config.json # 配置文件

        ├── build.bat # 打包脚本

        └── README.md # 说明文档

## 安装运行

```bash
pip install requests pygame mutagen>=1.45.0  -i https://mirrors.aliyun.com/pypi/simple
python main.py

