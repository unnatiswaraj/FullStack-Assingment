import { useState } from "react";
import { Send } from "lucide-react";
import { useDispatch, useSelector } from "react-redux";

import { addUserMessage, fetchInteractions, runAgent } from "../store/crmSlice.js";

export default function ChatLogger() {
  const dispatch = useDispatch();
  const { activeHcpId, chat, status } = useSelector((state) => state.crm);
  const [message, setMessage] = useState("");

  async function submit(event) {
    event.preventDefault();
    if (!message.trim()) return;
    const text = message.trim();
    dispatch(addUserMessage(text));
    setMessage("");
    await dispatch(runAgent({ message: text, active_hcp_id: activeHcpId }));
    dispatch(fetchInteractions());
  }

  return (
    <div className="chat-logger">
      <div className="chat-feed">
        {chat.map((item, index) => (
          <div className={`message ${item.role}`} key={`${item.role}-${index}`}>
            <p>{item.text}</p>
            {item.data && <pre>{JSON.stringify(item.data, null, 2)}</pre>}
          </div>
        ))}
      </div>
      <form className="chat-input" onSubmit={submit}>
        <input
          value={message}
          onChange={(event) => setMessage(event.target.value)}
          placeholder="Example: Log visit product: CardioMet XR. Doctor was interested but asked for safety data."
        />
        <button type="submit" title="Send to LangGraph agent" disabled={status === "thinking"}>
          <Send size={18} />
        </button>
      </form>
    </div>
  );
}
