import axios from 'axios';
import type { UploadResponse } from './types';

// 统一走Vite代理，baseURL设为根路径
export const apiClient = axios.create({
  baseURL: '/',
  timeout: 30000,
});

/**
 * 上传视频文件
 * @param file - 视频文件
 * @param description - 视频描述（目前未使用，保留用于扩展）
 * @returns thread_id
 */
export async function uploadVideo(file: File, _description: string): Promise<string> {
  const formData = new FormData();
  formData.append('video_file', file);

  try {
    // 走Vite代理，使用/api前缀
    const response = await apiClient.post<UploadResponse>('/api/upload_video', formData);
    if (!response.data || !response.data.thread_id) {
      throw new Error('Invalid response: missing thread_id');
    }
    return response.data.thread_id;
  } catch (error) {
    if (error instanceof Error) {
      console.error('Upload error details:', error.message);
      throw new Error(`Failed to upload video: ${error.message}`);
    }
    throw error;
  }
}

/**
 * 下载生成的音频文件
 * @param threadId - 线程 ID
 * @returns 音频 Blob
 */
export async function downloadAudio(threadId: string): Promise<Blob> {
  // 走Vite代理，使用/api前缀
  const response = await apiClient.get(`/api/download_audio/${threadId}`, {
    responseType: 'blob',
  });
  return response.data;
}

/**
 * 创建 WebSocket 连接
 * @param threadId - 线程 ID
 * @param userPrompt - 用户 prompt
 * @param onMessage - 消息处理回调
 * @param onError - 错误处理回调
 * @param onClose - 连接关闭回调
 * @returns WebSocket 实例
 */
export function createWebSocketConnection(
  threadId: string,
  userPrompt: string,
  onMessage: (message: any) => void,
  onError: (error: Event) => void,
  onClose: () => void
): WebSocket {
  // 让WebSocket也走Vite代理，使用相对路径
  const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
  const wsHost = window.location.host; // 直接用当前host
  const wsUrl = `${wsProtocol}//${wsHost}/api/agent?thread_id=${threadId}&user_prompt=${encodeURIComponent(userPrompt)}`;

  const ws = new WebSocket(wsUrl);

  // 先设置 onmessage，确保能接收任何消息
  ws.onmessage = (event) => {
    try {
      const message = JSON.parse(event.data);
      onMessage(message);
      console.log('✅ onMessage callback completed');
    } catch (e) {
      console.error('❌ Failed to parse WebSocket message:', e, 'Raw data:', event.data);
    }
  };

  ws.onopen = () => {
    console.log('🟢 WebSocket connected');
    // 不发送ready signal，直接让后端开始处理
  };

  ws.onerror = (error) => {
    console.error('WebSocket error:', error);
    onError(error);
  };

  ws.onclose = (event: CloseEvent) => {
    console.log('⚠️ WebSocket closed:', event.code, event.reason);
    // Call onClose callback - the App component will handle showing error if needed
    onClose();
  };

  return ws;
}

/**
 * 通过 WebSocket 发送消息
 * @param ws - WebSocket 实例
 * @param feedback - 反馈内容
 */
export function sendWebSocketMessage(ws: WebSocket, feedback: string): void {
  if (ws.readyState === WebSocket.OPEN) {
    ws.send(JSON.stringify({ feedback }));
  } else {
    console.warn('WebSocket is not connected');
  }
}
