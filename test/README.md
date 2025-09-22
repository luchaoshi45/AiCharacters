# AI Characters 测试套件

本目录包含AI Characters应用的完整测试套件，用于验证各个组件的功能。

## 测试文件结构

```
test/
├── README.md           # 测试说明文档
├── test_all.py        # 综合测试套件，运行所有测试
├── test_tts.py        # 七牛云TTS语音合成功能测试
├── test_ai.py         # AI推理和角色对话功能测试  
└── test_config.py     # 配置加载和环境检查测试
```

## 快速开始

### 运行完整测试套件
```bash
# 切换到项目根目录
cd /path/to/AiCharacters

# 运行所有测试
python test/test_all.py
```

### 运行单独测试模块
```bash
# 测试TTS语音合成功能
python test/test_tts.py

# 测试AI角色对话功能
python test/test_ai.py

# 测试配置加载
python test/test_config.py
```

## 测试内容详解

### 🎤 TTS测试 (test_tts.py)
- **API连接测试**: 验证七牛云TTS API连接状态
- **音色列表获取**: 测试获取可用音色列表
- **语音合成**: 生成测试音频文件并验证格式
- **错误诊断**: 详细的API错误分析和调试信息

### 🤖 AI测试 (test_ai.py)  
- **角色对话测试**: 测试哈利波特、苏格拉底、夏洛克等角色
- **技能系统验证**: 检查每个角色的专属技能
- **对话连续性**: 验证多轮对话的上下文保持
- **错误处理**: 测试API失败时的降级处理

### 📋 配置测试 (test_config.py)
- **环境变量验证**: 检查所有必需的环境变量
- **API密钥验证**: 确认OpenAI和七牛云API密钥格式
- **配置完整性**: 验证所有配置项的有效性

### 🔄 综合测试 (test_all.py)
- **自动化流程**: 按顺序运行所有测试模块
- **结果汇总**: 提供完整的测试结果报告
- **快速诊断**: 一键检测系统整体状态

## 环境要求

### 必需配置
在运行测试前，请确保 `.env` 文件包含以下配置：

```env
# OpenAI配置 (用于AI推理)
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_API_BASE=https://api.openai-proxy.org/v1
BASE_MODEL=gpt-3.5-turbo

# 七牛云配置 (用于TTS语音合成)
QINIU_API_KEY=your_qiniu_api_key_here
QINIU_API_BASE=https://openai.qiniu.com/v1

# 应用配置
DEBUG=true
HOST=0.0.0.0
PORT=8000
```

### 依赖包
确保已安装所有必需的Python包：
```bash
pip install -r requirements.txt
# 或使用uv
uv sync
```

## 故障排除

### 常见问题

**1. API密钥错误**
```
❌ 错误: 401 Unauthorized
```
- 检查 `.env` 文件中的API密钥是否正确
- 确认密钥没有过期
- 验证密钥权限是否足够

**2. 网络连接问题**
```
❌ 错误: Connection timeout
```
- 检查网络连接状态
- 确认API服务地址可访问
- 尝试使用代理或VPN

**3. 模块导入错误**
```
❌ 错误: ModuleNotFoundError
```
- 确保在项目根目录运行测试
- 检查Python路径配置
- 验证所有依赖包已安装

**4. TTS生成失败**
```
❌ 错误: TTS API调用失败
```
- 检查七牛云API密钥和权限
- 验证文本内容是否符合要求
- 确认音色参数是否有效

### 调试模式

启用详细日志输出：
```bash
export DEBUG=true
python test/test_all.py
```

### 测试输出文件

测试过程中会生成以下文件：
- `test_qiniu_tts.mp3` - TTS测试音频文件
- 各种调试日志输出

这些文件可以帮助诊断问题，测试完成后可以安全删除。

## 贡献指南

添加新测试时请遵循以下规范：
1. 在对应的测试文件中添加测试函数
2. 使用清晰的测试描述和错误信息
3. 确保测试可以独立运行
4. 更新本README文档
