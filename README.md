## 环境部署
### 前期准备

下载 [Ollama](https://ollama.com/download) ，打开 PowerShell
```PowerShell
ollama run qwen2.5:0.5b
```

安装 [Anaconda(清华源)](https://mirrors.tuna.tsinghua.edu.cn/anaconda/archive/)， 下载 Anaconda3-2025.06 版本

加入系统环境 PATH， 右键 `win` -> 系统 -> 高级系统设置 -> 环境变量 -> 系统变量 - `Path`
```
C:\ProgramData\anaconda3
C:\ProgramData\anaconda3\Scripts
C:\ProgramData\anaconda3\Library\bin
```

打开 PowerShell
```PowerShell
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
conda init
conda create -n llmspeech python=3.10 -y
conda activate llmspeech
python -m pip install -i https://mirrors.tuna.tsinghua.edu.cn/pypi/web/simple --upgrade pip
pip config set global.index-url https://mirrors.tuna.tsinghua.edu.cn/pypi/web/simple
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/free/
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/main/
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/cloud/pytorch/
conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/cloud/pytorch/linux-64/
conda config --set show_channel_urls yes
conda upgrade pip

```



SenseVoice 下载，配置环境，运行 python 脚本自动下载模型,等待显示成功。默认下载模型位置为 `C:\Users\ys\.cache\modelscope\hub\models\iic`，
其中 `speech_fsmn_vad_zh-cn-16k-common-pytorch` 是 AuroModel 类的 `vad_model` 参数, `SenseVoiceSmall` 是 AuroModel 类的 `model` 参数。
```
git clone https://github.com/FunAudioLLM/SenseVoice.git
conda create -n sensevoice python=3.10 -y
conda activate sensevoice
cd SenseVoice
pip install -r requirements.txt
pip install fastapi uvicorn aiofiles
python
try:
    from funasr import AutoModel
    from funasr.utils.postprocess_utils import rich_transcription_postprocess
    model_dir = "iic/SenseVoiceSmall"
    model = AutoModel(disable_update=True,model=model_dir,trust_remote_code=True,remote_code="./model.py",vad_model="fsmn-vad",vad_kwargs={"max_single_segment_time": 30000},device="cuda:0",)
    res = model.generate(input=f"{model.model_path}/example/zh.mp3",cache={},language="auto",use_itn=True,batch_size_s=60,merge_vad=True,merge_length_s=15,)
    text = rich_transcription_postprocess(res[0]["text"])
    print(text)
    if text == "开放时间早上9点至下午5点。":
        for i in range(10):
            print("SenseVoice\n")
        print(" 🌟 \033[92m环境配置成功！模型下载成功！\033[0m🌟")
    else:
        for i in range(10):
            print("SenseVoice\n")
        print("\033[91m环境或模型下载失败！\033[0m")
except Exception as e:
    print(" \033[91m环境或模型下载失败！\033[0m")
    print("错误信息：", e)


```
把 SenseVoiceAPI.py 放在 SenseVoice 目录下，运行
```
python SenseVoiceAPI.py

```

CosyVoice,默认下载模型位置在 pretrained_models/CosyVoice2-0.5B
```
git clone --recursive https://github.com/FunAudioLLM/CosyVoice.git
cd CosyVoice
git submodule update --init --recursive
conda create -n cosyvoice -y python=3.10
conda activate cosyvoice
conda install -y -c conda-forge pynini==2.1.5
pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host=mirrors.aliyun.com
python
from modelscope import snapshot_download
snapshot_download('iic/CosyVoice2-0.5B', local_dir='pretrained_models/CosyVoice2-0.5B')
python
try:    
    import sys
    sys.path.append('third_party/Matcha-TTS')
    from cosyvoice.cli.cosyvoice import CosyVoice, CosyVoice2
    from cosyvoice.utils.file_utils import load_wav
    import torchaudio
    cosyvoice = CosyVoice2('pretrained_models/CosyVoice2-0.5B', load_jit=False, load_trt=False, load_vllm=False, fp16=False)
    prompt_speech_16k = load_wav('./asset/zero_shot_prompt.wav', 16000)
    for i, j in enumerate(cosyvoice.inference_zero_shot('收到好友从远方寄来的生日礼物，那份意外的惊喜与深深的祝福让我心中充满了甜蜜的快乐，笑容如花儿般绽放。', '希望你以后能够做的比我还好呦。', prompt_speech_16k, stream=False)):
        torchaudio.save('zero_shot_{}.wav'.format(i), j['tts_speech'], cosyvoice.sample_rate)
    for i in range(10):
        print("CosyVoice2\n")
    print(" 🌟 \033[92m环境配置成功！模型下载成功！\033[0m🌟")
except Exception as e:
    print(" \033[91m环境或模型下载失败！\033[0m")
    print("错误信息：", e)


```