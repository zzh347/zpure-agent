"""
Edit 工具 - 编辑文件
"""
from pathlib import Path


def execute(params):
    """编辑文件内容"""
    file_path = Path(params.path)
    edits = params.edits
    
    try:
        # 检查文件是否存在
        if not file_path.exists():
            class Result:
                def __init__(self):
                    self.success = False
                    self.path = str(file_path)
                    self.edits_applied = 0
                    self.error = f'文件不存在: {file_path}'
            return Result()
        
        # 读取原文件内容
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 应用编辑
        edits_applied = 0
        errors = []
        
        for i, edit in enumerate(edits):
            old_text = edit.get('old_text', '')
            new_text = edit.get('new_text', '')
            
            # 检查 old_text 是否存在
            if old_text not in content:
                errors.append(f"编辑 {i+1}: 未找到匹配的文本")
                continue
            
            # 检查 old_text 是否唯一
            count = content.count(old_text)
            if count > 1:
                errors.append(f"编辑 {i+1}: 找到 {count} 处匹配，不唯一")
                continue
            
            # 执行替换
            content = content.replace(old_text, new_text, 1)
            edits_applied += 1
        
        # 写回文件
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        # 构建结果
        if errors:
            error_msg = "; ".join(errors)
        else:
            error_msg = None
        
        class Result:
            def __init__(self):
                self.success = edits_applied > 0
                self.path = str(file_path)
                self.edits_applied = edits_applied
                self.error = error_msg
        return Result()
    
    except Exception as e:
        class Result:
            def __init__(self):
                self.success = False
                self.path = str(file_path)
                self.edits_applied = 0
                self.error = f'编辑文件失败: {str(e)}'
        return Result()
