"""
ZPure Agent - Agent 核心逻辑
负责 AI 对话、工具调用的 ReAct 循环
"""
import httpx
import json
import re
from typing import List, Dict, Optional, Tuple
from core.config import config
from core.session import Session
from core.tool_loader import tool_loader


class Agent:
    """Agent 核心类"""
    
    def __init__(self):
        self.base_url = config.base_url
        self.api_key = config.api_key
        self.model_id = config.model_id
        self.tool_loader = tool_loader
    
    async def chat(self, session: Session, user_message: str) -> Dict:
        """
        处理用户消息并执行 ReAct 循环
        返回完整的会话上下文
        """
        # 添加用户消息
        session.add_message("user", user_message)
        
        # ReAct 循环
        max_iterations = 10  # 防止无限循环
        iteration = 0
        
        while iteration < max_iterations:
            iteration += 1
            
            # 调用 AI
            ai_response = await self._call_ai(session)
            
            if ai_response is None:
                # AI 调用失败
                session.add_message("agent", "错误: AI 调用失败，请稍后重试。")
                break
            
            # 添加 AI 消息
            session.add_message("ai", ai_response)
            
            # 检查是否有工具调用
            tool_calls = self._extract_tool_calls(ai_response)
            
            if not tool_calls:
                # 没有工具调用，循环结束
                break
            
            # 执行工具调用
            tool_results = []
            for tool_name, tool_params in tool_calls:
                result = await self._execute_tool(tool_name, tool_params, session)
                tool_results.append((tool_name, result))
            
            # 构建工具结果消息
            result_content = self._format_tool_results(tool_results)
            session.add_message("agent", result_content)
        
        if iteration >= max_iterations:
            session.add_message("agent", "警告: 达到最大迭代次数，循环终止。")
        
        return session.to_dict()
    
    async def _call_ai(self, session: Session) -> Optional[str]:
        """调用 AI API"""
        try:
            # 构建消息列表
            messages = []
            for msg in session.get_messages():
                role = msg["role"]
                content = msg["content"]
                
                # 映射角色
                if role == "ai":
                    api_role = "assistant"
                elif role == "agent":
                    api_role = "user"  # agent 消息作为 user 返回给 AI
                else:
                    api_role = role
                
                messages.append({
                    "role": api_role,
                    "content": content
                })
            
            # 发起请求
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.model_id,
                        "messages": messages,
                        "temperature": 0.7
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return data["choices"][0]["message"]["content"]
                else:
                    print(f"AI API 错误: {response.status_code} - {response.text}")
                    return None
        
        except Exception as e:
            print(f"AI 调用异常: {e}")
            return None
    
    def _extract_tool_calls(self, content: str) -> List[Tuple[str, Dict]]:
        """
        从 AI 响应中提取工具调用
        返回 [(tool_name, params), ...]
        """
        tool_calls = []
        
        # 匹配 markdown 代码块: ```tool-name\n{...}\n```
        pattern = r'```(\w+)\s*\n(.*?)\n```'
        matches = re.finditer(pattern, content, re.DOTALL)
        
        for match in matches:
            tool_name = match.group(1)
            json_str = match.group(2).strip()
            
            # 检查是否是工具调用（不是结果）
            if tool_name.endswith('-result'):
                continue
            
            # 检查工具是否存在
            if tool_name not in tool_loader.tools:
                continue
            
            # 解析 JSON 参数
            try:
                # 如果是空字符串，跳过
                if not json_str:
                    print(f"警告: 工具 {tool_name} 的参数为空")
                    continue
                
                params = json.loads(json_str)
                tool_calls.append((tool_name, params))
            except json.JSONDecodeError as e:
                print(f"工具参数解析失败 ({tool_name}): {e}")
                print(f"原始内容: {json_str[:100]}...")
                continue
        
        return tool_calls
    
    async def _execute_tool(self, tool_name: str, params: Dict, session: Session) -> Dict:
        """执行工具"""
        try:
            tool_obj = tool_loader.get_tool(tool_name)
            if not tool_obj:
                return {"error": f"工具 {tool_name} 不存在"}
            
            # 创建参数对象
            params_obj = tool_obj.Parameters(**params)
            
            # 执行工具
            result_obj = tool_obj.execute(params_obj)
            
            # 转换为字典
            if hasattr(result_obj, '__dict__'):
                return result_obj.__dict__
            else:
                return {"result": str(result_obj)}
        
        except Exception as e:
            return {"error": f"工具执行失败: {str(e)}"}
    
    def _format_tool_results(self, tool_results: List[Tuple[str, Dict]]) -> str:
        """格式化工具结果为 markdown"""
        parts = []
        for tool_name, result in tool_results:
            parts.append(f"```{tool_name}-result\n")
            parts.append(json.dumps(result, ensure_ascii=False, indent=2))
            parts.append("\n```\n")
        return "".join(parts)


# 全局 Agent 实例
agent = Agent()
