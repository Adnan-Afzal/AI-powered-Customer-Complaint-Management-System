import { useRef, useState } from "react";
import { Paperclip, Send } from "lucide-react";

export default function ChatInput({ onSend, disabled }) {
  const [value, setValue] = useState("");
  const fileInputRef = useRef(null);

  const handleSend = () => {
    const trimmed = value.trim();
    if (!trimmed || disabled) return;
    onSend(trimmed);
    setValue("");
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleFileChange = (e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = () => {
      const text = String(reader.result || "").trim();
      if (text) onSend(text, { sourceLabel: file.name });
    };
    reader.readAsText(file);
    e.target.value = ""; // allow re-selecting the same file later
  };

  return (
    <div className="copilot-input-bar">
      <div className="copilot-input-row">
        <button
          type="button"
          className="copilot-icon-btn"
          title="Attach a complaint file (.txt)"
          onClick={() => fileInputRef.current?.click()}
          disabled={disabled}
        >
          <Paperclip size={17} />
        </button>
        <input
          type="file"
          accept=".txt,.eml,.md"
          ref={fileInputRef}
          onChange={handleFileChange}
          style={{ display: "none" }}
        />
        <input
          type="text"
          placeholder="Type a message or paste a complaint..."
          value={value}
          onChange={(e) => setValue(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={disabled}
        />
        <button
          type="button"
          className="copilot-send-btn"
          onClick={handleSend}
          disabled={disabled || !value.trim()}
          title="Send"
        >
          <Send size={15} />
        </button>
      </div>
    </div>
  );
}
