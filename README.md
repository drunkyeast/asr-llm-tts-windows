## 环境部署

### 前期准备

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

SenseVoice 下载，配置环境，运行 python 脚本自动下载模型,等待显示成功。默认下载模型位置为 `.cache\modelscope\hub\models\iic`，
其中 `speech_fsmn_vad_zh-cn-16k-common-pytorch` 是 AuroModel 类的 `vad_model` 参数, `SenseVoiceSmall` 是 AuroModel 类的 `model` 参数。

```
git clone https://github.com/FunAudioLLM/SenseVoice.git
conda create -n sensevoice python=3.10 -y
conda activate sensevoice
cd SenseVoice
pip install -r requirements.txt
python demo1.py
```
如果成功被翻译，说明模型下载成功。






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


```
