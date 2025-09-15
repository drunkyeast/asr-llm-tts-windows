## 1. 项目名称 LLMSpeech

通过开源项目：语音转文字模型 SenseVoice，文字转语音模型 CosyVoice2，大语言模型服务 Ollama，键盘鼠标宏 KeymouseGo。LLMSPeech 可实现地语音聊天、控制电脑做出简单操作的功能。


## 2. 环境部署

### 2.1. 前期准备

Windows

安装 Git


下载 [ffmpeg](https://ffmpeg.org/download.html) 并加入环境变量, 选择
Windows builds from gyan.dev ，选择 ffmpeg-git-essentials.7z。
解压后将 bin 加入环境变量 PATH 中

下载 [Ollama](https://ollama.com/download) ，打开 PowerShell 下载一个非思考模型。qwen3 0.6b 版本用于测试连通性，qwen3:4b-instruct用于测试prompt，qwen:3：32b-q8_0 用于 RTX8000 进行推理，需要传递思考参数。

```PowerShell
ollama run qwen3:qwen3:0.6b
ollama run qwen3:4b-instruct
ollama run qwen3:32b-q8_0
```

### 2.2. 安装虚拟环境

 [Miniconda(清华源)](https://mirrors.tuna.tsinghua.edu.cn/anaconda/miniconda/)， 下载 Miniconda3-py313_25.5.1-1-Windows-x86_64.exe 版本，安装时勾选 `Add Miniconda3 to my PATH environment variable`

打开 PowerShell ，如果想要在 PowerShell 使用 conda ，开发环境可执行以下:添加权限，Y 确认，初始化，取消base环境自启动，关闭 PowerShell。若不执行，后续操作需要在 Anaconda PowerShell Prompt 中进行

```PowerShell
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
conda init
conda config --set auto_activate_base false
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

### 2.3. 单独测试各个模块和环境配置，可省略

#### 2.3.1. 安装 SenseVoice， 下载环境可省略

SenseVoice 下载，配置环境，运行 python 脚本自动下载模型,等待显示成功。默认下载模型位置为 `.cache\modelscope\hub\models\iic`，
其中 `speech_fsmn_vad_zh-cn-16k-common-pytorch` 是 AuroModel 类的 `vad_model` 参数, `SenseVoiceSmall` 是 AuroModel 类的 `model` 参数。

```
git clone https://github.com/FunAudioLLM/SenseVoice.git
conda create -n sensevoice python=3.10 -y
conda activate sensevoice
cd SenseVoice
pip install -r requirements.txt
```

如果有英伟达显卡，最好使用 CUDA,这个命令在 CosyVoice 中也有

```
pip install torch==2.3.1+cu121 torchaudio==2.3.1+cu121 -f https://download.pytorch.org/whl/torch_stable.html
```

检测是否安装成功
```python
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

将 demo_sensevoice.py 复制到 LLMSpeech 目录下，应该可以运行


#### 2.3.2. 安装 CosyVoice，下载环境可省略

CosyVoice,默认下载模型位置在 pretrained_models/CosyVoice2-0.5B

```
git clone --recursive https://github.com/FunAudioLLM/CosyVoice.git
cd CosyVoice
git submodule update --init --recursive
conda create -n cosyvoice -y python=3.10
conda activate cosyvoice
conda install -y -c conda-forge pynini==2.1.5
pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host=mirrors.aliyun.com
```
其中 onnxruntime 需要连接微软相关网站，镜像站没有。pytorch 可以安装 cpu 版本，速度会慢。

下载 CosyVoice2-0.5B 模型
```python
from modelscope import snapshot_download
snapshot_download('iic/CosyVoice2-0.5B', local_dir='pretrained_models/CosyVoice2-0.5B')
```

检测是否安装成功
```python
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
**【重要】** 把 CosyVoice重命名为 CosyVoice2, 然后把里面的 cosyvoice 文件夹复制到 LLMSpeech 根目录， demo_cosyvoice.py 也复制到 LLMSpeech 根目录，应该可以直接运行。

至此， CosyVoice 还有一个小问题，就是无法断网运行。将 assets/pys/wetext.py 覆盖复制到 wetext 包，参考路径 `C:\Users\yourname\miniconda3\envs\cosyvoice\Lib\site-packages\wetext` 这样 wetext 就不会在每次启动时联网了

#### 2.3.3. 安装 KeymouseGo，下载环境可省略

```powershell
git clone https://github.com/taojy123/KeymouseGo.git
cd KeymouseGo
pip install -r requirements-windows.txt

```

### 2.4. 配置环境

#### 2.4.1 安装依赖

```powershell
pip install -r requirements.txt
```

4.1.1 如果没有英伟达显卡，就注释掉第一行 `--extra-index-url https://download.pytorch.org/whl/cu121`，此时会会安装 pytorch cpu 版本，速度会慢。

4.1.2如果网络连接不畅，可以下载 [UsbEAm Hosts Editor](https://www.dogfight360.com/blog/18627/)，自动优化 github, pytorch, ollama 的 host 文件。

4.1.3 此时程序中的 wetext 会在启动时自动联网， LLMSpeech 无法断网运行。将 assets/pys/wetext.py 覆盖复制到 wetext 包，参考路径 `C:\Users\yourname\miniconda3\envs\llmspeech\Lib\site-packages\wetext` 这样 wetext 就不会在每次启动时联网了

#### 2.4.2 克隆必要仓库

```powershell
git clone https://github.com/FunAudioLLM/SenseVoice.git
git clone https://github.com/taojy123/KeymouseGo.git
git clone --recursive https://github.com/FunAudioLLM/CosyVoice.git
cd CosyVoice
git submodule update --init --recursive
```
将 CosyVoice 重命名为 CosyVoice2, 然后把里面的 cosyvoice 文件夹复制到 LLMSpeech 根目录

#### 2.4.3 安装 CosyVoice-0.5B 模型

```powershell
python demo/download_cosyvoice-0.5B.py
```

#### 2.4.4 下载其他模型

将 demo 文件夹下的 demo_cosyvoice.py 和 demo_sensevoice.py 复制到 LLMSpeech 根目录运行。
其中运行 demo_sensevoice.py 后会自动下载需要的模型。

### 2.5. 运行

运行 LLMSpeech.py 即可

#### 2.5.1 双击运行

如果是 Windows 10 系统需要去应用商店自行下载 Windows Terminal，Windows 11 自带 Windows Terminal。
双击 LLMSpeech.bat 即可运行。