# 使用案例

## 场景 1: 完整工作流程

1. 用户打开应用
2. 在页面底部上传一个 MP4 格式的宠物视频（最大 50MB）
3. 附上故事描述："这是我的萌宠狗狗在公园里玩耍的视频"
4. 点击 "✨ 发送" 按钮
5. 应用上传视频并获取 thread_id
6. 自动连接到后端 WebSocket
7. 在对话区实时显示处理进度
8. 后端返回 "interaction" 类型，显示生成的脚本
9. 用户可以：
   - 点击 "✓ 接受生成的脚本" 继续
   - 点击 "✏️ 添加修改" 输入修改建议
10. 最终后端返回 "complete" 消息
11. 应用自动下载生成的 MP3 音频
12. 用户可以下载音频或视频文件

## 场景 2: 修改脚本

如果用户对生成的脚本不满意：

1. 点击 "✏️ 添加修改" 按钮
2. 输入修改意见，如 "请让声音更温柔"
3. 点击 "提交" 按钮
4. 后端重新处理并返回新的脚本
5. 重复此过程直到满意

## 消息类型说明

- **info**: 系统信息（准备阶段等）
- **interaction**: 用户需要选择的消息（接受或修改脚本）
- **complete**: 任务完成消息
- **error**: 错误消息

## API 接口调用流程

### 1. 上传视频

```javascript
POST /upload_video
Body: FormData { video_file: File }
Response: { thread_id: string }
```

### 2. 开启 WebSocket 连接

```javascript
WS /agent?thread_id=xxx&user_prompt=xxx
Response: { type: string, content: string }
```

### 3. 发送反馈

```javascript
WS Send: { feedback: string }
```

### 4. 下载音频

```javascript
GET / download_audio / { thread_id };
Response: Blob(audio / mpeg);
```
