import winsound
import os


class WinPlaySounds:
    def __init__(self):
        pass

    def play_wav_winsound(self, file_path):
        winsound.PlaySound(file_path, winsound.SND_FILENAME)

# 使用示例
if __name__ == "__main__":
    wav_file = "zero_shot_0.wav"  # 替换为你的WAV文件路径
    p = WinPlaySounds()
    p.play_wav_winsound(wav_file)
    print("音频播放已完成，继续执行其他操作...")
    