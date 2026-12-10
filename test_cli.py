#!/usr/bin/env python3
"""
ZPure Agent - 交互式 CLI 测试工具
提供类似 ChatGPT CLI 的交互体验
"""
import requests
import sys
import re


BASE_URL = "http://localhost:5000"
session_id = None


# ANSI 颜色代码
class Colors:
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    
    # 前景色
    BLACK = '\033[30m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    WHITE = '\033[37m'
    GRAY = '\033[90m'
    
    # 背景色
    BG_BLACK = '\033[40m'
    BG_GRAY = '\033[100m'


def render_markdown(text):
    """简单的 Markdown 渲染"""
    lines = text.split('\n')
    result = []
    in_code_block = False
    code_lang = None
    
    for line in lines:
        # 代码块
        if line.strip().startswith('```'):
            in_code_block = not in_code_block
            if in_code_block:
                code_lang = line.strip()[3:].strip()
                result.append(f"{Colors.GRAY}╭─ {code_lang or 'code'} ─────{Colors.RESET}")
            else:
                result.append(f"{Colors.GRAY}╰{'─' * 20}{Colors.RESET}")
                code_lang = None
            continue
        
        if in_code_block:
            # 代码块内容
            result.append(f"{Colors.GRAY}│{Colors.RESET} {Colors.CYAN}{line}{Colors.RESET}")
            continue
        
        # 标题
        if line.startswith('# '):
            result.append(f"\n{Colors.BOLD}{Colors.YELLOW}{line[2:]}{Colors.RESET}")
            continue
        elif line.startswith('## '):
            result.append(f"\n{Colors.BOLD}{Colors.CYAN}{line[3:]}{Colors.RESET}")
            continue
        elif line.startswith('### '):
            result.append(f"\n{Colors.BOLD}{line[4:]}{Colors.RESET}")
            continue
        
        # 列表
        if re.match(r'^[\-\*\+]\s', line):
            result.append(f"{Colors.GREEN}●{Colors.RESET} {line[2:]}")
            continue
        elif re.match(r'^\d+\.\s', line):
            match = re.match(r'^(\d+)\.\s(.*)$', line)
            if match:
                result.append(f"{Colors.YELLOW}{match.group(1)}.{Colors.RESET} {match.group(2)}")
                continue
        
        # 行内代码
        line = re.sub(r'`([^`]+)`', f'{Colors.CYAN}\\1{Colors.RESET}', line)
        
        # 粗体
        line = re.sub(r'\*\*([^*]+)\*\*', f'{Colors.BOLD}\\1{Colors.RESET}', line)
        
        # 链接（简化显示）
        line = re.sub(r'\[([^\]]+)\]\([^\)]+\)', f'{Colors.BLUE}\\1{Colors.RESET}', line)
        
        result.append(line)
    
    return '\n'.join(result)


def print_banner():
    """打印欢迎横幅"""
    print(f"\n{Colors.CYAN}{'═' * 70}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.CYAN}              ZPure Agent - 交互式测试终端{Colors.RESET}")
    print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}")
    print(f"{Colors.DIM}输入消息与 AI 对话，AI 会自动调用工具完成任务{Colors.RESET}")
    print()
    print(f"{Colors.YELLOW}命令:{Colors.RESET}")
    print(f"  {Colors.GREEN}/new [dir]{Colors.RESET}  - 创建新会话（可指定工作目录）")
    print(f"  {Colors.GREEN}/sessions{Colors.RESET}   - 列出所有会话")
    print(f"  {Colors.GREEN}/history{Colors.RESET}    - 查看当前会话历史")
    print(f"  {Colors.GREEN}/clear{Colors.RESET}      - 清屏")
    print(f"  {Colors.GREEN}/exit{Colors.RESET}       - 退出程序")
    print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}\n")


def create_session(work_dir=None):
    """创建新会话"""
    try:
        payload = {}
        if work_dir:
            payload["work_dir"] = work_dir
        
        response = requests.post(
            f"{BASE_URL}/chat/create",
            json=payload,
            timeout=5
        )
        if response.status_code == 200:
            sid = response.json()['session_id']
            print(f"{Colors.GREEN}✓{Colors.RESET} 新会话已创建: {Colors.DIM}{sid[:8]}...{Colors.RESET}")
            return sid
        else:
            print(f"{Colors.RED}✗ 创建会话失败: {response.status_code}{Colors.RESET}")
            return None
    except requests.exceptions.ConnectionError:
        print(f"{Colors.RED}✗ 无法连接到服务器，请确保服务已启动 (python main.py){Colors.RESET}")
        return None
    except Exception as e:
        print(f"{Colors.RED}✗ 创建会话异常: {e}{Colors.RESET}")
        return None


def send_message(sid, message):
    """发送消息并获取响应"""
    try:
        response = requests.post(
            f"{BASE_URL}/chat/{sid}",
            json={"message": message},
            timeout=120
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"{Colors.RED}✗ 发送失败: {response.status_code}{Colors.RESET}")
            return None
    except requests.exceptions.Timeout:
        print(f"{Colors.YELLOW}⚠ 请求超时，AI 可能还在思考{Colors.RESET}")
        return None
    except Exception as e:
        print(f"{Colors.RED}✗ 发送异常: {e}{Colors.RESET}")
        return None


