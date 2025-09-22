"""配置管理"""

from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """应用配置 - 所有配置通过环境变量加载"""
    
    # OpenAI配置 (用于AI推理)
    openai_api_key: str
    openai_api_base: str
    base_model: str
    
    # 七牛云配置 (用于TTS语音合成)
    qiniu_api_key: str
    qiniu_api_base: str
    
    # 应用配置
    debug: bool
    host: str
    port: int
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    def get_openai_api_key(self) -> str:
        """获取OpenAI API密钥"""
        return self.openai_api_key
    
    def get_openai_model(self) -> str:
        """获取OpenAI模型名称"""
        return self.base_model
    
    def get_qiniu_api_key(self) -> str:
        """获取七牛云API密钥"""
        return self.qiniu_api_key
    
    def get_qiniu_api_base(self) -> str:
        """获取七牛云API基础URL"""
        return self.qiniu_api_base

# 创建全局配置实例
settings = Settings()
