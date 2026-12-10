"""
ZPure Agent - 配置管理模块
负责加载和管理配置文件
支持环境变量、.env 文件和 YAML 配置
优先级：环境变量 > .env > config.yaml
"""
import yaml
import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv


class Config:
    """配置类"""
    
    def __init__(self, config_path: str = "config.yaml"):
        # 获取项目根目录（main.py 所在目录）
        import sys
        if hasattr(sys.modules['__main__'], '__file__'):
            project_root = Path(sys.modules['__main__'].__file__).parent
        else:
            # 如果无法获取 main.py 路径，使用当前目录
            project_root = Path.cwd()
        
        # 配置文件固定在项目根目录
        self.config_path = project_root / config_path
        self._config = {}
        self.load()
    
    def load(self):
        """加载配置文件"""
        # 1. 先加载 YAML 配置（最低优先级）
        if self.config_path.exists():
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self._config = yaml.safe_load(f) or {}
        else:
            print(f"警告: 配置文件不存在: {self.config_path}")
            print("提示: 可以复制 config.yaml.example 为 config.yaml")
            self._config = {}
        
        # 2. 加载 .env 文件（中等优先级）
        env_file = Path('.env')
        if env_file.exists():
            load_dotenv(env_file, override=False)  # 不覆盖已有的环境变量
        
        # 3. 环境变量已经自动加载，具有最高优先级
    
    def _get_value(self, yaml_key: str, env_key: str, default: any = None) -> any:
        """
        按优先级获取配置值
        优先级：环境变量 > .env > YAML
        """
        # 最高优先级：环境变量
        env_value = os.getenv(env_key)
        if env_value is not None:
            return env_value
        
        # 次优先级：YAML 配置
        yaml_value = self._config.get(yaml_key)
        if yaml_value is not None:
            return yaml_value
        
        # 默认值
        return default
    
    @property
    def base_url(self) -> str:
        return self._get_value('base_url', 'ZPURE_BASE_URL', 'https://api.openai.com/v1')
    
    @property
    def api_key(self) -> str:
        return self._get_value('api_key', 'ZPURE_API_KEY', '')
    
    @property
    def model_id(self) -> str:
        return self._get_value('model_id', 'ZPURE_MODEL_ID', 'gpt-4')
    
    @property
    def port(self) -> int:
        value = self._get_value('port', 'ZPURE_PORT', 5000)
        return int(value)
    
    @property
    def assistant_prompt(self) -> str:
        return self._get_value(
            'assistant_prompt',
            'ZPURE_ASSISTANT_PROMPT',
            '你是一个AI助手。'
        )


# 全局配置实例
config = Config()
