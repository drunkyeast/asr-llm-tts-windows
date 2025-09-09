import sys
import os
import warnings
import logging
from contextlib import contextmanager
import tqdm
from functools import wraps
from pathlib import Path

from get_filenames import GetFilename

class CosyVoiceWrapper:
    def __init__(
            self, 
            model_path='CosyVoice2/pretrained_models/CosyVoice2-0.5B', 
            show_logs=True, 
            show_warnings=True, 
            show_print=True,
            show_tqdm=True,
            matcha_tts_path='CosyVoice2/third_party/Matcha-TTS',
            default_text='',
            default_text_path='assets/texts/test.txt',
            prompt_text='',
            prompt_path='assets/prompts',
            prompt_text_file='康辉01.txt',
            prompt_audio_file='康辉01.wav',
            delete_audio=False
            ):
        """
        如果直接输入text，则忽略text_path内容
        如果直接输入prompt_text，则忽略prompt_text_file内容，不过感觉prompt_text完全用不上
        """
        self.model_path = model_path
        self.show_logs = show_logs
        self.show_warnings = show_warnings
        self.show_print = show_print  # 新增参数控制print
        self.show_tqdm = show_tqdm  # 新增参数控制tqdm
        self.matcha_tts_path = matcha_tts_path
        self.default_text = default_text
        self.default_text_path = default_text_path
        self.prompt_text = prompt_text
        # 找到prompt文件夹
        self.prompt_path = prompt_path
        self.prompt_text_file = prompt_text_file
        self.prompt_audio_file = prompt_audio_file
        self.get_filename = GetFilename("temps/cosyvoice_", ".wav")
        self.delete_audio = delete_audio
        # 所有的生成的文件
        self.filenames = []
        # 获取prompts文件夹下的所有文件
        self.prompt_files = []
        # 可用的prompts
        self.prompts = []
        
        
        # 根据参数配置日志和警告
        self._configure_logging()
        self._configure_warnings()

        # 初始化prompts
        self._initialize_prompt_files()
        
        # 导入并初始化模型
        self.cosyvoice = self._initialize_model()
        # 初始化提示词文件
        self._initialize_prompt()

    def _initialize_prompt_files(self):
        """
        读取文件夹内的所有prompt文件
        """
        foder_path = Path(self.prompt_path)
        self.prompt_files = [f.name for f in foder_path.iterdir() if f.is_file()]   
        # 找到所有txt文件的文件名
        txt_files = set()
        for file in self.prompt_files:
            if file.lower().endswith('.txt'):
                core_name = file[:-4].strip()
                txt_files.add(core_name)
        
        # 检查是否有对应的wav文件,并加入prompts列表
        for file in self.prompt_files:
            if file.lower().endswith('.wav'):
                core_name = file[:-4].strip()
                if core_name in txt_files:
                    self.prompts.append(core_name)
                    

        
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
        """
        读取一个prompt的txt文件
        """
        if self.prompt_text == '':
            with open(self.prompt_path + "/" + self.prompt_text_file, 'r', encoding='utf-8') as f:
                self.prompt_text = f.read()
    
    def _initialize_model(self):
        """初始化CosyVoice模型"""
        sys.path.append(self.matcha_tts_path)
        from cosyvoice.cli.cosyvoice import CosyVoice2
        
        return CosyVoice2(self.model_path,load_jit=False,load_trt=False,load_vllm=False,fp16=False)
    
    # 添加一个上下文管理器用于临时控制tqdm
    @contextmanager
    def _tqdm_controls(self):
        """
        完全看不懂这这段代码，豆包写的
        """
        if not self.show_tqdm:
            # 保存原始的tqdm构造函数
            original_init = tqdm.tqdm.__init__
            
            # 定义新的构造函数，强制禁用进度条
            @wraps(original_init)
            def new_init(self, *args, **kwargs):
                # 无论传入什么参数，强制设置disable=True
                kwargs['disable'] = True
                original_init(self, *args, **kwargs)
            
            # 替换tqdm的构造函数
            tqdm.tqdm.__init__ = new_init
            
            try:
                yield
            finally:
                # 恢复原始构造函数
                tqdm.tqdm.__init__ = original_init
        else:
            yield

    def generate_audio(
            self, 
            text='',
            text_path=''
            ):
        """生成语音并保存为WAV文件"""
        from cosyvoice.utils.file_utils import load_wav
        import torchaudio
        
        # 加载提示音频
        prompt_speech_16k = load_wav(self.prompt_path + "/" + self.prompt_audio_file, 16000)

        if text_path == '':
            text_path = self.default_text_path
        
        if text == '':
            with open(text_path, 'r', encoding='utf-8') as f:
                text = f.read()

        with self._tqdm_controls():
            # 生成语音
            results = self.cosyvoice.inference_zero_shot(
                text,
                self.prompt_text,
                prompt_speech_16k
            )
            # 保存生成的音频
            output_files = []
            for i, result in enumerate(results):
                output_path = self.get_filename.get_filename()
                torchaudio.save(output_path, result['tts_speech'], self.cosyvoice.sample_rate)
                output_files.append(output_path)
                
                # 只有允许print时才输出
                if self.show_print:
                    print(f"已保存音频文件: {output_path}")
                self.filenames.append(output_path)

        return output_files
    
    def __del__(self):
        if self.delete_audio:
            for file in self.filenames:
                os.remove(file)

# 使用示例
if __name__ == "__main__":
    # 初始化模型
    cosyvoice = CosyVoiceWrapper(show_tqdm=False, show_print=False, show_logs=False, show_warnings=False)
    print(cosyvoice.prompts)
    # 生成音频
    files = cosyvoice.generate_audio()
    
    print(f"所有音频生成完成，共生成 {len(files)} 个文件")
    print(f"检测到可用的音色库:{files}")
    del cosyvoice
    print("模型已删除")
    