import { BrainCircuit, CalendarClock, FileSearch, Pencil, UserRoundSearch, WandSparkles } from "lucide-react";
import { useDispatch, useSelector } from "react-redux";

import { addUserMessage, runAgent } from "../store/crmSlice.js";

const demos = [
  { label: "Log", icon: WandSparkles, prompt: "Log visit product: CardioMet XR. HCP was interested and requested guideline data plus samples." },
  { label: "Edit", icon: Pencil, prompt: "Edit interaction 1. Add that the HCP raised an access concern and requested patient affordability material." },
  { label: "Profile", icon: UserRoundSearch, prompt: "Show HCP profile and key relationship context." },
  { label: "Next Best", icon: BrainCircuit, prompt: "Recommend next best action for this HCP." },
  { label: "Content", icon: FileSearch, prompt: "Find guideline and safety content for endocrinology objections." },
  { label: "Follow-up", icon: CalendarClock, prompt: "Schedule follow up to share safety evidence and affordability material." }
];

export default function ToolDemoPanel() {
  const dispatch = useDispatch();
  const activeHcpId = useSelector((state) => state.crm.activeHcpId);

  async function runDemo(prompt) {
    dispatch(addUserMessage(prompt));
    dispatch(runAgent({ message: prompt, active_hcp_id: activeHcpId }));
  }

  return (
    <section className="tool-demo">
      <div className="section-heading">
        <BrainCircuit size={20} />
        <h2>LangGraph Tool Demo</h2>
      </div>
      <div className="tool-grid">
        {demos.map((demo) => {
          const Icon = demo.icon;
          return (
            <button key={demo.label} onClick={() => runDemo(demo.prompt)} title={demo.prompt}>
              <Icon size={18} />
              <span>{demo.label}</span>
            </button>
          );
        })}
      </div>
    </section>
  );
}
