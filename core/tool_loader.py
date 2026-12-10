"""
ZPure Agent - 工具加载器
负责动态加载和管理工具模块
"""
import json
import importlib
import sys
from pathlib import Path
from typing import Dict, Any, List


class ToolLoader:
    """工具加载器"""
    
    def __init__(self, tools_dir: str = "tools"):
        # 获取项目根目录（main.py 所在目录）
        import sys
        if hasattr(sys.modules['__main__'], '__file__'):
            project_root = Path(sys.modules['__main__'].__file__).parent
        else:
            project_root = Path.cwd()
        
        # tools 目录固定在项目根目录
        self.tools_dir = project_root / tools_dir
        self.tools: Dict[str, Any] = {}
        self.load_all_tools()
    
    def load_all_tools(self):
        """加载所有工具"""
        if not self.tools_dir.exists():
            self.tools_dir.mkdir(parents=True, exist_ok=True)
            return
        
        # 添加工具目录到 sys.path
        if str(self.tools_dir.parent.absolute()) not in sys.path:
            sys.path.insert(0, str(self.tools_dir.parent.absolute()))
        
        # 遍历工具目录
        for tool_dir in self.tools_dir.iterdir():
            if tool_dir.is_dir() and not tool_dir.name.startswith('_'):
                try:
                    self._load_tool(tool_dir)
                except Exception as e:
                    print(f"警告: 加载工具 {tool_dir.name} 失败: {e}")
    
    def _load_tool(self, tool_dir: Path):
        """加载单个工具"""
        tool_name = tool_dir.name
        define_file = tool_dir / "define.json"
        
        if not define_file.exists():
            raise FileNotFoundError(f"工具定义文件不存在: {define_file}")
        
        # 导入工具模块
        module_name = f"tools.{tool_name}"
        module = importlib.import_module(module_name)
        
        # 获取工具对象
        if hasattr(module, 'tool'):
            self.tools[tool_name] = module.tool
        else:
            raise AttributeError(f"工具模块 {module_name} 没有 tool 对象")
    
    def get_tool(self, tool_name: str) -> Any:
        """获取指定工具"""
        return self.tools.get(tool_name)
    
    def get_all_tools(self) -> Dict[str, Any]:
        """获取所有工具"""
        return self.tools
    
    def generate_tools_prompt(self) -> str:
        """生成工具介绍提示词"""
        if not self.tools:
            return "当前没有可用的工具。"
        
        # 工具调用规范（固定部分）
        header = """
# 工具调用规范

⚠️ **必须遵守**: 所有工具调用必须使用 JSON 格式传递参数。

标准格式：
```tool-name
{
    "参数名1": "参数值1",
    "参数名2": "参数值2"
}
```

示例 - 调用 bash 工具：
```bash
{
    "command": "ls -la"
}
```

禁止的错误用法：
```bash
ls -la  # 错误：缺少 JSON 格式，工具将无法执行
```

---

# 工具执行流程规则

1. **调用工具后立即停止输出**
   - 当你在回复中包含工具调用代码块后，必须立即结束本次回复
   - 禁止在工具调用后继续说话或做任何假设
   - 禁止预测工具执行结果

2. **等待工具执行结果**
   - 工具调用后，系统会返回执行结果
   - 只有收到实际的执行结果后，才能继续回复

3. **基于实际结果回复**
   - 收到工具结果后，根据实际返回的数据进行分析和回复
   - 如果工具执行失败，根据错误信息调整策略
   - 如果工具执行成功，基于返回的数据继续下一步

错误示例：
```
我来创建文件
```write
{"path": "test.txt", "content": "hello"}
```
文件已创建完成！  ← 错误：调用后不应继续说话
```

正确示例：
```
我来创建文件
```write
{"path": "test.txt", "content": "hello"}
```
← 正确：调用后立即停止，等待结果
```

---

# 可用工具列表

"""
        
        prompt_parts = [header]
        
        for tool_name, tool_obj in self.tools.items():
            prompt_parts.append(f"## {tool_name}\n")
            prompt_parts.append(f"{tool_obj.description}\n\n")
            
            if tool_obj.parameters:
                prompt_parts.append("**参数列表**：\n")
                for param in tool_obj.parameters:
                    prompt_parts.append(f"- `{param['name']}` ({param['type']}): {param['explanation']}\n")
                prompt_parts.append("\n")
            
            # 调用模板
            if tool_obj.parameters:
                prompt_parts.append("**调用模板**：\n")
                prompt_parts.append(f"```{tool_name}\n")
                prompt_parts.append("{\n")
                for i, param in enumerate(tool_obj.parameters):
                    example_value = self._get_example_value(param)
                    comma = "," if i < len(tool_obj.parameters) - 1 else ""
                    prompt_parts.append(f'    "{param["name"]}": {example_value}{comma}\n')
                prompt_parts.append("}\n")
                prompt_parts.append("```\n\n")
            
            if tool_obj.results:
                prompt_parts.append("**返回结果**：\n")
                for result in tool_obj.results:
                    prompt_parts.append(f"- `{result['name']}` ({result['type']}): {result['explanation']}\n")
                prompt_parts.append("\n")
        
        return "".join(prompt_parts)
    
    def _get_example_value(self, param: Dict) -> str:
        """根据参数类型生成示例值"""
        param_type = param.get('type', 'string').lower()
        param_name = param.get('name', '').lower()
        
        if param_type == 'string':
            if 'path' in param_name or 'file' in param_name:
                return '"example.txt"'
            elif 'command' in param_name:
                return '"ls -la"'
            elif 'content' in param_name:
                return '"Hello World"'
            else:
                return '"value"'
        elif param_type == 'number':
            return '10'
        elif param_type == 'boolean':
            return 'true'
        elif param_type == 'array':
            return '[]'
        elif param_type == 'object':
            return '{}'
        else:
            return '"value"'


# 全局工具加载器实例
tool_loader = ToolLoader()
