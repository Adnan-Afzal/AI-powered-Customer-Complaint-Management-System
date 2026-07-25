import { FlaskConical } from "lucide-react";

export default function TypingIndicator() {
  return (
    <div className="chat-message ai">
      <div className="chat-avatar ai">
        <FlaskConical size={16} />
      </div>
      <div className="typing-indicator">
        <span className="typing-dot" />
        <span className="typing-dot" />
        <span className="typing-dot" />
      </div>
    </div>
  );
}
