import ComplaintForm from "./components/ComplaintForm";
import AIVOACopilot from "./components/copilot/AIVOACopilot";
import "./styles.css";

export default function App() {
  return (
    <div className="app-shell">
      <ComplaintForm />
      <AIVOACopilot />
    </div>
  );
}
