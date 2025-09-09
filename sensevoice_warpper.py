import pathlib
from funasr import AutoModel
from funasr.utils.postprocess_utils import rich_transcription_postprocess
from contextlib import contextmanager
import tqdm
from functools import wraps


class SenseVoiceWrapper:
    def __init__(self,
                 model_dir: str=str(pathlib.Path.home()) + "/.cache/modelscope/hub/models/iic",
                 stt_model: str="SenseVoiceSmall",
                 vad_model: str="speech_fsmn_vad_zh-cn-16k-common-pytorch",
                 device: str="cuda:0",
                 show_tqdm: bool=True
                 ):
        self.model_dir = model_dir
        self.stt_model = model_dir + "/" + stt_model
        self.vad_model = model_dir + "/" + vad_model
        self.device = device

        self.show_tqdm = show_tqdm

        self.model = AutoModel(
            model=self.stt_model,
            trust_remote_code=True,
            disable_update=True,
            remote_code="./SenseVoice/model.py",
            vad_model=self.vad_model,
            vad_kwargs={"max_single_segment_time": 30000},
            device=self.device,
        )

    @contextmanager
    def _tqdm_controls(self):
        """
        添加一个上下文管理器用于临时控制tqdm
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

    def transcribe(self, audio_path: str=""):
        """
        转录音频文件
        """
        with self._tqdm_controls():
            # 用于测试的默认音频
            if audio_path == "":
                audio_path = self.model_dir + "/SenseVoiceSmall/example/zh.mp3"
            res = self.model.generate(
                input=audio_path,
                cache={},
                language="auto", 
                use_itn=True,
                batch_size_s=60,
                merge_vad=True, 
                merge_length_s=15,
            )
            text = rich_transcription_postprocess(res[0]["text"])
            return text
    

if __name__ == "__main__":
    wrapper = SenseVoiceWrapper(show_tqdm=False)
    print(wrapper.transcribe())
    print(wrapper.transcribe())
    print(wrapper.transcribe(audio_path=r"assets\prompts\康辉01.wav"))