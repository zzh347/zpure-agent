"""
ZPure Agent - 主程序
一个独特的可自定义扩展工具的极简 Agent 框架
"""
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
import uvicorn

from core import config, session_manager, prompt_manager, agent


# 创建 FastAPI 应用（禁用文档）
app = FastAPI(
    title="ZPure Agent",
    description="一个独特的可自定义扩展工具的极简 Agent 框架",
    version="1.0.0",
    docs_url=None,      # 禁用 /docs
    redoc_url=None,     # 禁用 /redoc
    openapi_url=None    # 禁用 /openapi.json
)


# 请求模型
class ChatRequest(BaseModel):
    message: str


class SessionCreateRequest(BaseModel):
    work_dir: Optional[str] = None


# 响应模型
class SessionCreateResponse(BaseModel):
    session_id: str


@app.get("/")
async def root():
    """根路径"""
    return {
        "name": "ZPure Agent",
        "version": "1.0.0",
        "description": "一个独特的可自定义扩展工具的极简 Agent 框架"
    }


@app.post("/chat/create", response_model=SessionCreateResponse)
async def create_session(request: SessionCreateRequest):
    """
    创建新会话
    请求体：
    - work_dir: 工作目录（可选，默认为用户主目录 ~）
    返回会话 ID
    """
    try:
        # 创建会话，传入工作目录
        session = session_manager.create_session(
            system_prompt="",  # 先创建空的
            work_dir=request.work_dir
        )
        
        # 生成系统提示词（使用会话的 work_dir）
        system_prompt = prompt_manager.generate_system_prompt(session.work_dir)
        
        # 更新第一条消息（system）
        if session.messages and session.messages[0]['role'] == 'system':
            session.messages[0]['content'] = system_prompt
            session_manager.save_session(session)
        
        return SessionCreateResponse(session_id=session.session_id)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建会话失败: {str(e)}")


@app.post("/chat/{session_id}")
async def chat(session_id: str, request: ChatRequest):
    """
    与指定会话进行对话
    返回完整的会话上下文
    """
    try:
        # 获取会话
        session = session_manager.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail=f"会话不存在: {session_id}")
        
        # 执行对话
        result = await agent.chat(session, request.message)
        
        # 保存会话
        session_manager.save_session(session)
        
        return JSONResponse(content=result)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"对话失败: {str(e)}")


@app.post("/chat/{session_id}/retry")
async def retry_chat(session_id: str):
    """
    重试最后一次对话
    回到最新的用户消息重新发送给 AI
    """
    try:
        # 获取会话
        session = session_manager.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail=f"会话不存在: {session_id}")
        
        # 找到最后的用户消息
        messages = session.get_messages()
        if len(messages) <= 1:  # 只有系统消息
            raise HTTPException(status_code=400, detail="没有可重试的消息")
        
        # 找到最后一条用户消息的位置
        last_user_idx = -1
        for i in range(len(messages) - 1, -1, -1):
            if messages[i]["role"] == "user":
                last_user_idx = i
                break
        
        if last_user_idx == -1:
            raise HTTPException(status_code=400, detail="没有找到用户消息")
        
        # 获取用户消息内容
        user_message = messages[last_user_idx]["content"]
        
        # 删除从该用户消息之后的所有消息
        messages_to_remove = len(messages) - last_user_idx
        session.remove_last_messages(messages_to_remove)
        
        # 重新执行对话
        result = await agent.chat(session, user_message)
        
        # 保存会话
        session_manager.save_session(session)
        
        return JSONResponse(content=result)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"重试失败: {str(e)}")


@app.get("/session/{session_id}")
async def get_session(session_id: str):
    """
    获取指定会话的完整内容
    """
    try:
        session = session_manager.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail=f"会话不存在: {session_id}")
        
        return JSONResponse(content=session.to_dict())
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取会话失败: {str(e)}")


@app.post("/session/delete/{target}")
async def delete_session(target: str):
    """
    删除会话
    target 可以是具体的 session_id 或 "all" 删除所有会话
    """
    try:
        if target == "all":
            session_manager.delete_all_sessions()
            return {"message": "所有会话已删除"}
        else:
            success = session_manager.delete_session(target)
            if success:
                return {"message": f"会话 {target} 已删除"}
            else:
                raise HTTPException(status_code=404, detail=f"会话不存在: {target}")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除会话失败: {str(e)}")


@app.get("/sessions")
async def list_sessions():
    """
    列出所有会话 ID
    """
    try:
        session_ids = session_manager.list_sessions()
        return {"sessions": session_ids, "count": len(session_ids)}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"列出会话失败: {str(e)}")


if __name__ == "__main__":
    # 设置编码为 UTF-8，支持 emoji
    import sys
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    
    print(f"""
╭──────────────────────────────────────────────────────╮
│                   ZPure Agent                        │
│          极简可扩展的 Agent 框架                     │
╰──────────────────────────────────────────────────────╯

> 服务启动中...
> 端口: {config.port}
> 模型: {config.model_id}
> 工具数量: {len(agent.tool_loader.tools)}
    """)
    
    uvicorn.run(app, host="0.0.0.0", port=config.port)
