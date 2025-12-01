# PuppyVoice Frontend

一个清新可爱的 React 前端应用，用于与后端 API 交互，实现宠物视频配音生成功能。

## 功能特性

✨ **视频上传** - 支持 MP4 格式，最大 50MB
💬 **交互式对话** - 流式接收后端消息
📝 **脚本修改** - 接受或修改生成的脚本
🎵 **音频下载** - 获取生成的 MP3 音频文件
🎨 **清新界面** - 现代化设计，流畅动画效果

## 快速开始

### 安装依赖

```bash
npm install
```

### 开发模式

```bash
npm run dev
```

应用将在 `http://localhost:5173` 启动

### 构建生产版本

```bash
npm run build
```

## 项目结构

```
frontend/
├── src/
│   ├── components/          # React 组件
│   │   ├── App.tsx         # 主应用组件
│   │   ├── ChatMessages.tsx # 聊天消息显示组件
│   │   ├── VideoUploadInput.tsx # 视频上传输入组件
│   │   └── InteractionInput.tsx  # 交互反馈输入组件
│   ├── styles/             # 样式文件
│   │   ├── global.css      # 全局样式
│   │   ├── messages.css    # 消息样式
│   │   ├── input.css       # 输入区域样式
│   │   └── app.css         # 应用容器样式
│   ├── types.ts            # TypeScript 类型定义
│   ├── api.ts              # API 接口调用
│   └── main.tsx            # 应用入口
├── index.html              # HTML 模板
├── vite.config.ts          # Vite 配置
├── tsconfig.json           # TypeScript 配置
└── package.json            # 项目配置

```

## 工作流程

1. **上传视频** - 用户选择 MP4 视频并输入故事描述
2. **获取 thread_id** - 调用 `/upload_video` API 获取线程 ID
3. **连接 WebSocket** - 使用 thread_id 连接到 `/agent` WebSocket 端点
4. **接收消息** - 流式接收后端消息并在对话区展示
5. **交互反馈** - 用户可选择接受或修改生成的脚本
6. **下载结果** - 完成后下载 MP3 音频文件

## 配置

### API 服务器地址

编辑 `src/api.ts` 中的 `API_BASE` 变量：

```typescript
const API_BASE = "http://localhost:8000"; // 改为你的后端服务器地址
```

## 样式说明

- **色彩方案** - 使用紫色渐变 (#667eea → #764ba2)
- **动画** - 淡入、滑动等流畅过渡效果
- **响应式** - 支持移动端和桌面端

## 浏览器支持

- Chrome (推荐)
- Firefox
- Safari
- Edge

## 技术栈

- React 18
- TypeScript
- Vite
- Axios
- CSS3

## 许可证

MIT
