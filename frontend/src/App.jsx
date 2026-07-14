import { useEffect } from "react";
import { Activity, BrainCircuit, ClipboardList, MessageSquareText } from "lucide-react";
import { useDispatch, useSelector } from "react-redux";

import ChatLogger from "./components/ChatLogger.jsx";
import HcpPanel from "./components/HcpPanel.jsx";
import InteractionForm from "./components/InteractionForm.jsx";
import ToolDemoPanel from "./components/ToolDemoPanel.jsx";
import { fetchHcps, fetchInteractions } from "./store/crmSlice.js";

export default function App() {
  const dispatch = useDispatch();
  const { lastTool, status } = useSelector((state) => state.crm);

  useEffect(() => {
    dispatch(fetchHcps());
    dispatch(fetchInteractions());
  }, [dispatch]);

  return (
    <main className="app-shell">
      <header className="topbar">
        <div>
          <p className="eyebrow">AI-first CRM • HCP module</p>
          <h1>Log Interaction</h1>
        </div>
        <div className="status-strip">
          <span><BrainCircuit size={16} /> LangGraph active</span>
          <span><Activity size={16} /> {status}</span>
          <span><ClipboardList size={16} /> {lastTool}</span>
        </div>
      </header>

      <section className="workspace-grid">
        <HcpPanel />
        <section className="logging-surface">
          <div className="section-heading">
            <ClipboardList size={20} />
            <h2>Structured Form</h2>
          </div>
          <InteractionForm />
        </section>
        <section className="chat-surface">
          <div className="section-heading">
            <MessageSquareText size={20} />
            <h2>Conversational Log</h2>
          </div>
          <ChatLogger />
        </section>
      </section>

      <ToolDemoPanel />
    </main>
  );
}
