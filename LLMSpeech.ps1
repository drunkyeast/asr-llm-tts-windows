# 切换到脚本所在目录
Set-Location $PSScriptRoot

# 激活conda环境
conda activate llmspeech

# 运行Python程序
python LLMSpeech.py

# 延迟
Start-Sleep -Seconds 1.7

