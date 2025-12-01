import React from 'react';
import '../styles/input.css';

interface VideoUploadInputProps {
  onFileSelect: (file: File | null) => void;
  onDescriptionChange: (description: string) => void;
  onSend: () => void;
  selectedFile: File | null;
  description: string;
  isLoading: boolean;
  isProcessing?: boolean;
}

export const VideoUploadInput: React.FC<VideoUploadInputProps> = ({
  onFileSelect,
  onDescriptionChange,
  onSend,
  selectedFile,
  description,
  isLoading,
  isProcessing = false,
}) => {
  const fileInputRef = React.useRef<HTMLInputElement>(null);
  const [error, setError] = React.useState<string>('');

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    setError('');

    if (file) {
      // 检查文件类型
      if (file.type !== 'video/mp4') {
        setError('只支持 MP4 格式的视频');
        onFileSelect(null);
        return;
      }

      // 检查文件大小（50MB）
      const maxSize = 50 * 1024 * 1024;
      if (file.size > maxSize) {
        setError('视频文件大小不能超过 50MB');
        onFileSelect(null);
        return;
      }

      onFileSelect(file);
    }
  };

  const handleSend = () => {
    if (!selectedFile) {
      setError('请选择视频文件');
      return;
    }
    onSend();
  };

  return (
    <div className="input-area">
      <div className="input-info">
        <div className="input-info-row">
          <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
            <div className="file-input-wrapper">
              <input
                ref={fileInputRef}
                type="file"
                accept=".mp4"
                onChange={handleFileChange}
                disabled={isLoading}
              />
              <label
                className="file-input-label"
                onClick={() => !isLoading && fileInputRef.current?.click()}
              >
                📁 视频
              </label>
            </div>

            {selectedFile && (
              <div className="file-name" title={selectedFile.name}>
                ✓ {selectedFile.name}
              </div>
            )}
          </div>

          <button
            className="send-button"
            onClick={handleSend}
            disabled={isLoading || !selectedFile}
          >
            {isLoading ? (
              <>
                <span className="loading-indicator">
                  <span></span>
                  <span></span>
                  <span></span>
                </span>
                {isProcessing ? '处理中...' : '上传中...'}
              </>
            ) : (
              '✨ 发送'
            )}
          </button>
        </div>

        {error && <div className="file-size-warning">⚠️ {error}</div>}

        <div className="textarea-wrapper">
          <textarea
            placeholder="输入故事描述（可选）..."
            value={description}
            onChange={(e) => onDescriptionChange(e.target.value)}
            disabled={isLoading}
          />
        </div>
      </div>
    </div>
  );
};

export default VideoUploadInput;
