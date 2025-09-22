#!/usr/bin/env python3
"""
AI Characters 综合测试套件

运行完整的测试流程，验证应用各个组件的功能状态
"""
import sys
import os
import asyncio
import time

# 添加父目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def print_header(title, icon="🔍"):
    """打印测试模块标题"""
    print(f"\n{icon} {title}")
    print("=" * (len(title) + 4))

def print_section(title, icon="📋"):
    """打印测试分段标题"""
    print(f"\n{icon} {title}")
    print("-" * (len(title) + 4))

def run_all_tests():
    """运行所有测试模块"""
    start_time = time.time()
    
    print("🚀 AI Characters 应用综合测试")
    print("=" * 60)
    print("正在检查应用的各个组件...")
    
    test_results = {}
    
    # 1. 配置系统测试
    print_header("配置系统测试", "🔧")
    try:
        from test_config import test_env_file, test_config
        
        env_ok = test_env_file()
        config_ok = test_config()
        test_results['config'] = env_ok and config_ok
        
    except Exception as e:
        print(f"❌ 配置测试模块导入失败: {e}")
        test_results['config'] = False
    
    # 2. TTS语音合成测试
    print_header("TTS语音合成测试", "🎤")
    try:
        from test_tts import test_voice_list, test_tts
        
        print_section("七牛云音色列表")
        test_voice_list()
        
        print_section("TTS语音合成")
        test_tts()
        
        test_results['tts'] = True
        
    except Exception as e:
        print(f"❌ TTS测试失败: {e}")
        test_results['tts'] = False
    
    # 3. AI推理系统测试
    print_header("AI推理系统测试", "🤖")
    try:
        from test_ai import test_character_skills, test_ai_characters
        
        print_section("角色技能系统")
        asyncio.run(test_character_skills())
        
        print_section("AI角色对话")
        asyncio.run(test_ai_characters())
        
        test_results['ai'] = True
        
    except Exception as e:
        print(f"❌ AI推理测试失败: {e}")
        test_results['ai'] = False
    
    # 生成测试报告
    print_header("测试结果汇总", "📊")
    
    total_tests = len(test_results)
    passed_tests = sum(test_results.values())
    
    print(f"总测试模块: {total_tests}")
    print(f"通过测试: {passed_tests}")
    print(f"失败测试: {total_tests - passed_tests}")
    print()
    
    # 详细结果
    for test_name, result in test_results.items():
        status = "✅ 通过" if result else "❌ 失败"
        test_display = {
            'config': '配置系统',
            'tts': 'TTS语音合成', 
            'ai': 'AI推理系统'
        }
        print(f"  {status} - {test_display.get(test_name, test_name)}")
    
    elapsed_time = time.time() - start_time
    print(f"\n⏱️  测试用时: {elapsed_time:.2f} 秒")
    
    # 清理测试文件
    cleanup_test_files()
    
    print("\n" + "=" * 60)
    if passed_tests == total_tests:
        print("🎉 所有测试通过！应用系统状态良好。")
        return True
    else:
        print("⚠️  部分测试失败，请检查上述错误信息。")
        return False

def cleanup_test_files():
    """清理测试过程中生成的文件"""
    test_files = [
        'test_qiniu_tts.mp3',
        'test_audio.mp3',
        'tts_test.mp3'
    ]
    
    cleaned = 0
    for file_name in test_files:
        file_path = os.path.join(os.path.dirname(__file__), '..', file_name)
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
                cleaned += 1
            except Exception as e:
                print(f"⚠️  无法删除测试文件 {file_name}: {e}")
    
    if cleaned > 0:
        print(f"\n🧹 已清理 {cleaned} 个测试文件")

if __name__ == "__main__":
    try:
        success = run_all_tests()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚡ 测试被用户中断")
        sys.exit(130)
    except Exception as e:
        print(f"\n💥 测试过程中发生意外错误: {e}")
        sys.exit(1)
