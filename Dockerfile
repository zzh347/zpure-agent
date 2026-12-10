FROM python:3.11-slim

WORKDIR /app

# 安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制项目文件
COPY . .

# 创建必要的目录
RUN mkdir -p sessions

# 暴露端口（默认 5000，可通过环境变量覆盖）
EXPOSE 5000

# 启动服务
CMD ["python", "main.py"]
