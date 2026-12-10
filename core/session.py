"""
ZPure Agent - 会话管理模块
负责会话的创建、存储、加载和管理
"""
import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional


class Session:
    """会话类"""
    
    def __init__(self, session_id: Optional[str] = None, work_dir: Optional[str] = None):
        if session_id:
            self.session_id = session_id
        else:
            self.session_id = str(uuid.uuid4())
        
        self.create_time = datetime.now().strftime("%Y-%m-%d-%H%M%S%f")
        
        # 工作目录，默认为用户主目录
        if work_dir:
            path = Path(work_dir).expanduser()
            if not path.is_absolute():
                raise ValueError(f"work_dir 必须是绝对路径或使用 ~ 符号，收到: {work_dir}")
            self.work_dir = str(path)
        else:
            self.work_dir = str(Path.home())
        
        self.messages: List[Dict[str, str]] = []
        self._message_counter = 0
    
    def add_message(self, role: str, content: str) -> str:
        """添加消息"""
        message_id = str(self._message_counter)
        self.messages.append({
            "role": role,
            "message_id": message_id,
            "content": content
        })
        self._message_counter += 1
        return message_id
    
    def get_messages(self) -> List[Dict[str, str]]:
        """获取所有消息"""
        return self.messages
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            "session_id": self.session_id,
            "create_time": self.create_time,
            "work_dir": self.work_dir,
            "messages": self.messages
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Session':
        """从字典创建会话"""
        session = cls(
            session_id=data["session_id"],
            work_dir=data.get("work_dir")  # 兼容旧数据
        )
        session.create_time = data["create_time"]
        session.messages = data["messages"]
        # 更新消息计数器
        if session.messages:
            max_id = max(int(msg["message_id"]) for msg in session.messages)
            session._message_counter = max_id + 1
        return session
    
    def remove_last_messages(self, count: int = 1):
        """移除最后 N 条消息（用于重试）"""
        if count > 0:
            self.messages = self.messages[:-count]
            if self.messages:
                max_id = max(int(msg["message_id"]) for msg in self.messages)
                self._message_counter = max_id + 1
            else:
                self._message_counter = 0


class SessionManager:
    """会话管理器"""
    
    def __init__(self, sessions_dir: str = "sessions"):
        # 获取项目根目录（main.py 所在目录）
        import sys
        if hasattr(sys.modules['__main__'], '__file__'):
            project_root = Path(sys.modules['__main__'].__file__).parent
        else:
            project_root = Path.cwd()
        
        # sessions 目录固定在项目根目录
        self.sessions_dir = project_root / sessions_dir
        self.sessions_dir.mkdir(parents=True, exist_ok=True)
        self._sessions: Dict[str, Session] = {}
    
    def create_session(self, system_prompt: str, work_dir: Optional[str] = None) -> Session:
        """创建新会话"""
        session = Session(work_dir=work_dir)
        # 添加系统提示词
        session.add_message("system", system_prompt)
        self._sessions[session.session_id] = session
        # 持久化
        self.save_session(session)
        return session
    
    def get_session(self, session_id: str) -> Optional[Session]:
        """获取会话"""
        # 先从内存中查找
        if session_id in self._sessions:
            return self._sessions[session_id]
        
        # 从文件中加载
        session = self.load_session(session_id)
        if session:
            self._sessions[session_id] = session
        return session
    
    def save_session(self, session: Session):
        """保存会话到文件"""
        filename = f"{session.create_time}_{session.session_id}.json"
        filepath = self.sessions_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(session.to_dict(), f, ensure_ascii=False, indent=2)
    
    def load_session(self, session_id: str) -> Optional[Session]:
        """从文件加载会话"""
        # 查找匹配的会话文件
        for filepath in self.sessions_dir.glob(f"*_{session_id}.json"):
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return Session.from_dict(data)
        return None
    
    def delete_session(self, session_id: str) -> bool:
        """删除会话"""
        # 从内存中删除
        if session_id in self._sessions:
            del self._sessions[session_id]
        
        # 从文件中删除
        for filepath in self.sessions_dir.glob(f"*_{session_id}.json"):
            filepath.unlink()
            return True
        return False
    
    def delete_all_sessions(self):
        """删除所有会话"""
        # 清空内存
        self._sessions.clear()
        
        # 删除所有文件
        for filepath in self.sessions_dir.glob("*.json"):
            filepath.unlink()
    
    def list_sessions(self) -> List[str]:
        """列出所有会话ID"""
        session_ids = []
        for filepath in self.sessions_dir.glob("*.json"):
            # 从文件名提取 session_id
            filename = filepath.stem
            if '_' in filename:
                session_id = filename.split('_', 1)[1]
                session_ids.append(session_id)
        return session_ids


# 全局会话管理器实例
session_manager = SessionManager()
