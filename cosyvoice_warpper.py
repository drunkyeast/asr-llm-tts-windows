import sys
import os
import warnings
import logging
from contextlib import contextmanager
# os.environ["TQDM_DISABLE"] = "1"  # 禁用tqdm进度条

class CosyVoiceWrapper:
    def __init__(self, model_path, load_jit=False, load_trt=False, load_vllm=False, fp16=False, 
                 show_logs=False, show_warnings=False, allow_print=True):
        """
        初始化CosyVoice封装类
        
        参数:
            model_path: 模型路径
            load_jit: 是否加载JIT模型
            load_trt: 是否加载TRT模型
            load_vllm: 是否加载vllm
            fp16: 是否使用fp16精度
            show_logs: 是否显示日志信息
            show_warnings: 是否是否显示警告信息
            allow_print: 是否允许print输出（新增参数）
        """
        self.model_path = model_path
        self.load_jit = load_jit
        self.load_trt = load_trt
        self.load_vllm = load_vllm
        self.fp16 = fp16
        self.show_logs = show_logs
        self.show_warnings = show_warnings
        self.allow_print = allow_print  # 新增参数控制print
        
        # 根据参数配置日志和警告
        self._configure_logging()
        self._configure_warnings()
        
        # 导入并初始化模型
        self.cosyvoice = self._initialize_model()
        
    def _configure_logging(self):
        """配置日志输出"""
        if not self.show_logs:
            # 禁用所有日志
            logging.basicConfig(level=logging.CRITICAL + 1)
            # 单独设置一些常见库的日志级别
            for logger_name in ['diffusers', 'onnxruntime', 'modelscope']:
                logging.getLogger(logger_name).setLevel(logging.CRITICAL + 1)
    
    def _configure_warnings(self):
        """配置警告输出"""
        if not self.show_warnings:
            # 忽略所有警告
            warnings.filterwarnings("ignore")
        else:
            # 显示所有警告
            warnings.filterwarnings("default")
    
    @contextmanager
    def _conditional_silence(self):
        """根据配置条件性地静默输出流（包括print）"""
        # 判断是否需要静默：不显示日志且不显示警告且不允许print
        should_silence = not (self.show_logs or self.show_warnings or self.allow_print)
        
        if should_silence:
            # 同时重定向stdout（print）和stderr
            original_stdout = sys.stdout
            original_stderr = sys.stderr
            devnull = open(os.devnull, 'w')
            sys.stdout = devnull
            sys.stderr = devnull
            
            try:
                yield
            finally:
                # 恢复原始输出流
                sys.stdout = original_stdout
                sys.stderr = original_stderr
                devnull.close()
        else:
            yield
    
    def _initialize_model(self):
        """初始化CosyVoice模型"""
        with self._conditional_silence():
            sys.path.append('CosyVoice2/third_party/Matcha-TTS')
            from cosyvoice.cli.cosyvoice import CosyVoice2
            
            return CosyVoice2(
                self.model_path,
                load_jit=self.load_jit,
                load_trt=self.load_trt,
                load_vllm=self.load_vllm,
                fp16=self.fp16
            )
    
    def generate_audio(self, text, prompt_text, prompt_audio_path, output_prefix="zero_shot", stream=False):
        """生成语音并保存为WAV文件"""
        from cosyvoice.utils.file_utils import load_wav
        import torchaudio
        
        # 加载提示音频
        prompt_speech_16k = load_wav(prompt_audio_path, 16000)
        
        # 生成语音
        with self._conditional_silence():
            results = self.cosyvoice.inference_zero_shot(
                text,
                prompt_text,
                prompt_speech_16k,
                stream=stream
            )
        
        # 保存生成的音频
        output_files = []
        for i, result in enumerate(results):
            output_path = f"{output_prefix}_{i}.wav"
            torchaudio.save(output_path, result['tts_speech'], self.cosyvoice.sample_rate)
            output_files.append(output_path)
            
            # 只有允许print时才输出
            if self.allow_print:
                print(f"已保存音频文件: {output_path}")
        
        return output_files

# 使用示例
if __name__ == "__main__":
    # 完全静默模式（不显示任何输出，包括print）
    tts = CosyVoiceWrapper(
        'CosyVoice2/pretrained_models/CosyVoice2-0.5B',
        load_jit=False,
        load_trt=False,
        load_vllm=False,
        fp16=False,
        show_logs=True,
        show_warnings=True,
        allow_print=True  # 禁用print输出
    )
    
    # 读取文件
    with open(r'assets\texts\保卫我们的现代生活.txt', 'r', encoding='utf-8') as f:
        text = f.read()

    # 生成音频（不会有任何终端输出）
    files = tts.generate_audio(
        # text='收到好友从远方寄来的生日礼物，那份意外的惊喜与深深的祝福让我心中充满了甜蜜的快乐，笑容如花儿般绽放。',
        text=text,
        prompt_text='是社会文明进步的基础，是民族昌盛和国家富强的重要标志。',
        prompt_audio_path='assets\prompts\康辉01.wav',
        output_prefix="zero_shot"
    )
    
    print(f"所有音频生成完成，共生成 {len(files)} 个文件")