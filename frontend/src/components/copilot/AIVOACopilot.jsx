import { useEffect, useRef } from "react";
import { useDispatch, useSelector } from "react-redux";
import { FlaskConical } from "lucide-react";

import { addAiMessage, addUserMessage, setProcessing } from "../../store/chatSlice";
import { runExtraction } from "../../store/complaintSlice";
import ChatInput from "./ChatInput";
import ChatMessage from "./ChatMessage";
import TypingIndicator from "./TypingIndicator";

function buildSummaryMessage(fields, warnings) {
  const lines = ["Here's what I pulled from that complaint:"];
  if (fields.productName) lines.push(`- Product: ${fields.productName}`);
  if (fields.batchLotNumber) lines.push(`- Batch/Lot: ${fields.batchLotNumber}`);
  if (fields.originatingSiteBlock) lines.push(`- Site block: ${fields.originatingSiteBlock}`);
  if (fields.riskLevel) lines.push(`- Preliminary risk: ${fields.riskLevel}`);

  lines.push("");
  lines.push("I've filled in the form on the left - please review it and edit anything before submitting.");

  if (warnings && warnings.length > 0) {
    lines.push("");
    lines.push(`Heads up: ${warnings.join(" ")}`);
  }

  return lines.join("\n");
}

export default function AIVOACopilot() {
  const dispatch = useDispatch();
  const { messages, isProcessing } = useSelector((state) => state.chat);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isProcessing]);

  const handleSend = async (text, meta = {}) => {
    dispatch(addUserMessage(meta.sourceLabel ? `[Uploaded: ${meta.sourceLabel}]\n\n${text}` : text));
    dispatch(setProcessing(true));

    try {
      const result = await dispatch(runExtraction(text)).unwrap();
      dispatch(addAiMessage(buildSummaryMessage(result.fields, result.warnings)));
    } catch (err) {
      dispatch(
        addAiMessage(
          `I ran into a problem processing that: ${err}. Please check that the backend is running and GROQ_API_KEY is set, then try again.`
        )
      );
    } finally {
      dispatch(setProcessing(false));
    }
  };

  return (
    <aside className="copilot-panel">
      <div className="copilot-header">
        <h2 className="copilot-title">
          <FlaskConical size={18} /> AIVOA Copilot
        </h2>
        <p className="copilot-subtitle">Drop complaint files or paste text below.</p>
      </div>

      <div className="copilot-messages">
        {messages.map((m) => (
          <ChatMessage key={m.id} role={m.role} content={m.content} />
        ))}
        {isProcessing && <TypingIndicator />}
        <div ref={messagesEndRef} />
      </div>

      <ChatInput onSend={handleSend} disabled={isProcessing} />
      <div className="copilot-footer">Powered by LangGraph</div>
    </aside>
  );
}
