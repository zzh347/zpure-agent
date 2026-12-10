# ZPure Agent - 完整使用指南

本文档提供 ZPure Agent 的完整使用说明，包括部署、使用、API 接口和自定义工具开发。

---

## 目录

- [快速开始](#快速开始)
- [部署方式](#部署方式)
- [API 接口](#api-接口)
- [配置说明](#配置说明)
- [自定义工具](#自定义工具)
- [常见问题](#常见问题)

---

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置

选择以下任一方式配置：

**方式 A：使用 config.yaml**
```bash
cp config.yaml.example config.yaml
vim config.yaml  # 填入你的 API 配置
```

**方式 B：使用 .env 文件**
```bash
cp .env.example .env
vim .env  # 填入你的 API 配置
```

**方式 C：使用环境变量**
```bash
export ZPURE_API_KEY=your-api-key
export ZPURE_MODEL_ID=gpt-4
```

> 配置优先级：环境变量 > .env > config.yaml

### 3. 启动服务

```bash
python main.py
```

服务将在 `http://localhost:5000` 启动。

### 4. 测试

**使用交互式 CLI：**
```bash
python test_cli.py
```

**或调用 API：**
```bash
# 创建会话（默认工作目录为 ~）
curl -X POST http://localhost:5000/chat/create \
  -H "Content-Type: application/json" \
  -d '{}'

# 或指定工作目录
curl -X POST http://localhost:5000/chat/create \
  -H "Content-Type: application/json" \
  -d '{"work_dir": "/path/to/workspace"}'

# 发送消息
curl -X POST http://localhost:5000/chat/{session_id} \
  -H "Content-Type: application/json" \
  -d '{"message": "你好"}'
```

---

## 部署方式

### 本地部署

直接运行：
```bash
python main.py
```

### Docker 部署

**1. 配置环境变量**
```bash
cp .env.example .env
vim .env  # 填入配置
```

**2. 启动服务**
```bash
docker-compose up -d
```

**3. 查看日志**
```bash
docker-compose logs -f
```

**4. 停止服务**
```bash
docker-compose down
```



---

## API 接口

### 基础信息

- **Base URL**: `http://localhost:5000`
- **数据格式**: JSON
- **认证**: 无（建议生产环境添加认证）

### 1. 根路径

**GET /**

获取服务基本信息。

**响应：**
```json
{
  "name": "ZPure Agent",
  "version": "1.0.0",
  "description": "一个独特的可自定义扩展工具的极简 Agent 框架"
}
```

### 2. 创建会话

**POST /chat/create**

创建一个新的对话会话。

**请求体：**
```json
{
  "work_dir": "/path/to/workspace"  // 可选，默认为 ~（用户主目录）
}
```

**响应：**
```json
{
  "session_id": "uuid-string"
}
```

**说明：**
- `work_dir` 为可选参数，指定该会话的工作目录
- 如果不提供 `work_dir`，默认为用户主目录（`~`）
- **必须使用绝对路径**（如 `/home/user/project` 或 `C:/Users/zzh/project`）或 `~` 符号
- 不支持相对路径（如 `./workspace`）
- bash 工具执行命令时可以通过 `cwd` 参数指定执行目录

### 3. 发送消息

**POST /chat/{session_id}**

向指定会话发送消息，AI 会自动调用工具并返回结果。

**请求体：**
```json
{
  "message": "请帮我创建一个 test.txt 文件"
}
```

**响应：**
```json
{
  "session_id": "uuid-string",
  "create_time": "2024-01-01-120000000000",
  "work_dir": "/home/user/workspace",
  "messages": [
    {
      "role": "system",
      "message_id": "0",
      "content": "系统提示词..."
    },
    {
      "role": "user",
      "message_id": "1",
      "content": "请帮我创建一个 test.txt 文件"
    },
    {
      "role": "ai",
      "message_id": "2",
      "content": "我来创建文件\n```write\n{...}\n```"
    },
    {
      "role": "agent",
      "message_id": "3",
      "content": "```write-result\n{...}\n```"
    },
    {
      "role": "ai",
      "message_id": "4",
      "content": "文件创建成功！"
    }
  ]
}
```

### 4. 重试对话

**POST /chat/{session_id}/retry**

回到最后一条用户消息，重新执行对话。

**响应：** 同发送消息

### 5. 获取会话

**GET /session/{session_id}**

获取指定会话的完整内容。

**响应：** 同发送消息

### 6. 列出会话

**GET /sessions**

列出所有会话 ID。

**响应：**
```json
{
  "sessions": ["uuid1", "uuid2", ...],
  "count": 2
}
```

### 7. 删除会话

**POST /session/delete/{target}**

删除指定会话或所有会话。

- `target` 可以是会话 ID 或 `all`（删除所有）

**响应：**
```json
{
  "message": "会话 xxx 已删除"
}
```

---

## 配置说明

### 配置文件（config.yaml）

```yaml
# AI 服务配置
base_url: "https://api.openai.com/v1"
api_key: "your-api-key-here"
model_id: "gpt-4"

# 服务端口
port: 5000

# 助手身份定义
assistant_prompt: |
  你是一个强大的 AI 助手...
```

### 环境变量

```bash
ZPURE_BASE_URL       # API 地址
ZPURE_API_KEY        # API 密钥
ZPURE_MODEL_ID       # 模型 ID
ZPURE_PORT           # 服务端口
ZPURE_ASSISTANT_PROMPT  # 助手提示词
```

### 配置优先级

```
环境变量 > .env 文件 > config.yaml
```

这意味着：
- 可以用 config.yaml 作为基础配置
- 用 .env 覆盖部分配置（如 API Key）
- 用环境变量临时覆盖（生产环境）

---

## 自定义工具

ZPure Agent 的核心特性是可以轻松添加自定义工具。

### 工具结构

每个工具是 `tools/` 目录下的一个独立包：

```
tools/
└── your-tool/
    ├── __init__.py      # 模块初始化（通用模板）
    ├── define.json      # 工具定义
    └── tool.py          # 工具实现
```

### 创建新工具

#### 1. 创建工具目录

```bash
mkdir tools/your-tool
```

#### 2. 编写 define.json

定义工具的名称、描述、参数和返回结果：

```json
{
    "tool-name": "your-tool",
    "description": "工具描述",
    "parameters": [
        {
            "name": "param1",
            "type": "string",
            "explanation": "参数说明"
        }
    ],
    "results": [
        {
            "name": "result1",
            "type": "string",
            "explanation": "结果说明"
        }
    ]
}
```

**参数类型：** `string`、`number`、`boolean`、`array`、`object`

#### 3. 编写 tool.py

实现工具的执行逻辑：

```python
def execute(params):
    """执行工具"""
    # 1. 获取参数
    param1 = params.param1
    
    # 2. 执行业务逻辑
    try:
        result = do_something(param1)
        
        # 3. 返回成功结果
        class Result:
            def __init__(self):
                self.result1 = result
                self.error = None
        
        return Result()
    
    except Exception as e:
        # 4. 返回错误结果
        class Result:
            def __init__(self):
                self.result1 = None
                self.error = str(e)
        
        return Result()
```

**关键点：**
- 函数名必须是 `execute`
- 参数是动态生成的对象，通过 `params.参数名` 访问
- 必须返回一个对象，属性对应 `define.json` 中的 `results`
- 使用 `error` 字段返回错误信息

#### 4. 复制 __init__.py

从其他工具复制初始化文件：

```bash
cp tools/bash/__init__.py tools/your-tool/
```

这个文件是通用模板，会自动：
- 加载 `define.json`
- 生成参数类和结果类
- 包装 `execute` 函数

#### 5. 重启服务

```bash
# 停止服务（Ctrl+C）
# 重新启动
python main.py
```

工具会自动加载，AI 就可以使用了！

### 工具示例：HTTP 请求工具

**define.json**
```json
{
    "tool-name": "http",
    "description": "发送 HTTP 请求",
    "parameters": [
        {
            "name": "url",
            "type": "string",
            "explanation": "请求的 URL"
        },
        {
            "name": "method",
            "type": "string",
            "explanation": "HTTP 方法（GET/POST/PUT/DELETE）"
        }
    ],
    "results": [
        {
            "name": "status_code",
            "type": "number",
            "explanation": "HTTP 状态码"
        },
        {
            "name": "content",
            "type": "string",
            "explanation": "响应内容"
        },
        {
            "name": "error",
            "type": "string",
            "explanation": "错误信息"
        }
    ]
}
```

**tool.py**
```python
import requests

def execute(params):
    """发送 HTTP 请求"""
    url = params.url
    method = params.method.upper()
    
    try:
        response = requests.request(method, url, timeout=10)
        
        class Result:
            def __init__(self):
                self.status_code = response.status_code
                self.content = response.text
                self.error = None
        
        return Result()
    
    except Exception as e:
        class Result:
            def __init__(self):
                self.status_code = 0
                self.content = ""
                self.error = str(e)
        
        return Result()
```

### 工具调用格式

AI 会按以下格式调用工具：

```markdown
```tool-name
{
    "param1": "value1",
    "param2": "value2"
}
\```
```

Agent 返回结果：

```markdown
```tool-name-result
{
    "result1": "value1",
    "error": null
}
\```
```

---

## 常见问题

### Q: 如何修改 AI 的行为？

A: 编辑 `config.yaml` 中的 `assistant_prompt`，自定义 AI 的身份和行为方式。

### Q: 工具没有被加载？

A: 检查：
1. 工具目录结构是否正确
2. `define.json` 格式是否正确
3. `__init__.py` 是否存在
4. 重启服务

### Q: AI 调用工具失败？

A: 查看服务端日志，检查：
1. 工具参数是否正确
2. `tool.py` 中的 `execute` 函数是否有异常
3. 返回对象的属性是否与 `define.json` 匹配

### Q: 如何查看详细的对话过程？

A: 使用 `GET /session/{session_id}` 获取会话的完整历史，包括所有的用户消息、AI 回复和工具调用结果。

### Q: 如何备份会话数据？

A: 会话数据存储在 `sessions/` 目录，直接备份该目录即可：
```bash
tar -czf sessions-backup.tar.gz sessions/
```

### Q: 支持哪些 AI 模型？

A: 支持任何兼容 OpenAI Chat Completions 格式的 AP.

### Q: 如何控制会话的工作目录？

A: 创建会话时通过 `work_dir` 参数指定：
```bash
curl -X POST http://localhost:5000/chat/create \
  -H "Content-Type: application/json" \
  -d '{"work_dir": "/path/to/workspace"}'
```

**注意：**
- 必须使用绝对路径（如 `/home/user/project` 或 `C:/Users/zzh/project`）
- 或使用 `~` 符号（如 `~/Documents`）
- 不支持相对路径（如 `./workspace`）

如果不指定，默认为用户主目录（`~`）。

### Q: 如何限制工具的权限？

A: 在 `tool.py` 的 `execute` 函数中添加权限检查：
```python
def execute(params):
    path = params.path
    
    # 检查路径是否在允许范围内
    allowed_dirs = ['/tmp', '/workspace']
    if not any(path.startswith(d) for d in allowed_dirs):
        class Result:
            def __init__(self):
                self.error = "路径不在允许的范围内"
        return Result()
    
    # 继续执行...
```

---

