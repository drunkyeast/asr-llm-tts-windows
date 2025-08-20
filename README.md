## 环境部署

### 前期准备

Windows

下载 [ffmpeg](https://ffmpeg.org/download.html) 并加入环境变量, 选择
Windows builds from gyan.dev ，选择 ffmpeg-git-essentials.7z。
解压后将 bin 加入环境变量 PATH 中


下载 [Ollama](https://ollama.com/download) ，打开 PowerShell 下载一个非思考模型

```PowerShell
ollama run qwen3:4b-instruct
```

 [Miniconda(清华源)](https://mirrors.tuna.tsinghua.edu.cn/anaconda/miniconda/)， 下载 Miniconda3-py313_25.5.1-1-Windows-x86_64.exe 版本，安装时勾选 `Add Miniconda3 to my PATH environment variable`

打开 PowerShell ，如果想要在 PowerShell 使用 conda ，执行以下。若不执行，后续操作需要在 Anaconda PowerShell Prompt 中进行

```PowerShell
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
conda init
```

加入信任链接，安装虚拟环境，配置镜像源

```PowerShell
conda tos accept --override-channels --channel  https://repo.anaconda.com/pkgs/main
conda tos accept --override-channels --channel  https://repo.anaconda.com/pkgs/r
conda tos accept --override-channels --channel  https://repo.anaconda.com/pkgs/msys2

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

SenseVoice 下载，配置环境，运行 python 脚本自动下载模型,等待显示成功。默认下载模型位置为 `.cache\modelscope\hub\models\iic`，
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