def print_messages(data, show_all=False):
    """打印消息"""
    if not data or 'messages' not in data:
        return
    
    messages = data['messages']
    
    if show_all:
        # 显示所有消息
        for msg in messages:
            role = msg['role']
            content = msg['content']
            
            if role == 'system':
                continue
            elif role == 'user':
                print(f"\n{Colors.BG_GRAY}{Colors.WHITE} You {Colors.RESET}")
                print(content)
            elif role == 'ai':
                print(f"\n{Colors.BLUE}{'─' * 70}{Colors.RESET}")
                print(render_markdown(content))
                print(f"{Colors.BLUE}{'─' * 70}{Colors.RESET}")
            elif role == 'agent':
                print(f"{Colors.DIM}[工具执行]{Colors.RESET}")
    else:
        # 只显示最新的 AI 回复
        last_ai = None
        tool_calls = 0
        
        for msg in reversed(messages):
            if msg['role'] == 'ai' and last_ai is None:
                last_ai = msg['content']
            elif msg['role'] == 'agent':
                tool_calls += 1
        
        if last_ai:
            print(f"\n{Colors.BLUE}{'─' * 70}{Colors.RESET}")
            print(render_markdown(last_ai))
            print(f"{Colors.BLUE}{'─' * 70}{Colors.RESET}")
            
            if tool_calls > 0:
                print(f"{Colors.DIM}(调用了 {tool_calls} 个工具){Colors.RESET}")


def list_sessions():
    """列出所有会话"""
    try:
        response = requests.get(f"{BASE_URL}/sessions", timeout=5)
        if response.status_code == 200:
            data = response.json()
            sessions = data.get('sessions', [])
            count = data.get('count', 0)
            
            if count == 0:
                print(f"{Colors.YELLOW}暂无会话{Colors.RESET}")
            else:
                print(f"\n{Colors.CYAN}会话列表 (共 {count} 个):{Colors.RESET}")
                for sid in sessions[:10]:
                    print(f"  {Colors.GREEN}●{Colors.RESET} {Colors.DIM}{sid}{Colors.RESET}")
                if count > 10:
                    print(f"{Colors.DIM}  ... 还有 {count - 10} 个{Colors.RESET}")
        else:
            print(f"{Colors.RED}✗ 获取会话列表失败{Colors.RESET}")
    except Exception as e:
        print(f"{Colors.RED}✗ 异常: {e}{Colors.RESET}")


def show_history(sid):
    """显示会话历史"""
    try:
        response = requests.get(f"{BASE_URL}/session/{sid}", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"\n{Colors.CYAN}{'═' * 70}{Colors.RESET}")
            print(f"{Colors.BOLD}会话历史{Colors.RESET} {Colors.DIM}(ID: {sid[:8]}...){Colors.RESET}")
            print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}")
            print_messages(data, show_all=True)
            print(f"{Colors.CYAN}{'═' * 70}{Colors.RESET}\n")
        else:
            print(f"{Colors.RED}✗ 获取历史失败{Colors.RESET}")
    except Exception as e:
        print(f"{Colors.RED}✗ 异常: {e}{Colors.RESET}")


def main():
    """主循环"""
    global session_id
    
    print_banner()
    
    # 检查服务器连接
    print(f"{Colors.DIM}正在连接服务器...{Colors.RESET}")
    session_id = create_session()
    if not session_id:
        print(f"\n{Colors.YELLOW}提示: 请先启动服务 (python main.py){Colors.RESET}")
        return
    
    print(f"{Colors.GREEN}✓{Colors.RESET} 已连接 {Colors.DIM}(会话 ID: {session_id[:8]}...){Colors.RESET}\n")
    
    # 主循环
    while True:
        try:
            # 获取用户输入
            user_input = input(f"{Colors.BG_GRAY}{Colors.WHITE} You {Colors.RESET} ").strip()
            
            if not user_input:
                continue
            
            # 处理命令
            if user_input.startswith('/'):
                cmd = user_input.lower()
                
                if cmd == '/exit':
                    print(f"\n{Colors.CYAN}再见！{Colors.RESET}")
                    break
                
                elif cmd.startswith('/new'):
                    # 解析可选的 work_dir 参数
                    parts = user_input.split(maxsplit=1)
                    work_dir = parts[1] if len(parts) > 1 else None
                    
                    if work_dir:
                        print(f"{Colors.DIM}创建会话，工作目录: {work_dir}{Colors.RESET}")
                    
                    session_id = create_session(work_dir)
                    if not session_id:
                        print(f"{Colors.YELLOW}⚠ 创建失败，继续使用当前会话{Colors.RESET}")
                
                elif cmd == '/sessions':
                    list_sessions()
                
                elif cmd == '/history':
                    if session_id:
                        show_history(session_id)
                    else:
                        print(f"{Colors.YELLOW}⚠ 当前没有活动会话{Colors.RESET}")
                
                elif cmd == '/clear':
                    print("\033[2J\033[H")
                    print_banner()
                    if session_id:
                        print(f"{Colors.DIM}当前会话: {session_id[:8]}...{Colors.RESET}\n")
                
                else:
                    print(f"{Colors.RED}✗ 未知命令: {user_input}{Colors.RESET}")
                    print(f"{Colors.DIM}可用命令: /new [dir], /sessions, /history, /clear, /exit{Colors.RESET}")
                
                continue
            
            # 发送消息
            if not session_id:
                print(f"{Colors.YELLOW}⚠ 请先创建会话 (/new){Colors.RESET}")
                continue
            
            print(f"{Colors.DIM}AI 思考中...{Colors.RESET}")
            result = send_message(session_id, user_input)
            
            if result:
                print_messages(result)
            else:
                print(f"{Colors.YELLOW}⚠ 未收到响应，输入 /history 查看会话状态{Colors.RESET}")
        
        except KeyboardInterrupt:
            print(f"\n\n{Colors.CYAN}再见！{Colors.RESET}")
            break
        
        except Exception as e:
            print(f"\n{Colors.RED}✗ 异常: {e}{Colors.RESET}")
            print(f"{Colors.DIM}输入 /exit 退出或继续对话{Colors.RESET}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n{Colors.RED}✗ 程序异常: {e}{Colors.RESET}")
        sys.exit(1)
