import sys
import os
import warnings
import logging
from contextlib import contextmanager
# os.environ["TQDM_DISABLE"] = "1"  # 禁用tqdm进度条

class CosyVoiceWrapper:
    def __init__(
            self, 
            model_path='CosyVoice2/pretrained_models/CosyVoice2-0.5B', 
            show_logs=True, 
            show_warnings=True, 
            allow_print=True,
            matcha_tts_path='CosyVoice2/third_party/Matcha-TTS',
            default_text='',
            default_text_path='assets/texts/test.txt',
            prompt_text='',
            prompt_text_path='assets\prompts\康辉01.txt',
            prompt_audio_path='assets\prompts\康辉01.wav'
            ):
        """
        如果直接输入text，则忽略text_path内容
        如果直接输入prompt_text，则忽略prompt_text_path内容，不过感觉prompt_text完全用不上
        """
        self.model_path = model_path
        self.show_logs = show_logs
        self.show_warnings = show_warnings
        self.allow_print = allow_print  # 新增参数控制print
        self.matcha_tts_path = matcha_tts_path
        self.default_text = default_text
        self.default_text_path = default_text_path
        self.prompt_text = prompt_text
        self.prompt_text_path = prompt_text_path
        self.prompt_audio_path = prompt_audio_path
        
        # 根据参数配置日志和警告
        self._configure_logging()
        self._configure_warnings()
        
        # 导入并初始化模型
        self.cosyvoice = self._initialize_model()
        self._initialize_prompt()
        
    def _configure_logging(self):
        if not self.show_logs:
            # 禁用所有日志
            logging.basicConfig(level=logging.CRITICAL + 1)
    
    def _configure_warnings(self):
        """配置警告输出"""
        if not self.show_warnings:
            # 忽略所有警告
            warnings.filterwarnings("ignore")
        else:
            # 显示所有警告
            warnings.filterwarnings("default")

    def _initialize_prompt(self):
        if self.prompt_text == '':
            with open(self.prompt_text_path, 'r', encoding='utf-8') as f:
                self.prompt_text = f.read()
    
    def _initialize_model(self):
        """初始化CosyVoice模型"""
        sys.path.append(self.matcha_tts_path)
        from cosyvoice.cli.cosyvoice import CosyVoice2
        
        return CosyVoice2(self.model_path,load_jit=False,load_trt=False,load_vllm=False,fp16=False)
    
    def generate_audio(
            self, 
            text='',
            text_path=''
            ):
        """生成语音并保存为WAV文件"""
        from cosyvoice.utils.file_utils import load_wav
        import torchaudio
        
        # 加载提示音频
        prompt_speech_16k = load_wav(self.prompt_audio_path, 16000)

        if text_path == '':
            text_path = self.default_text_path
        
        if text == '':
            with open(text_path, 'r', encoding='utf-8') as f:
                text = f.read()

        # 生成语音
        results = self.cosyvoice.inference_zero_shot(
            text,
            self.prompt_text,
            prompt_speech_16k
        )
        
        # 保存生成的音频
        output_files = []
        for i, result in enumerate(results):
            output_path = f"temps/output_{i}.wav"
            torchaudio.save(output_path, result['tts_speech'], self.cosyvoice.sample_rate)
            output_files.append(output_path)
            
            # 只有允许print时才输出
            if self.allow_print:
                print(f"已保存音频文件: {output_path}")
        
        return output_files

# 使用示例
if __name__ == "__main__":
    # 初始化模型
    cosyvoice = CosyVoiceWrapper()

    # 生成音频
    files = cosyvoice.generate_audio(
        text='你好，我是康辉，我是一个中国人'
    )
    
    print(f"所有音频生成完成，共生成 {len(files)} 个文件")