import { FlaskConical, User } from "lucide-react";

export default function ChatMessage({ role, content }) {
  const isUser = role === "user";
  return (
    <div className={`chat-message ${isUser ? "user" : "ai"}`}>
      <div className={`chat-avatar ${isUser ? "user" : "ai"}`}>
        {isUser ? <User size={16} /> : <FlaskConical size={16} />}
      </div>
      <div className={`chat-bubble ${isUser ? "user" : "ai"}`}>{content}</div>
    </div>
  );
}
