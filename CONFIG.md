# 配置说明

本项目的所有配置都通过环境变量加载。请按照以下步骤配置环境：

## 配置步骤

1. **复制环境配置模板**
   ```bash
   cp .env.example .env
   ```

2. **编辑.env文件**
   根据你的实际情况修改.env文件中的配置值。

## 必需配置

### OpenAI API配置
```bash
OPENAI_API_KEY=your_openai_api_key_here    # 必需：OpenAI API密钥
OPENAI_API_BASE=https://api.openai.com/v1  # 必需：API基础URL
OPENAI_MODEL=gpt-3.5-turbo                 # 必需：默认使用的模型
BASE_MODEL=                                # 可选：覆盖默认模型
```

### 应用配置
```bash
DEBUG=true                    # 必需：是否开启调试模式
HOST=0.0.0.0                 # 必需：服务器绑定地址
PORT=8000                     # 必需：服务器端口
```

### 语音配置
```bash
TTS_ENGINE=pyttsx3           # 必需：文本转语音引擎
STT_ENGINE=whisper           # 必需：语音转文本引擎
```

### 数据库配置
```bash
DATABASE_URL=sqlite:///./ai_characters.db  # 必需：数据库连接URL
```

## 可选配置

### 嵌入模型配置
```bash
EMBEDDING_MODEL=text-embedding-ada-002     # 嵌入模型名称
EMBEDDING_API_KEY=                         # 嵌入模型API密钥（留空使用OPENAI_API_KEY）
EMBEDDING_API_BASE=                        # 嵌入模型API基础URL（留空使用OPENAI_API_BASE）
EMBEDDING_COLLECTION=                      # 向量数据库集合名称
```

### 向量数据库配置
```bash
PERSIST_DIR=./vector_db      # 向量数据库持久化目录
CHUNK_SIZE=800              # 文本分块大小
CHUNK_OVERLAP=50            # 文本分块重叠大小
MEMORY_KEY=chat_history     # 对话记忆键名
```

### LangSmith配置（可选）
```bash
LANGSMITH_TRACING=false                           # 是否启用LangSmith追踪
LANGSMITH_ENDPOINT=https://api.smith.langchain.com # LangSmith API端点
LANGSMITH_API_KEY=                                # LangSmith API密钥
LANGSMITH_PROJECT=                                # LangSmith项目名称
```

## 安全注意事项

1. **绝不要提交.env文件到版本控制系统**
2. **API密钥应该保密，不要在公共场所分享**
3. **生产环境中使用强密码和安全的API密钥**
4. **定期轮换API密钥**

## 验证配置

运行以下命令验证配置是否正确：

```bash
uv run python test_config.py
```

如果所有配置都正确，你应该看到：
```
✅ 所有配置加载成功！
🎉 配置系统工作正常！
```

## 故障排除

### 配置加载失败
1. 检查.env文件是否存在
2. 检查.env文件中的变量名是否正确
3. 检查是否有必需的配置缺失

### API调用失败
1. 验证OPENAI_API_KEY是否有效
2. 检查OPENAI_API_BASE是否可访问
3. 确认API密钥有足够的权限和额度

### 服务器启动失败
1. 检查PORT是否被其他进程占用
2. 验证HOST配置是否正确
3. 确认所有必需的依赖已安装
