import React from 'react';
import type { Message } from '../types';
import '../styles/messages.css';

interface ChatMessagesProps {
  messages: Message[];
  isLoading: boolean;
}

export const ChatMessages: React.FC<ChatMessagesProps> = ({ messages, isLoading }) => {
  const messagesEndRef = React.useRef<HTMLDivElement>(null);

  React.useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  return (
    <div className="message-container">
      {messages.length === 0 && (
        <div className="message system">
          <div className="message-bubble">
            👋 欢迎使用 PuppyVoice！请上传您的宠物视频开始创作
          </div>
        </div>
      )}

      {messages.map((message, index) => (
        <div key={index} className={`message ${message.type}`}>
          <div className="message-bubble">
            {message.content}
          </div>
        </div>
      ))}

      {isLoading && (
        <div className="message assistant">
          <div className="message-bubble">
            <div className="loading-indicator">
              <span></span>
              <span></span>
              <span></span>
            </div>
          </div>
        </div>
      )}

      <div ref={messagesEndRef} />
    </div>
  );
};

export default ChatMessages;
