import queue
from queue import Queue
from threading import Thread
from threading import Event
import time
import os

# 隐藏pygame支持提示
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
import pygame
from pygame import mixer


class AudioPlayer:
    def __init__(
            self, 
            is_recording_event: Event, 
            playmusic_stopped_event: Event, 
            exit_event: Event, 
            playmusic_filename_queue: Queue,
            playeffect_filename_queue: Queue
            ):
        # 音频队列和停止事件
        self.is_recording_event = is_recording_event
        self.exit_event = exit_event
        self.playmusic_stopped_event = playmusic_stopped_event
        self.playmusic_filename_queue = playmusic_filename_queue
        self.playeffect_filename_queue = playeffect_filename_queue

        # 记录录音是否被中断
        self.was_interrupted = False

        # 初始化pygame音频混合器
        pygame.init()
        mixer.init()

        # 初始化成功
        self.playmusic_stopped_event.set()
        print("音频播放模块 pygame 混音器初始化成功...")
        
    def _play_loop(self):
        """播放循环，处理队列中的音频文件"""
        while not self.exit_event.is_set():
            # 提示音循环
            try:
                # 注意一定不要阻塞
                filename = self.playeffect_filename_queue.get(block=False)
                mixer.Sound(filename).play()
                self.playeffect_filename_queue.task_done()
            except queue.Empty:
                pass

            if self.is_recording_event.is_set():
                if not self.was_interrupted:
                    self._clear_queue(self.playeffect_filename_queue)
                    self.playmusic_stopped_event.set()
                    self.was_interrupted = True
                time.sleep(0.02)
                continue
            else:
                self.was_interrupted = False

            try:
                # 使用非阻塞方式获取队列元素，设置超时避免无限阻塞
                filename = self.playmusic_filename_queue.get(timeout=0.02)

                # 在播放前再次检查录音状态
                if self.is_recording_event.is_set():
                    self._clear_queue(self.playmusic_filename_queue)
                    self.playmusic_stopped_event.set()
                    self.was_interrupted = True
                    continue

                # 加载并播放音频
                # print(f"播放文件: {filename}")
                mixer.music.load(filename)
                mixer.music.play()

                # 播放过程中持续检查状态
                while mixer.music.get_busy():
                    if self.exit_event.is_set():
                        mixer.music.stop()
                        break
                    if self.is_recording_event.is_set():
                        mixer.music.stop()
                        # print(f"停止播放文件：{filename}")
                        # 加入延迟，防止其他线程在filename清空后又加入新的
                        time.sleep(0.15)
                        self._clear_queue(self.playmusic_filename_queue)
                        self.playmusic_stopped_event.set()
                        self.was_interrupted = True
                        break
                    time.sleep(0.02)

                # 播放完成后，标记任务完成
                self.playmusic_filename_queue.task_done()
            
            except queue.Empty:
                continue
                
        mixer.music.stop()
        self._clear_queue(self.playmusic_filename_queue)
        pygame.quit()

    def _clear_queue(self, queue: Queue):
        """清空队列中的所有音频文件"""
        while not queue.empty():
            try:
                queue.get_nowait()
                queue.task_done()
            except queue.Empty:
                break


    def start(self):
        """启动播放线程"""
        self._play_loop()
    

# 使用示例
if __name__ == "__main__":
    is_recording_event = Event()
    playmusic_stopped_event = Event()
    exit_event = Event()
    playmusic_filename_queue = Queue() 
    playeffect_filename_queue = Queue()
    
    # 模拟添加音频文件到队列
    def add_audio_files(playmusic_filename_queue):
        # 这里替换为你的WAV文件路径
        for i in range(100):
            # time.sleep(0.2)
            playmusic_filename_queue.put(f"zero_shot_{i}.wav")

    # 启动添加文件的线程
    add_thread = Thread(target=add_audio_files, args=(playmusic_filename_queue,), daemon=True)
    add_thread.start()

    player = AudioPlayer(
        is_recording_event=is_recording_event, 
        playmusic_stopped_event=playmusic_stopped_event, 
        exit_event=exit_event, 
        playmusic_filename_queue=playmusic_filename_queue,
        playeffect_filename_queue=playeffect_filename_queue
        )
    audio_player_thread = Thread(target=player.start, daemon=True)
    audio_player_thread.start()

    # 演示：运行3秒后停止播放并清空队列
    time.sleep(3)
    is_recording_event.set()
    playeffect_filename_queue.put(r"assets\waves\recording.wav")

    time.sleep(1)
    playeffect_filename_queue.put(r"assets\waves\recorded.wav")
    time.sleep(0.3)

    player.playmusic_stopped_event.wait()
    playmusic_stopped_event.set()
    is_recording_event.clear()

    # 启动添加文件的线程
    add_thread2 = Thread(target=add_audio_files, args=(playmusic_filename_queue,), daemon=True)
    add_thread2.start()
    print("add_audio_files 线程启动")

    time.sleep(4)
    exit_event.set()

    # 等待播放线程结束
    audio_player_thread.join()
    # 等待队列处理完成
    player.playmusic_filename_queue.join()
    print("所有任务处理完毕")

