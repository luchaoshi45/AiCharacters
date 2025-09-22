"""测试配置加载"""

import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def test_config():
    """测试配置加载"""
    try:
        from src.config import settings
        
        print("🔧 配置加载测试")
        print("=" * 50)
        
        # 检查OpenAI配置
        print("📡 OpenAI配置:")
        print(f"  API Key: {'***' + settings.openai_api_key[-10:] if settings.openai_api_key else 'Not Set'}")
        print(f"  API Base: {settings.openai_api_base}")
        print(f"  Base Model: {settings.base_model}")
        print()
        
        # 检查应用配置
        print("⚙️  应用配置:")
        print(f"  Debug: {settings.debug}")
        print(f"  Host: {settings.host}")
        print(f"  Port: {settings.port}")
        print()
        
        print("✅ 所有配置加载成功！")
        
    except Exception as e:
        print(f"❌ 配置加载失败: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    success = test_config()
    if success:
        print("\n🎉 配置系统工作正常！")
    else:
        print("\n💥 配置系统存在问题，请检查.env文件")
