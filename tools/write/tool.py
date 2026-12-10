"""
Write 工具 - 写入文件
"""
from pathlib import Path


def execute(params):
    """写入文件内容"""
    file_path = Path(params.path)
    content = params.content
    
    try:
        # 确保父目录存在
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 写入文件
        with open(file_path, 'w', encoding='utf-8') as f:
            bytes_written = f.write(content)
        
        class Result:
            def __init__(self):
                self.success = True
                self.path = str(file_path)
                self.bytes_written = bytes_written
                self.error = None
        return Result()
    
    except Exception as e:
        class Result:
            def __init__(self):
                self.success = False
                self.path = str(file_path)
                self.bytes_written = 0
                self.error = f'写入文件失败: {str(e)}'
        return Result()
