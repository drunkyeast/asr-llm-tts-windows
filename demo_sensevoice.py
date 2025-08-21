import pathlib
from funasr import AutoModel
from funasr.utils.postprocess_utils import rich_transcription_postprocess

# 获取默认模型地址，并转化为字符串
model_dir = str(pathlib.Path.home()) + "/.cache/modelscope/hub/models/iic"

model = AutoModel(
    model=model_dir + "/SenseVoiceSmall",
    trust_remote_code=True,
    disable_update=True,
    remote_code="./SenseVoice/model.py",
    vad_model=model_dir + "/speech_fsmn_vad_zh-cn-16k-common-pytorch",
    vad_kwargs={"max_single_segment_time": 30000},
    # device="cpu",
    device="cuda:0",
)

res = model.generate(
    input=model_dir + "/SenseVoiceSmall/example/zh.mp3",
    cache={},
    language="auto", 
    use_itn=True,
    batch_size_s=60,
    merge_vad=True,  #
    merge_length_s=15,
)
text = rich_transcription_postprocess(res[0]["text"])
print(text)
