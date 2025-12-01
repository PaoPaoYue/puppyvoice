# PuppyVoice - AI 宠物视频配音生成器

🐕 一个创意十足的应用，可以根据宠物视频自动生成有趣的配音脚本，并合成语音。通过对话式的交互，让用户能够调整和优化生成的内容。

## 📋 项目结构

```
puppyVoice/
├── backend/           # Python FastAPI 后端服务
│   ├── bootstrap.py  # FastAPI 应用启动文件
│   ├── agent/        # AI Agent 模块
│   │   ├── agent.py  # 主 Agent 实现
│   │   └── utils/    # 工具函数
│   │       ├── extraction.py    # 视频提取
│   │       ├── prompts.py       # Prompt 模板
│   │       ├── state.py         # 状态管理
│   │       ├── tts.py           # 文本转语音
│   │       └── nodes.py         # Graph 节点
│   └── tmp/          # 临时文件存储目录
│
└── frontend/          # React TypeScript 前端应用
    ├── src/
    │   ├── components/      # React 组件
    │   ├── styles/         # CSS 样式
    │   ├── types.ts        # 类型定义
    │   ├── api.ts          # API 接口
    │   └── main.tsx        # 应用入口
    ├── index.html          # HTML 模板
    ├── vite.config.ts      # Vite 配置
    └── package.json        # 项目配置
```

## 🚀 快速开始

### 前置要求

- Python 3.8+
- Node.js 16+
- npm 或 yarn

### 后端启动

```bash
cd backend
pip install -r requirements.txt
python bootstrap.py
```

后端服务将在 `http://localhost:8000` 启动。

可用的 API 端点：

- `POST /upload_video` - 上传视频文件
- `GET /download_audio/{thread_id}` - 下载生成的音频
- `WS /agent` - WebSocket 连接进行流式处理

### 前端启动

```bash
cd frontend
npm install
npm run dev
```

前端应用将在 `http://localhost:5173` 启动。

## 💡 工作流程

```
┌─────────────────────────────────────────────────────────────┐
│                    用户界面 (React 前端)                      │
└──────────────────────────┬──────────────────────────────────┘
                          │
                          ▼
          ┌──────────────────────────────┐
          │  1. 上传视频 + 描述          │
          │  POST /upload_video          │
          └──────────────┬───────────────┘
                         │
                         ▼
          ┌──────────────────────────────┐
          │  获取 thread_id              │
          │  连接 WS /agent              │
          └──────────────┬───────────────┘
                         │
                         ▼
   ┌─────────────────────────────────────────────┐
   │        后端 AI Agent (FastAPI)               │
   │  ┌──────────────────────────────────────┐   │
   │  │ 2. 解析视频 (提取关键帧、检测对象)    │   │
   │  └────────────┬─────────────────────────┘   │
   │               ▼                              │
   │  ┌──────────────────────────────────────┐   │
   │  │ 3. 生成配音脚本 (LLM)                 │   │
   │  │    发送 type=interaction             │   │
   │  └────────────┬─────────────────────────┘   │
   │               ▼                              │
   │  ┌──────────────────────────────────────┐   │
   │  │ 4. 等待用户反馈                       │   │
   │  │    (接受或修改)                       │   │
   │  └────────────┬─────────────────────────┘   │
   │               ▼                              │
   │  ┌──────────────────────────────────────┐   │
   │  │ 5. 合成语音 (TTS)                    │   │
   │  │    发送 type=complete                │   │
   │  └──────────────────────────────────────┘   │
   └────────────────┬─────────────────────────────┘
                    │
                    ▼
          ┌──────────────────────────────┐
          │  GET /download_audio         │
          │  下载 MP3 文件                 │
          └──────────────┬───────────────┘
                         │
                         ▼
          ┌──────────────────────────────┐
          │  前端合成视频 + 音频          │
          │  展示在对话区                 │
          └──────────────────────────────┘
```

## 🎯 主要功能

