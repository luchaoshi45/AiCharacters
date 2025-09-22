"""聊天相关API路由"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import uuid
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
    message_type: str = "text"  # text, voice

class ChatRequest(BaseModel):
    """聊天请求模型"""
    character_id: str
    message: str
    use_voice: bool = False

class ChatResponse(BaseModel):
    """聊天响应模型"""
    message_id: str
    character_response: str
    audio_url: Optional[str] = None

# 简单的内存存储（生产环境应使用数据库）
chat_history: List[ChatMessage] = []

@router.post("/send", response_model=ChatResponse)
async def send_message(request: ChatRequest):
    """发送消息给角色"""
    try:
        # 使用AI服务生成回复
        character_response = await ai_service.chat_with_character(
            character_id=request.character_id,
            message=request.message
        )
        
        message_id = str(uuid.uuid4())
        
        # 保存聊天记录（可选，因为AI服务已经有记忆）
        chat_message = ChatMessage(
            id=message_id,
            character_id=request.character_id,
            user_message=request.message,
            character_response=character_response,
            timestamp=datetime.now(),
            message_type="voice" if request.use_voice else "text"
        )
        chat_history.append(chat_message)
        
        response = ChatResponse(
            message_id=message_id,
            character_response=character_response
        )
        
        # 如果需要语音响应，添加音频URL
        if request.use_voice:
            response.audio_url = f"/api/voice/tts/{message_id}"
        
        return response
        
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
