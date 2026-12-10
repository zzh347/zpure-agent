"""
Write 工具模块初始化
"""
import json
from pathlib import Path
from typing import List, Dict, Any


# 加载工具定义
define_path = Path(__file__).parent / "define.json"
with open(define_path, 'r', encoding='utf-8') as f:
    define_data = json.load(f)


# 创建工具对象
class Tool:
    def __init__(self, data: Dict[str, Any]):
        self.name = data.get('tool-name')
        self.description = data.get('description')
        self.parameters = data.get('parameters', [])
        self.results = data.get('results', [])
        
        # 动态创建参数类
        self.Parameters = self._create_parameters_class()
        
        # 动态创建结果类
        self.Results = self._create_results_class()
    
    def _create_parameters_class(self):
        """根据参数定义创建参数类"""
        param_names = [p['name'] for p in self.parameters]
        
        def __init__(self, **kwargs):
            for name in param_names:
                setattr(self, name, kwargs.get(name))
        
        return type('Parameters', (), {'__init__': __init__})
    
    def _create_results_class(self):
        """根据结果定义创建结果类"""
        result_names = [r['name'] for r in self.results]
        
        def __init__(self, **kwargs):
            for name in result_names:
                setattr(self, name, kwargs.get(name))
        
        return type('Results', (), {'__init__': __init__})
    
    def execute(self, params):
        """执行工具（将在 tool.py 中实现）"""
        from .tool import execute
        return execute(params)


# 创建工具实例
tool = Tool(define_data)
