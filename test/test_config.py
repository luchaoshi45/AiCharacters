"""配置系统测试模块

测试应用配置加载、环境变量验证等功能
"""

import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def test_config():
    """测试配置加载和验证"""
    try:
        from src.config import settings
        
        print("🔧 配置系统测试")
        print("=" * 50)
        
        # 检查OpenAI配置
        print("📡 OpenAI推理配置:")
        if settings.openai_api_key:
            print(f"  ✅ API Key: ***{settings.openai_api_key[-10:]}")
        else:
            print("  ❌ API Key: 未设置")
            
        print(f"  📍 API Base: {settings.openai_api_base}")
        print(f"  🤖 Base Model: {settings.base_model}")
        print()
        
        # 检查七牛云配置
        print("🎤 七牛云TTS配置:")
        if settings.qiniu_api_key:
            print(f"  ✅ API Key: ***{settings.qiniu_api_key[-10:]}")
        else:
            print("  ❌ API Key: 未设置")
            
        print(f"  📍 API Base: {settings.qiniu_api_base}")
        print()
        
        # 检查应用配置
        print("⚙️  应用运行配置:")
        print(f"  🐛 Debug Mode: {settings.debug}")
        print(f"  🌐 Host: {settings.host}")
        print(f"  🔌 Port: {settings.port}")
        print()
        
        # 配置验证
        errors = []
        
        if not settings.openai_api_key:
            errors.append("缺少 OPENAI_API_KEY")
        elif not settings.openai_api_key.startswith('sk-'):
            errors.append("OPENAI_API_KEY 格式可能不正确")
            
        if not settings.qiniu_api_key:
            errors.append("缺少 QINIU_API_KEY")
        elif not settings.qiniu_api_key.startswith('sk-'):
            errors.append("QINIU_API_KEY 格式可能不正确")
            
        if not settings.openai_api_base:
            errors.append("缺少 OPENAI_API_BASE")
            
        if not settings.qiniu_api_base:
            errors.append("缺少 QINIU_API_BASE")
            
        if errors:
            print("⚠️  配置警告:")
            for error in errors:
                print(f"  - {error}")
            print()
            print("📝 请检查 .env 文件确保所有必需配置项都已设置")
            return False
        else:
            print("✅ 所有配置项验证通过！")
            return True
        
    except Exception as e:
        print(f"❌ 配置加载失败: {str(e)}")
        print("\n💡 解决建议:")
        print("1. 确保项目根目录存在 .env 文件")
        print("2. 检查 .env 文件格式是否正确")
        print("3. 确认所有必需的环境变量都已设置")
        return False

def test_env_file():
    """检查 .env 文件存在性和格式"""
    print("📄 .env 文件检查")
    print("-" * 30)
    
    env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
    
    if os.path.exists(env_path):
        print("✅ .env 文件存在")
        
        try:
            with open(env_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                
            print(f"📊 .env 文件包含 {len(lines)} 行配置")
            
            # 检查关键配置项
            required_keys = [
                'OPENAI_API_KEY',
                'QINIU_API_KEY', 
                'OPENAI_API_BASE',
                'QINIU_API_BASE',
                'BASE_MODEL'
            ]
            
            found_keys = []
            for line in lines:
                line = line.strip()
                if line and not line.startswith('#'):
                    if '=' in line:
                        key = line.split('=')[0].strip()
                        found_keys.append(key)
            
            print("🔍 发现的配置项:")
            for key in found_keys:
                status = "✅" if key in required_keys else "ℹ️"
                print(f"  {status} {key}")
            
            missing_keys = [key for key in required_keys if key not in found_keys]
            if missing_keys:
                print("\n⚠️  缺少的必需配置项:")
                for key in missing_keys:
                    print(f"  ❌ {key}")
                return False
            else:
                print("\n✅ 所有必需配置项都已找到")
                return True
                
        except Exception as e:
            print(f"❌ 读取 .env 文件失败: {e}")
            return False
    else:
        print("❌ .env 文件不存在")
        print("\n💡 请创建 .env 文件并设置以下配置:")
        print("""
# OpenAI配置
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_API_BASE=https://api.openai-proxy.org/v1
BASE_MODEL=gpt-3.5-turbo

# 七牛云配置
QINIU_API_KEY=your_qiniu_api_key_here
QINIU_API_BASE=https://openai.qiniu.com/v1

# 应用配置
DEBUG=true
HOST=0.0.0.0
PORT=8000
        """)
        return False

if __name__ == "__main__":
    print("🚀 开始配置系统测试...\n")
    
    # 测试 .env 文件
    env_ok = test_env_file()
    print()
    
    # 测试配置加载
    config_ok = test_config()
    
    print("\n" + "=" * 50)
    if env_ok and config_ok:
        print("🎉 配置系统全部测试通过！")
        sys.exit(0)
    else:
        print("💥 配置系统存在问题，请检查上述错误")
        sys.exit(1)
