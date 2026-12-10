"""
Bash 工具 - 执行命令
"""
import subprocess
import sys
import platform
from pathlib import Path
from typing import Optional


def execute(params):
    """执行 bash 命令"""
    command = params.command
    cwd = params.cwd  # 必须指定
    timeout = getattr(params, 'timeout', 30)
    
    # 处理执行目录
    cwd = str(Path(cwd).expanduser().absolute())
    
    # 检查目录是否存在
    if not Path(cwd).exists():
        class Result:
            def __init__(self):
                self.stdout = ''
                self.stderr = ''
                self.returncode = -1
                self.error = f'目录不存在: {cwd}'
        return Result()
    
    # 根据操作系统选择编码
    if platform.system() == 'Windows':
        # Windows 下使用系统默认编码（通常是 GBK 或 CP936）
        import locale
        system_encoding = locale.getpreferredencoding(False)
    else:
        # Linux/Mac 下使用 UTF-8
        system_encoding = 'utf-8'
    
    try:
        # 执行命令
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=cwd,  # 设置执行目录
            encoding=system_encoding,  # 使用系统编码
            errors='replace'   # 遇到无法解码的字符时替换为 ?
        )
        
        # 创建结果对象
        class Result:
            def __init__(self):
                self.stdout = result.stdout
                self.stderr = result.stderr
                self.returncode = result.returncode
                self.error = None
        
        return Result()
    
    except subprocess.TimeoutExpired:
        class Result:
            def __init__(self):
                self.stdout = ''
                self.stderr = ''
                self.returncode = -1
                self.error = f'命令执行超时（超过 {timeout} 秒）'
        
        return Result()
    
    except Exception as e:
        class Result:
            def __init__(self):
                self.stdout = ''
                self.stderr = ''
                self.returncode = -1
                self.error = f'命令执行失败: {str(e)}'
        
        return Result()
