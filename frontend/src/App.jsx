import ComplaintForm from "./components/ComplaintForm";
import QACopilot from "./components/copilot/QACopilot";
import "./styles.css";

export default function App() {
  return (
    <div className="app-shell">
      <ComplaintForm />
      <QACopilot />
    </div>
  );
}
