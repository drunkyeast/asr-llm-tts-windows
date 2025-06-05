from funasr import AutoModel
from funasr.utils.postprocess_utils import rich_transcription_postprocess
from fastapi import FastAPI, File, UploadFile, HTTPException
from pathlib import Path
from aiofiles import open as aio_open
import uvicorn
import time
import asyncio

# SpeechToTextAPI 全局参数设置，如果自己有模型
STT_MODEL_PATH = None
ASR_MODEL_PATH = None
# 接收到的 wav 文件夹路径，默认为 uploads
UPLOAD_PATH = None
# 强制保留或者删除 wav 文件，默认为 None，由客户端决定。TRUE 强制删除，FALSE 强制保留
FORCE_REMOVE = None
# 服务地址和端口，端口要写成整数
HOST = "0.0.0.0"
PORT = 18080
# API 路径
API_TRANSCRIBE = "/api/transcribe"
API_HEALTHCHECK = "/api/health"


class SenseVoiceService:
    """根据官方 demo1.py 修改"""
    def __init__(self):
        # 默认模型路径
        DEFAULT_STT_MODEL_PATH = "iic/SenseVoiceSmall"
        DEFAULT_ASR_MODEL_PATH = "fsmn-vad"
        stt_model = STT_MODEL_PATH if STT_MODEL_PATH else DEFAULT_STT_MODEL_PATH
        asr_model = ASR_MODEL_PATH if ASR_MODEL_PATH else DEFAULT_ASR_MODEL_PATH
        print(f"使用 STT 模型: {stt_model}")
        print(f"使用 ASR 模型: {asr_model}")
        # 初始化模型
        self.model = AutoModel(
            # 禁止更新 funasr，否则网不好经常卡死
            disable_update=True,
            model=stt_model,
            trust_remote_code=True,
            remote_code="./model.py",
            vad_model=asr_model,
            vad_kwargs={"max_single_segment_time": 30000},
            device="cuda:0",
        )

    def recognize(self, audio_file_path = '') -> str:
        try:
            start_time = time.time()
            # 默认使用示例音频文件
            if audio_file_path == '':
                audio_file_path = self.model.model_path + "/example/zh.mp3"
            res = self.model.generate(
                input=audio_file_path,
                cache={},
                language="auto",  # "zh", "en", "yue", "ja", "ko", "nospeech"
                use_itn=True,
                batch_size_s=60,
                merge_vad=True,
                merge_length_s=15,
            )
            text = rich_transcription_postprocess(res[0]["text"])
            process_time = time.time() - start_time
            print(f"语音识别完成，耗时 {process_time:.3f} 秒")
            return text
        except Exception as e:
            print(f"语音识别失败: {str(e)}")
            raise HTTPException(status_code=500, detail=f"语音识别失败: {str(e)}")

# 可能要改的：接收文件路径
class SpeechToTextAPI:
    def __init__(self):
        # 接收到的 wav 文件夹路径
        DEFAULT_UPLOAD_PATH = "uploads"
        upload_path = UPLOAD_PATH if UPLOAD_PATH else DEFAULT_UPLOAD_PATH
        self.upload_dir = Path(upload_path)
        self.upload_dir.mkdir(exist_ok=True)
        # 启动服务
        self.api_name = "SenseVoice 语音识别 API 服务"
        self.app = FastAPI(title=self.api_name)
        self.stt_service = SenseVoiceService()
        self._register_routes()

    def _register_routes(self):
        @self.app.post(API_TRANSCRIBE, response_model=dict)
        async def transcribe_audio(
            file: UploadFile = File(..., description="上传的 WAV 文件"),
            # 参数
            data: dict = {}
        ):
            return await self._transcribe_audio(file, data)
        
        @self.app.get(API_HEALTHCHECK)
        async def health_check():
            """健康检查"""
            return {
                "status": "healthy", 
                "service": self.api_name,
                "model": self.stt_service.model.model_path,
                "upload_path": str(self.upload_dir),
                }
        
        @self.app.on_event("startup")
        async def startup_event():
            asyncio.create_task(self._print_startup_banner_delayed())

    async def _print_startup_banner_delayed(self):
        """延迟打印启动信息"""
        await asyncio.sleep(0.2)
        GREEN = "\033[92m"
        BOLD = "\033[1m"
        RESET = "\033[0m"
        print(f"{GREEN}{BOLD}=" * 50)
        print(f"🌟 {self.api_name} 启动成功🌟")
        print(f"API: http://{HOST}:{PORT}{API_TRANSCRIBE}")
        print(f"=" * 50 + f"{RESET}\n")
        
    async def _transcribe_audio(self, file: UploadFile, data: dict = {}):
        # 判断文件格式
        file_size = file.size
        filename = file.filename
        if not filename.endswith(".wav"):
            raise HTTPException(status_code=400, detail="仅支持 WAV 文件")
        
        # 保存文件
        file_path = self.upload_dir / filename
        try:
            with open(file_path, "wb") as buffer:
                buffer.write(await file.read())
                print(f"文件已保存: {file_path}, 大小: {file_size:,} 字节")
        except Exception as e:
            print(f"保存文件失败: {str(e)}")
            raise HTTPException(status_code=500, detail=f"保存文件失败: {str(e)}")
        
        # 调用模型识别
        transcription = self.stt_service.recognize(str(file_path))
        print(f"识别结果: {transcription}")

        # 是否删除文件，逻辑为默认删除
        deleted = False
        is_delete = data.get("delete", True)
        if FORCE_REMOVE is not None:
            is_delete = FORCE_REMOVE
        if is_delete:
            try:
                if file_path.exists():    
                    file_path.unlink()
                    deleted = True
                    print(f"文件已删除: {file_path}")
            except Exception as e:
                print(f"删除文件失败: {str(e)}")
                raise HTTPException(status_code=500, detail=f"删除文件失败: {str(e)}")
        else:
            print(f"文件保留: {file_path}")
            
        # 返回结果
        return {
            "status": "Mission Accomplished",
            "filename": filename,
            "transcription": transcription,
            "file_size": file_size,
            "deleted": deleted
        }
    
    def run(self, host=HOST, port=PORT):
        uvicorn.run(self.app, host=host, port=port)


if __name__ == "__main__":
    api = SpeechToTextAPI()
    api.run()
