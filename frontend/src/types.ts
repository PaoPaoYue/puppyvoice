export enum InstructionType {
  INFO = 'info',
  INTERACTION = 'interaction',
  COMPLETE = 'complete',
  ERROR = 'error',
}

export interface WebSocketMessage {
  type: InstructionType;
  content: string;
}

export interface UploadResponse {
  thread_id: string;
}

export interface Message {
  type: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: number;
}

export interface ChatState {
  threadId: string | null;
  messages: Message[];
  isLoading: boolean;
  isWaitingForFeedback: boolean;
  currentInteraction: string | null;
  isComplete: boolean;
  error: string | null;
}
