"""语音相关API路由"""

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
import io
import os
import tempfile
import requests
import base64
from src.config import settings

router = APIRouter()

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
    """文本转语音 - 使用七牛云TTS API"""
    try:
        # 根据角色选择不同的音色（使用实际可用的音色）
        voice_map = {
            "harry_potter": "qiniu_zh_male_ljfdxz",         # 邻家辅导学长（年轻男声）
            "socrates": "qiniu_zh_male_ljfdxz",             # 邻家辅导学长（深沉一些）
            "sherlock": "qiniu_zh_male_ljfdxz",             # 邻家辅导学长（理性男声）
            "default": "qiniu_zh_female_wwxkjx"             # 温婉学科讲师（默认女声）
        }
        
        voice_type = voice_map.get(request.character_id, "qiniu_zh_female_wwxkjx")
        
        # 限制文本长度，避免过长导致延迟
        max_length = 300  # 限制300字符，确保响应速度
        text_to_process = request.text[:max_length]
        if len(request.text) > max_length:
            text_to_process += "..."
        
        try:
            # 调用七牛云TTS API - 使用正确的格式
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {settings.qiniu_api_key}"
            }
            
            # 按照七牛云文档的正确格式构建请求
            payload = {
                "audio": {
                    "voice_type": voice_type,
                    "encoding": "mp3",
                    "speed_ratio": 1.2  # 稍微快一点的语速
                },
                "request": {
                    "text": text_to_process
                }
            }
            
            # 重试机制：最多尝试2次
            max_retries = 2
            for attempt in range(max_retries):
                try:
                    response = requests.post(
                        f"{settings.qiniu_api_base}/voice/tts",  # 使用正确的TTS端点
                        headers=headers,
                        json=payload,
                        timeout=(10, 30)  # 连接超时10秒，读取超时30秒
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        
                        # 检查响应结构
                        if "data" in result:
                            # 解码base64音频数据
                            audio_data = base64.b64decode(result["data"])
                            
                            # 返回音频数据
                            return Response(
                                content=audio_data,
                                media_type="audio/mpeg",
                                headers={
                                    "Content-Disposition": f"attachment; filename=tts_{request.character_id}.mp3",
                                    "X-TTS-Status": "success"
                                }
                            )
                        else:
                            print(f"七牛云TTS响应格式异常: {result}")
                            raise Exception("TTS响应格式错误")
                    else:
                        if attempt == max_retries - 1:  # 最后一次重试失败
                            error_text = response.text[:200] if response.text else "Unknown error"
                            raise Exception(f"七牛云TTS API错误: {response.status_code} - {error_text}")
                        else:
                            print(f"七牛云TTS API第{attempt + 1}次尝试失败: {response.status_code}，准备重试...")
                            continue
                            
                except (requests.exceptions.ConnectTimeout, requests.exceptions.ReadTimeout) as timeout_error:
                    if attempt == max_retries - 1:  # 最后一次重试失败
                        raise Exception(f"七牛云TTS API超时: {timeout_error}")
                    else:
                        print(f"七牛云TTS API第{attempt + 1}次尝试超时，准备重试...")
                        continue
                        
        except Exception as qiniu_error:
            # 七牛云TTS失败，返回降级方案
            print(f"七牛云TTS失败: {qiniu_error}")
            
            # 返回一个很小的静音MP3文件作为降级方案
            silent_mp3 = bytes([
                0xFF, 0xFB, 0x90, 0x00, 0x00, 0x03, 0x48, 0x00, 0x00, 0x00, 0x00, 0x00,
                0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
                0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00
            ])
            
            return Response(
                content=silent_mp3,
                media_type="audio/mpeg",
                headers={
                    "Content-Disposition": f"attachment; filename=tts_{request.character_id}.mp3",
                    "X-TTS-Status": "fallback",  # 标记为降级方案
                    "X-TTS-Error": str(qiniu_error)[:100]  # 错误信息
                }
            )
        
    except Exception as e:
        # 如果所有方案都失败，返回HTTP错误
        raise HTTPException(status_code=503, detail=f"TTS服务暂不可用: {str(e)}")

@router.get("/voices")
async def get_voice_list():
    """获取七牛云TTS音色列表"""
    try:
        headers = {
            "Authorization": f"Bearer {settings.qiniu_api_key}"
        }
        
        response = requests.get(
            f"{settings.qiniu_api_base}/voice/list",  # 使用正确的音色列表端点
            headers=headers,
            timeout=(10, 30)  # 连接超时10秒，读取超时30秒
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail="获取音色列表失败")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取音色列表失败: {str(e)}")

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
