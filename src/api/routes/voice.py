"""语音相关API路由"""

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
import io
import os
import tempfile
from openai import OpenAI
from src.config import settings

router = APIRouter()
openai_client = OpenAI(
    api_key=settings.openai_api_key,
    base_url=settings.openai_api_base
)

class TTSRequest(BaseModel):
    """文本转语音请求"""
    text: str
    character_id: str
    voice_style: str = "alloy"

@router.post("/stt")
async def speech_to_text(audio_file: UploadFile = File(...)):
    """语音转文本"""
    try:
        # TODO: 实现实际的语音识别逻辑
        # 目前返回模拟响应
        return {
            "text": "这是语音识别的模拟结果",
            "confidence": 0.95
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"语音识别失败: {str(e)}")

@router.post("/tts")
async def text_to_speech(request: TTSRequest):
    """文本转语音"""
    try:
        # 根据角色选择不同的声音
        voice_map = {
            "harry_potter": "nova",  # 年轻男声
            "socrates": "onyx",      # 深沉男声
            "sherlock": "echo",      # 理性男声
            "default": "alloy"       # 默认声音
        }
        
        voice = voice_map.get(request.character_id, "alloy")
        
        # 限制文本长度，避免过长导致延迟
        max_length = 500  # 限制500字符
        text_to_process = request.text[:max_length]
        if len(request.text) > max_length:
            text_to_process += "..."
        
        try:
            # 尝试调用OpenAI TTS API (使用更快的模型和参数)
            response = openai_client.audio.speech.create(
                model="tts-1",  # tts-1比tts-1-hd更快
                voice=voice,
                input=text_to_process,  # 使用处理后的文本
                response_format="mp3",
                speed=1.2  # 增加播放速度
            )
            
            # 返回音频数据
            return Response(
                content=response.content,
                media_type="audio/mpeg",
                headers={
                    "Content-Disposition": f"attachment; filename=tts_{request.character_id}.mp3"
                }
            )
        except Exception as openai_error:
            # 如果OpenAI TTS失败，返回错误信息让前端使用浏览器TTS
            print(f"OpenAI TTS失败: {openai_error}")
            return {
                "error": "openai_tts_unavailable",
                "message": "OpenAI TTS服务不可用，将使用浏览器语音合成",
                "text": request.text,
                "character_id": request.character_id
            }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"语音合成失败: {str(e)}")

@router.get("/tts/{message_id}")
async def get_tts_audio(message_id: str):
    """获取TTS生成的音频文件"""
    try:
        # 这里可以从数据库或缓存中获取对应的文本，然后生成音频
        # 目前返回404，因为我们使用实时生成的方式
        raise HTTPException(status_code=404, detail="请使用POST /api/voice/tts接口")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取音频失败: {str(e)}")

@router.get("/audio/{filename}")
async def get_audio_file(filename: str):
    """获取音频文件"""
    # TODO: 实现实际的音频文件服务
    # 目前返回404
    raise HTTPException(status_code=404, detail="音频文件未找到")
