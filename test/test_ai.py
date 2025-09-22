"""AI功能测试脚本"""

import asyncio
import sys
import os

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.services.ai_service import ai_service
from src.config import settings

async def test_ai_characters():
    """测试AI角色对话功能"""
    
    print("🎭 AI角色扮演聊天应用测试")
    print("=" * 50)
    
    # 检查配置
    if not settings.get_openai_api_key():
        print("⚠️ 警告：未配置OpenAI API密钥")
        print("请在.env文件中设置OPENAI_API_KEY")
        print("当前将使用模拟模式进行基本功能测试\n")
    else:
        print(f"✅ OpenAI API已配置")
        print(f"📍 使用模型: {settings.get_openai_model()}")
        print(f"🔗 API地址: {settings.openai_api_base}\n")
    
    # 测试每个角色
    test_cases = [
        {
            "character": "harry_potter",
            "messages": [
                "你好，哈利！你能告诉我关于阿瓦达索命咒的事情吗？",
                "霍格沃茨有哪些学院？"
            ]
        },
        {
            "character": "socrates", 
            "messages": [
                "什么是真理？",
                "我应该如何生活才能获得幸福？"
            ]
        },
        {
            "character": "sherlock_holmes",
            "messages": [
                "福尔摩斯先生，我需要你帮我分析一个问题",
                "你的推理方法是什么？"
            ]
        }
    ]
    
    for test_case in test_cases:
        character_id = test_case["character"]
        messages = test_case["messages"]
        
        print(f"🎯 测试角色: {character_id}")
        print("-" * 30)
        
        for i, message in enumerate(messages, 1):
            print(f"👤 用户消息 {i}: {message}")
            
            try:
                response = await ai_service.chat_with_character(character_id, message)
                print(f"🤖 AI回复: {response}")
            except Exception as e:
                print(f"❌ 错误: {str(e)}")
            
            print()
        
        print("=" * 50)

async def test_character_skills():
    """测试角色技能系统"""
    
    print("🛠️ 角色技能系统测试")
    print("=" * 50)
    
    from src.services.skill_system import skill_manager
    
    characters = ["harry_potter", "socrates", "sherlock_holmes"]
    
    for character_id in characters:
        skills = skill_manager.get_character_skills(character_id)
        print(f"📋 {character_id} 的技能:")
        
        for skill in skills:
            if isinstance(skill, dict):
                print(f"   - {skill.get('name', 'Unknown')}: {skill.get('description', 'No description')}")
            else:
                print(f"   - {skill.name}: {skill.description}")
        
        print()

if __name__ == "__main__":
    print("🚀 开始测试AI角色扮演系统...\n")
    
    # 测试技能系统
    asyncio.run(test_character_skills())
    
    # 测试AI对话
    asyncio.run(test_ai_characters())
    
    print("✅ 测试完成！")
