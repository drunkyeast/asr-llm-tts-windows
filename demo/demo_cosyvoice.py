import sys
sys.path.append('CosyVoice2/third_party/Matcha-TTS')
from cosyvoice.cli.cosyvoice import CosyVoice2
from cosyvoice.utils.file_utils import load_wav
import torchaudio

cosyvoice = CosyVoice2('CosyVoice2/pretrained_models/CosyVoice2-0.5B', load_jit=False, load_trt=False, load_vllm=False, fp16=False)

prompt_speech_16k = load_wav('CosyVoice2/asset/zero_shot_prompt.wav', 16000)
for i, j in enumerate(cosyvoice.inference_zero_shot('收到好友从远方寄来的生日礼物，那份意外的惊喜与深深的祝福让我心中充满了甜蜜的快乐，笑容如花儿般绽放。', '希望你以后能够做的比我还好呦。', prompt_speech_16k, stream=False)):
    torchaudio.save('zero_shot_{}.wav'.format(i), j['tts_speech'], cosyvoice.sample_rate)

"""
import sys
import os
import warnings
import logging
from contextlib import contextmanager

# 禁用所有警告
# warnings.filterwarnings("ignore")

# 禁用所有日志输出
# logging.basicConfig(level=logging.CRITICAL + 1)  # 设置一个高于CRITICAL的级别

# 重定向标准输出和错误的上下文管理器
@contextmanager
def silent_output():
    # 保存原始的stdout和stderr
    original_stdout = sys.stdout
    original_stderr = sys.stderr
    
    # 重定向到/dev/null或nul（Windows）
    devnull = open(os.devnull, 'w')
    sys.stdout = devnull
    sys.stderr = devnull
    
    try:
        yield
    finally:
        # 恢复原始的stdout和stderr
        sys.stdout = original_stdout
        sys.stderr = original_stderr
        devnull.close()

# 在静默上下文管理器中执行主程序
with silent_output():
    sys.path.append('CosyVoice2/third_party/Matcha-TTS')
    from cosyvoice.cli.cosyvoice import CosyVoice2
    from cosyvoice.utils.file_utils import load_wav
    import torchaudio

    cosyvoice = CosyVoice2(
        'CosyVoice2/pretrained_models/CosyVoice2-0.5B',
        load_jit=False,
        load_trt=False,
        load_vllm=False,
        fp16=False
    )

    prompt_speech_16k = load_wav('CosyVoice2/asset/zero_shot_prompt.wav', 16000)
    results = cosyvoice.inference_zero_shot(
        '收到好友从远方寄来的生日礼物，那份意外的惊喜与深深的祝福让我心中充满了甜蜜的快乐，笑容如花儿般绽放。',
        '希望你以后能够做的比我还好呦。',
        prompt_speech_16k,
        stream=False
    )
    
    for i, j in enumerate(results):
        torchaudio.save(f'zero_shot_{i}.wav', j['tts_speech'], cosyvoice.sample_rate)

"""