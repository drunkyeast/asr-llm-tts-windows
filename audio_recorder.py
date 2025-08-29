import sounddevice
from scipy.io.wavfile import write
from pynput.keyboard import Listener, Key, KeyCode
import threading
import time
import numpy

class AudioRecorder0:
    """音频录制类，支持自定义按键控制录音开始和停止"""
    
    def __init__(self, samplerate=44100, channels=1, output_file="recording.wav", record_key=Key.f8):
        """初始化录音参数
        
        Args:
            samplerate: 采样率
            channels: 声道数
            output_file: 输出文件名
            record_key: 控制录音的按键，默认为F8
        """
        self.samplerate = samplerate
        self.channels = channels
        self.output_file = output_file
        self.record_key = record_key  # 控制录音的按键
        self.is_recording = False
        self.recording_data = None
        self.stream = None  # 音频流对象
        self.listener = None  # 键盘监听器
        
    def start_recording(self):
        """开始录音"""
        if not self.is_recording:
            print(f"开始录音... (松开{self._get_key_name()}停止)")
            self.is_recording = True
            # 创建音频流
            self.stream = sounddevice.InputStream(
                samplerate=self.samplerate, 
                channels=self.channels, 
                dtype='int16'
            )
            self.recording_data = []
            self.stream.start()
            
            # 持续读取音频数据
            while self.is_recording:
                data, _ = self.stream.read(1024)  # 每次读取1024帧
                self.recording_data.append(data)
                time.sleep(0.01)  # 减少CPU占用

    def stop_recording(self):
        """停止录音并保存"""
        if self.is_recording:
            self.is_recording = False
            if self.stream:
                self.stream.stop()
                self.stream.close()
            print("录音已停止，正在保存...")
            # 合并录音数据并保存
            write(self.output_file, self.samplerate, numpy.concatenate(self.recording_data))
            print(f"保存完成: {self.output_file}")

    def _get_key_name(self):
        """获取按键的名称，用于友好提示"""
        if isinstance(self.record_key, Key):
            return self.record_key.name
        elif isinstance(self.record_key, KeyCode):
            return self.record_key.char
        return str(self.record_key)

    def on_press(self, key):
        """按键按下事件处理"""
        # 打印按键信息用于调试
        # print(f"按下键: {key}")
        try:
            # 检测控制键
            if key == self.record_key and not self.is_recording:
                print(f"按下键: {key}")
                threading.Thread(target=self.start_recording, daemon=True).start()
        except Exception as e:
            print(f"按键处理错误: {e}")

    def on_release(self, key):
        """按键松开事件处理"""
        # print(f"松开键: {key}")
        try:
            if key == self.record_key:
                self.stop_recording()
        except Exception as e:
            print(f"释放处理错误: {e}")

    def start_listening(self):
        """开始监听键盘事件"""
        key_name = self._get_key_name()
        print(f"按{key_name}开始录音，松开{key_name}停止录音")
        
        with Listener(on_press=self.on_press, on_release=self.on_release) as self.listener:
            self.listener.join()

if __name__ == "__main__":
    # 示例用法
    # 1. 使用默认的F8键
    recorder = AudioRecorder0(output_file="my_recording.wav")
    
    # 2. 自定义为F9键
    # recorder = AudioRecorder(output_file="my_recording.wav", record_key=Key.f9)
    
    # 3. 自定义为字母键，例如"r"键
    # recorder = AudioRecorder(output_file="my_recording.wav", record_key=KeyCode.from_char('r'))
    
    recorder.start_listening()
    