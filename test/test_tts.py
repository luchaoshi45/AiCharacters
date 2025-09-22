"""TTS功能测试脚本"""

import requests
import base64
import os
import json
import sys

# 导入配置
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from src.config import settings


def test_voice_list():
    """测试音色列表"""
    print("🧪 测试音色列表...")
    
    headers = {"Authorization": f"Bearer {settings.qiniu_api_key}"}
    
    try:
        response = requests.get(
            f"{settings.qiniu_api_base}/voice/list",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            voices = response.json()
            print(f"✅ 获取音色列表成功！共 {len(voices)} 个音色")
            return True
        else:
            print(f"❌ 获取音色列表失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 音色列表异常: {e}")
        return False


def test_tts():
    """测试TTS语音合成"""
    print("🧪 测试TTS语音合成...")
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {settings.qiniu_api_key}"
    }
    
    payload = {
        "audio": {
            "voice_type": "qiniu_zh_female_wwxkjx",
            "encoding": "mp3",
            "speed_ratio": 1.2
        },
        "request": {
            "text": "你好，这是TTS测试。"
        }
    }
    
    try:
        response = requests.post(
            f"{settings.qiniu_api_base}/voice/tts",
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ TTS调用成功！")
            
            if 'data' in result:
                audio_data = base64.b64decode(result["data"])
                with open("test_tts_output.mp3", "wb") as f:
                    f.write(audio_data)
                print(f"🎵 音频已保存: test_tts_output.mp3")
            
            return True
        else:
            print(f"❌ TTS失败: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ TTS异常: {e}")
        return False


if __name__ == "__main__":
    print("🚀 开始TTS测试...\n")
    
    voice_ok = test_voice_list()
    print()
    
    tts_ok = test_tts()
    
    print("\n" + "=" * 40)
    if voice_ok and tts_ok:
        print("🎉 TTS测试通过！")
    else:
        print("⚠️  TTS测试失败")