### 前端特性

✨ **视频上传**

- 支持 MP4 格式
- 文件大小限制 50MB
- 文件验证

💬 **实时对话**

- WebSocket 流式接收消息
- 清晰的对话展示
- 流畅的动画过渡

📝 **脚本交互**

- 查看生成的配音脚本
- 接受或修改脚本
- 实时反馈处理

🎵 **音频处理**

- 自动下载生成的音频
- 支持音频播放
- 视频合成展示

🎨 **UI/UX**

- 清新可爱的设计风格
- 响应式布局（手机/桌面）
- 流畅的过渡动画
- 实时加载提示

### 后端特性

🤖 **AI 驱动**

- 使用 LangGraph 构建 Agent 工作流
- 支持多轮交互
- 智能脚本生成

🎬 **视频处理**

- 视频格式解析
- 关键帧提取
- 内容检测

🔊 **语音合成**

- 文本转语音 (TTS)
- 支持多种配音风格

💾 **文件管理**

- 临时文件存储
- 自动清理机制

## 🛠️ 技术栈

### 前端

- React 18 - UI 框架
- TypeScript - 类型安全
- Vite - 快速构建工具
- Axios - HTTP 客户端
- CSS3 - 现代样式

### 后端

- FastAPI - Web 框架
- LangGraph - Agent 编排
- Python 3.8+ - 编程语言

## 📝 API 文档

### 上传视频

```
POST /upload_video
Content-Type: multipart/form-data

Body:
- video_file: File (mp4, max 50MB)

Response:
{
  "thread_id": "1234567890"
}
```

### WebSocket 连接

```
WS /agent?thread_id=xxx&user_prompt=xxx

消息格式:
{
  "type": "info|interaction|complete|error",
  "content": "消息内容"
}

用户发送:
{
  "feedback": "用户反馈内容"
}
```

### 下载音频

```
GET /download_audio/{thread_id}

Response:
- Content-Type: audio/mpeg
- 返回 MP3 二进制数据
```

## 🧪 开发指南

### 添加新的提示词

编辑 `backend/agent/utils/prompts.py`：

```python
CUSTOM_PROMPT = """
你的提示词内容...
"""
```

### 修改 WebSocket 消息类型

编辑 `frontend/src/types.ts`：

```typescript
export enum InstructionType {}
// 添加新类型
```

### 扩展 UI 组件

在 `frontend/src/components/` 创建新组件。

## ⚙️ 配置

### 后端配置

编辑 `backend/bootstrap.py` 中的配置：

```python
# 监听地址
host = "0.0.0.0"
port = 8000

# WebSocket 超时时间
timeout = 30
```

### 前端配置

编辑 `frontend/vite.config.ts`：

```typescript
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      // ...
    }
  }
}
```

## 🐛 故障排除

### WebSocket 连接失败

- 确认后端服务已启动
- 检查 API 地址配置
- 查看浏览器控制台错误

### 视频上传失败

- 检查文件格式（必须是 MP4）
- 检查文件大小（不超过 50MB）
- 确认后端存储目录可写

### 音频下载失败

- 确认处理已完成
- 检查临时文件目录
- 查看后端日志

## 📦 部署

### Docker 部署

```bash
# 后端
docker build -t puppyvoice-backend ./backend
docker run -p 8000:8000 puppyvoice-backend

# 前端
docker build -t puppyvoice-frontend ./frontend
docker run -p 5173:5173 puppyvoice-frontend
```

### 生产环境

前端：

```bash
npm run build
# 使用 nginx/http-server 提供静态文件
```

后端：

```bash
python -m uvicorn bootstrap:app --host 0.0.0.0 --port 8000
```

## 📄 许可证

MIT License

## 👨‍💻 贡献

欢迎提交 Issues 和 Pull Requests！

## 📞 支持

如有问题或建议，请提出 Issue。

---

Made with ❤️ for pet lovers and AI enthusiasts
