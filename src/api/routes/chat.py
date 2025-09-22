"""聊天相关API路由 - 流式输出版本"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional
import uuid
import json
import asyncio
from datetime import datetime
from src.services.ai_service import ai_service

router = APIRouter()

class ChatMessage(BaseModel):
    """聊天消息模型"""
    id: str
    character_id: str
    user_message: str
    character_response: str
    timestamp: datetime
    message_type: str = "text"

class ChatRequest(BaseModel):
    """聊天请求模型"""
    character_id: str
    message: str
    use_voice: bool = False

# 简单的内存存储（生产环境应使用数据库）
chat_history: List[ChatMessage] = []

@router.post("/send")
async def send_message_stream(request: ChatRequest):
    """发送消息给角色（流式响应）"""
    try:
        async def generate_response():
            # 使用AI服务生成回复
            character_response = await ai_service.chat_with_character(
                character_id=request.character_id,
                message=request.message
            )
            
            # 保存聊天记录
            message_id = str(uuid.uuid4())
            chat_message = ChatMessage(
                id=message_id,
                character_id=request.character_id,
                user_message=request.message,
                character_response=character_response,
                timestamp=datetime.now(),
                message_type="voice" if request.use_voice else "text"
            )
            chat_history.append(chat_message)
            
            # 流式输出，逐字发送
            words = character_response.split()
            accumulated_text = ""
            
            for i, word in enumerate(words):
                accumulated_text += word + " "
                chunk_data = {
                    "type": "chunk",
                    "content": word + " ",
                    "accumulated": accumulated_text.strip(),
                    "index": i,
                    "total": len(words),
                    "done": False,
                    "message_id": message_id
                }
                yield f"data: {json.dumps(chunk_data, ensure_ascii=False)}\n\n"
                await asyncio.sleep(0.03)  # 30ms延迟，控制输出速度
            
            # 发送完成标记
            final_data = {
                "type": "done",
                "content": character_response,
                "done": True,
                "message_id": message_id,
                "audio_url": f"/api/voice/tts/{message_id}" if request.use_voice else None
            }
            yield f"data: {json.dumps(final_data, ensure_ascii=False)}\n\n"
            
        return StreamingResponse(
            generate_response(),
            media_type="text/plain; charset=utf-8",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "Content-Type": "text/plain; charset=utf-8"
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理消息时出错: {str(e)}")

@router.get("/history/{character_id}")
async def get_chat_history(character_id: str, limit: int = 50):
    """获取与特定角色的聊天历史"""
    try:
        # 从AI服务获取对话历史
        ai_history = ai_service.get_character_history(character_id)
        
        # 限制返回数量
        return ai_history[-limit:] if len(ai_history) > limit else ai_history
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取历史记录失败: {str(e)}")

@router.delete("/history/{character_id}")
async def clear_chat_history(character_id: str):
    """清除与特定角色的聊天历史"""
    try:
        # 清除AI服务中的对话历史
        ai_service.clear_character_history(character_id)
        
        # 同时清除本地历史记录
        global chat_history
        chat_history = [
            msg for msg in chat_history 
            if msg.character_id != character_id
        ]
        
        return {"message": f"已清除与{character_id}的聊天历史"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"清除历史记录失败: {str(e)}")
