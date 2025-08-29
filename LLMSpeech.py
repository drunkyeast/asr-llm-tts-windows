from threading import Thread

class LLMSpeech:
    def __init__(self):
        self.audio_recorder = AudioRecorder()
        self.audio_player = AudioPlayer()
        self.control = Control()
        self.nlp = NLP()
        self.stt = STT()
        self.tts = TTS()
        self.threads = []

    self.start(self):
        # 为每个模块创建线程
        # 1. 音频录制线程
        recorder_thread = Thread(target=self.audio_recorder.start, daemon=True) 
        self.threads.append(recorder_thread)
    
        # 2. 音频播放线程
        player_thread = Thread(target=self.audio_player.start, daemon=True)
        self.threads.append(player_thread)
        
        # 3. 控制线程
        control_thread = Thread(target=self.control.start, daemon=True)
        self.threads.append(control_thread)
    
        # 4. 自然语言处理线程
        nlp_thread = Thread(target=self.nlp.start, daemon=True)
        self.threads.append(nlp_thread)
    
        # 5. 语音识别线程
        stt_thread = Thread(target=self.stt.start, daemon=True)
        self.threads.append(stt_thread)
    
        # 6. 语音合成线程
        tts_thread = Thread(target=self.tts.start, daemon=True)
        self.threads.append(tts_thread)
    
        # 启动所有线程
        for thread in self.threads:
            thread.start()

        # 打印线程信息
        for thread in self.threads:
            print(f"Thread {thread.name} is daemon: {thread.daemon}")

        # 主线程处理逻辑
        try:
            # 循环等待，直到收到关闭事件
            while not shared_queues.shutdown_event.is_set():
                time.sleep(0.5)
                # 这里添加GUI事件处理逻辑
        except KeyboardInterrupt:
            print("Shutting down...")
            shared_queues.shutdown_event.set()

if __name__ == "__main__":
    llm_speech = LLMSpeech()
    llm_speech.start()