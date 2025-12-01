import React from 'react';
import '../styles/input.css';

interface InteractionInputProps {
  onAccept: () => void;
  onModify: (feedback: string) => void;
  isLoading: boolean;
}

export const InteractionInput: React.FC<InteractionInputProps> = ({
  onAccept,
  onModify,
  isLoading,
}) => {
  const [isModifying, setIsModifying] = React.useState(false);
  const [feedback, setFeedback] = React.useState('');

  const handleModifySubmit = () => {
    if (feedback.trim()) {
      onModify(feedback);
      setFeedback('');
      setIsModifying(false);
    }
  };

  if (isModifying) {
    return (
      <div className="input-area">
        <div className="modify-form">
          <textarea
            placeholder="请描述您想要的修改..."
            value={feedback}
            onChange={(e) => setFeedback(e.target.value)}
            disabled={isLoading}
          />
          <button
            onClick={handleModifySubmit}
            disabled={isLoading || !feedback.trim()}
          >
            {isLoading ? '处理中...' : '提交'}
          </button>
          <button
            onClick={() => {
              setIsModifying(false);
              setFeedback('');
            }}
            disabled={isLoading}
            style={{
              background: 'transparent',
              color: '#667eea',
              border: '2px solid #667eea',
            }}
          >
            取消
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="input-area">
      <div className="button-group">
        <button
          className="choice-button accept"
          onClick={onAccept}
          disabled={isLoading}
        >
          ✓ 接受生成的脚本
        </button>
        <button
          className="choice-button modify"
          onClick={() => setIsModifying(true)}
          disabled={isLoading}
        >
          ✏️ 添加修改
        </button>
      </div>
    </div>
  );
};

export default InteractionInput;
