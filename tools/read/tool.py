"""
Read 工具 - 读取文件
"""
from pathlib import Path


def execute(params):
    """读取文件内容"""
    file_path = Path(params.path)
    start_line = getattr(params, 'start_line', None)
    end_line = getattr(params, 'end_line', None)
    
    try:
        # 检查文件是否存在
        if not file_path.exists():
            class Result:
                def __init__(self):
                    self.content = ''
                    self.lines = 0
                    self.total_lines = 0
                    self.error = f'文件不存在: {file_path}'
            return Result()
        
        # 读取文件
        with open(file_path, 'r', encoding='utf-8') as f:
            all_lines = f.readlines()
        
        total_lines = len(all_lines)
        
        # 处理行范围
        if start_line is not None or end_line is not None:
            start_idx = (start_line - 1) if start_line else 0
            end_idx = end_line if end_line else total_lines
            
            # 边界检查
            start_idx = max(0, start_idx)
            end_idx = min(total_lines, end_idx)
            
            selected_lines = all_lines[start_idx:end_idx]
        else:
            selected_lines = all_lines
        
        content = ''.join(selected_lines)
        lines_read = len(selected_lines)
        
        class Result:
            def __init__(self):
                self.content = content
                self.lines = lines_read
                self.total_lines = total_lines
                self.error = None
        return Result()
    
    except UnicodeDecodeError:
        class Result:
            def __init__(self):
                self.content = ''
                self.lines = 0
                self.total_lines = 0
                self.error = '文件编码错误，可能不是文本文件'
        return Result()
    
    except Exception as e:
        class Result:
            def __init__(self):
                self.content = ''
                self.lines = 0
                self.total_lines = 0
                self.error = f'读取文件失败: {str(e)}'
        return Result()
