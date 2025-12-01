import React from 'react';
import ChatMessages from './ChatMessages';
import VideoUploadInput from './VideoUploadInput';
import InteractionInput from './InteractionInput';
import type { Message } from '../types';
import { uploadVideo, createWebSocketConnection, sendWebSocketMessage, downloadAudio } from '../api';
import { composeVideoWithAudio } from '../videoComposer';
import '../styles/app.css';

interface AppState {
  threadId: string | null;
  messages: Message[];
  selectedFile: File | null;
  description: string;
  isLoading: boolean;
  isProcessing: boolean;
  isWaitingForFeedback: boolean;
  currentInteraction: string | null;
  isComplete: boolean;
  error: string | null;
  ws: WebSocket | null;
  audioUrl?: string;
  videoUrl?: string;
  composedVideoUrl?: string;
  isComposing: boolean;
}

export const App: React.FC = () => {
  const [state, setState] = React.useState<AppState>({
    threadId: null,
    messages: [],
    selectedFile: null,
    description: '',
    isLoading: false,
    isProcessing: false,
    isWaitingForFeedback: false,
    currentInteraction: null,
    isComplete: false,
    error: null,
    ws: null,
    isComposing: false,
  });

  // 清理 WebSocket 连接
  React.useEffect(() => {
    return () => {
      if (state.ws) {
        state.ws.close();
      }
    };
  }, [state.ws]);

  const addMessage = (message: Message) => {
    console.log('📝 Adding message:', message);
    setState(prev => {
      const newMessages = [...prev.messages, message];
      console.log('📊 State updated, total messages:', newMessages.length, 'Last message type:', message.type);
      return {
        ...prev,
        messages: newMessages,
      };
    });
  };

  const handleVideoUpload = async () => {
    if (!state.selectedFile) return;

    setState(prev => ({ ...prev, isLoading: true, error: null }));

    try {
      // 上传视频并获取 thread_id
      console.log('Uploading video:', state.selectedFile.name);
      const threadId = await uploadVideo(state.selectedFile, state.description);
      
      console.log('Upload successful, thread_id:', threadId);
      
      setState(prev => ({
        ...prev,
        threadId,
        isLoading: false,
      }));

      // 添加用户消息
      addMessage({
        type: 'user',
        content: `📹 已上传视频：${state.selectedFile.name}${state.description ? '\n📖 故事背景：' + state.description : ''}`,
        timestamp: Date.now(),
      });

      // 开启 WebSocket 连接，并立即显示"处理中"
      initiateWebSocketConnection(threadId);
      setState(prev => ({ ...prev, isLoading: true, isProcessing: true }));
    } catch (err) {
      const errorMsg = err instanceof Error ? err.message : '上传失败，请重试';
      console.error('Upload failed:', err);
      
      setState(prev => ({
        ...prev,
        isLoading: false,
        error: errorMsg,
      }));

      addMessage({
        type: 'system',
        content: `❌ ${errorMsg}`,
        timestamp: Date.now(),
      });
    }
  };

  const initiateWebSocketConnection = (threadId: string) => {
    const userPrompt = state.description || '请根据这个视频生成合适的配音脚本';

    const ws = createWebSocketConnection(
      threadId,
      userPrompt,
      (message) => {
        handleWebSocketMessage(message);
      },
      (error) => {
        console.error('WebSocket error:', error);
        setState(prev => ({
          ...prev,
          error: 'WebSocket 连接失败，请检查网络连接',
        }));
        addMessage({
          type: 'system',
          content: '❌ WebSocket 连接失败',
          timestamp: Date.now(),
        });
      },
      () => {
        console.log('WebSocket closed');
        // Show disconnect error notification
        setState(prev => {
          // Only show error if we were actively processing
          if (prev.isLoading || prev.isProcessing) {
            return {
              ...prev,
              error: 'WebSocket connection disconnected',
              isLoading: false,
              isProcessing: false,
              messages: [
                ...prev.messages,
                {
                  type: 'system',
                  content: '⚠️ WebSocket connection disconnected unexpectedly. Please refresh and try again.',
                  timestamp: Date.now(),
                }
              ]
            };
          }
          return prev;
        });
      }
    );

    setState(prev => ({ ...prev, ws, isLoading: true }));
  };

  const handleWebSocketMessage = (message: any) => {
    const { type, content } = message;
    console.log('🔔 Handling WebSocket message:', type, 'Content length:', content?.length || 0);
    console.log('   Content preview:', content?.substring?.(0, 80));

    if (type === 'info') {
      console.log('➡️ Processing INFO message');
      setState(prev => {
        const newMsg: Message = {
          type: 'system',
          content: content,
          timestamp: Date.now(),
        };
        const newMessages = [...prev.messages, newMsg];
        console.log('📊 Added INFO message, total:', newMessages.length);
        return {
          ...prev,
          messages: newMessages,
        };
      });
    } else if (type === 'interaction') {
      console.log('➡️ Processing INTERACTION message');
      setState(prev => {
        const newMsg: Message = {
          type: 'assistant',
          content: content,
          timestamp: Date.now(),
        };
        const newMessages = [...prev.messages, newMsg];
        console.log('📊 Added INTERACTION message, total:', newMessages.length);
        return {
          ...prev,
          messages: newMessages,
          isWaitingForFeedback: true,
          currentInteraction: content,
          isLoading: false,
          isProcessing: false,
        };
      });
    } else if (type === 'complete') {
      console.log('➡️ Processing COMPLETE message');
      setState(prev => {
        const newMsg: Message = {
          type: 'system',
          content: '✅ ' + content,
          timestamp: Date.now(),
        };
        const newMessages = [...prev.messages, newMsg];
        console.log('📊 Added COMPLETE message, total:', newMessages.length);
        return {
          ...prev,
          messages: newMessages,
          isComplete: true,
          isLoading: false,
          isProcessing: false,
          isWaitingForFeedback: false,
        };
      });
      
      // 在setState后下载音频
      setTimeout(() => {
        setState(prev => {
          if (prev.threadId) {
            downloadGeneratedAudio(prev.threadId);
          }
          return prev;
        });
      }, 0);
    } else if (type === 'error') {
      console.log('➡️ Processing ERROR message');
      setState(prev => {
        const newMsg: Message = {
          type: 'system',
          content: `❌ ${content}`,
          timestamp: Date.now(),
        };
        const newMessages = [...prev.messages, newMsg];
        console.log('📊 Added ERROR message, total:', newMessages.length);
        return {
          ...prev,
          messages: newMessages,
          error: content,
          isLoading: false,
          isProcessing: false,
          isWaitingForFeedback: false,
        };
      });
    } else {
      console.warn('⚠️ Unknown message type:', type);
    }
  };

  const handleAcceptScript = () => {
    setState(prev => ({ ...prev, isLoading: true }));
    
    if (state.ws && state.ws.readyState === WebSocket.OPEN) {
      sendWebSocketMessage(state.ws, '');
    }
  };

  const handleModifyScript = (feedback: string) => {
    setState(prev => ({ ...prev, isLoading: true, isWaitingForFeedback: false }));

    addMessage({
      type: 'user',
      content: `✏️ 修改建议：${feedback}`,
      timestamp: Date.now(),
    });

    if (state.ws && state.ws.readyState === WebSocket.OPEN) {
      sendWebSocketMessage(state.ws, feedback);
    }
  };

  const downloadGeneratedAudio = async (threadId: string) => {
    try {
      setState(prev => ({ ...prev, isComposing: true }));
      addMessage({
        type: 'system',
        content: '🎬 正在合成视频和音频...',
        timestamp: Date.now(),
      });

      console.log('📹 Starting video composition, threadId:', threadId);
      console.log('📁 Selected file:', state.selectedFile?.name);

      if (!state.selectedFile) {
        throw new Error('原始视频文件丢失，无法合成');
      }

      const videoBlob = state.selectedFile;
      console.log('🎥 Video blob size:', videoBlob.size);

      const audioBlob = await downloadAudio(threadId);
      console.log('🎵 Audio blob size:', audioBlob.size);

      // 合成视频
      console.log('⚙️ Starting FFmpeg composition...');
      const composedBlob = await composeVideoWithAudio(videoBlob, audioBlob);
      console.log('✅ Composition successful, output size:', composedBlob.size);
      
      const composedUrl = URL.createObjectURL(composedBlob);

      setState(prev => ({
        ...prev,
        composedVideoUrl: composedUrl,
        isComposing: false,
      }));

      addMessage({
        type: 'system',
        content: '✅ 视频合成完成！您可以在下方预览和下载',
        timestamp: Date.now(),
      });
    } catch (err) {
      console.error('❌ Failed to compose video:', err);
      const errorMsg = err instanceof Error ? err.message : String(err);
      setState(prev => ({ ...prev, isComposing: false }));
      addMessage({
        type: 'system',
        content: `⚠️ 视频合成失败: ${errorMsg}`,
        timestamp: Date.now(),
      });
    }
  };

  const downloadFile = (url: string, filename: string) => {
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="app-container">
      <header className="app-header">
        <div className="header-content">
          <h1>🐕 PuppyVoice</h1>
          <p>AI 宠物视频配音生成器</p>
        </div>
      </header>

      <main className="app-main">
        <ChatMessages 
          messages={state.messages}
          isLoading={state.isLoading && !state.isWaitingForFeedback}
        />
      </main>

      <footer className="app-footer">
        {state.isWaitingForFeedback ? (
          <InteractionInput
            onAccept={handleAcceptScript}
            onModify={handleModifyScript}
            isLoading={state.isLoading}
          />
        ) : !state.isComplete ? (
          <VideoUploadInput
            onFileSelect={(file) => setState(prev => ({ ...prev, selectedFile: file }))}
            onDescriptionChange={(desc) => setState(prev => ({ ...prev, description: desc }))}
            onSend={handleVideoUpload}
            selectedFile={state.selectedFile}
            description={state.description}
            isLoading={state.isLoading}
            isProcessing={state.isProcessing}
          />
        ) : (
          <div className="completion-footer">
            <div className="completion-content">
              <p>✨ 任务完成！您的配音已准备好</p>
              {state.isComposing && (
                <div className="composing-status">
                  <div className="loading-spinner"></div>
                  <p>🎬 正在合成视频...</p>
                </div>
              )}
              {state.composedVideoUrl && !state.isComposing && (
                <div className="video-preview">
                  <video width="100%" height="auto" controls style={{ borderRadius: '12px', marginBottom: '16px' }}>
                    <source src={state.composedVideoUrl} type="video/mp4" />
                    您的浏览器不支持视频播放
                  </video>
                  <div className="download-buttons">
                    <button
                      className="download-btn"
                      onClick={() => downloadFile(state.composedVideoUrl!, 'puppyvoice_video.mp4')}
                    >
                      📥 下载合成视频 (MP4)
                    </button>
                    {state.audioUrl && (
                      <button
                        className="download-btn secondary"
                        onClick={() => downloadFile(state.audioUrl!, 'puppyvoice_audio.mp3')}
                      >
                        🎵 下载音频 (MP3)
                      </button>
                    )}
                    <button
                      className="download-btn secondary"
                      onClick={() => {
                        setState(prev => ({
                          ...prev,
                          selectedFile: null,
                          description: '',
                          threadId: null,
                          messages: [],
                          isComplete: false,
                          audioUrl: undefined,
                          composedVideoUrl: undefined,
                        }));
                      }}
                    >
                      🔄 新建任务
                    </button>
                  </div>
                </div>
              )}
              {state.audioUrl && !state.composedVideoUrl && !state.isComposing && (
                <div className="download-buttons">
                  <button
                    className="download-btn"
                    onClick={() => downloadFile(state.audioUrl!, 'puppyvoice_audio.mp3')}
                  >
                    📥 下载音频 (MP3)
                  </button>
                  <button
                    className="download-btn secondary"
                    onClick={() => {
                      setState(prev => ({
                        ...prev,
                        selectedFile: null,
                        description: '',
                        threadId: null,
                        messages: [],
                        isComplete: false,
                        audioUrl: undefined,
                      }));
                    }}
                  >
                    🔄 新建任务
                  </button>
                </div>
              )}
            </div>
          </div>
        )}
      </footer>

      {state.error && (
        <div className="error-toast">
          <span>{state.error}</span>
          <button onClick={() => setState(prev => ({ ...prev, error: null }))}>×</button>
        </div>
      )}
    </div>
  );
};

export default App;
