"""
ZPure Agent - 提示词管理模块
负责生成和管理系统提示词
"""
import platform
import os
from datetime import datetime
from pathlib import Path
from core.config import config
from core.tool_loader import tool_loader


class PromptManager:
    """提示词管理器"""
    
    @staticmethod
    def generate_system_prompt(work_dir: str = None) -> str:
        """生成完整的系统提示词"""
        parts = []
        
        # 第一部分：助手身份定义
        parts.append("# 助手身份\n")
        parts.append(config.assistant_prompt)
        parts.append("\n\n")
        
        # 第二部分：工具介绍
        parts.append(tool_loader.generate_tools_prompt())
        parts.append("\n")
        
        # 第三部分：环境信息
        parts.append(PromptManager._generate_environment_info(work_dir))
        
        return "".join(parts)
    
    @staticmethod
    def _generate_environment_info(work_dir: str = None) -> str:
        """生成环境信息"""
        info_parts = []
        
        info_parts.append("# 环境信息\n\n")
        
        # 工作目录（使用会话的 work_dir）
        if work_dir:
            info_parts.append(f"**工作目录**: `{work_dir}`\n\n")
        else:
            # 如果没有提供，使用用户主目录
            home = Path.home()
            info_parts.append(f"**工作目录**: `{home}`\n\n")
        
        # 系统信息
        info_parts.append(f"**操作系统**: {platform.system()} {platform.release()}\n")
        info_parts.append(f"**平台**: {platform.platform()}\n")
        info_parts.append(f"**架构**: {platform.machine()}\n\n")
        
        # 终端环境
        shell = os.environ.get('SHELL', os.environ.get('COMSPEC', 'unknown'))
        info_parts.append(f"**终端**: {shell}\n")
        
        return "".join(info_parts)


# 全局提示词管理器实例
prompt_manager = PromptManager()
