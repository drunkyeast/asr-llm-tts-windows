### 环境部署

安装 Anaconda 并加入系统环境 PATH，打开 PowerShell
```
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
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
    print("\033[92m环境或模型下载失败！\033[0m")


```
把 SenseVoiceAPI.py 放在 SenseVoice 目录下，运行
```
python SenseVoiceAPI.py

```
