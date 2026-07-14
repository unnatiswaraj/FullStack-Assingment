import { Building2, MapPin, Stethoscope } from "lucide-react";
import { useDispatch, useSelector } from "react-redux";

import { setActiveHcp } from "../store/crmSlice.js";

export default function HcpPanel() {
  const dispatch = useDispatch();
  const { hcps, activeHcpId } = useSelector((state) => state.crm);
  const active = hcps.find((hcp) => hcp.id === activeHcpId) || hcps[0];

  return (
    <aside className="hcp-panel">
      <label className="field-label" htmlFor="hcp-select">HCP</label>
      <select id="hcp-select" value={activeHcpId} onChange={(event) => dispatch(setActiveHcp(event.target.value))}>
        {hcps.map((hcp) => (
          <option key={hcp.id} value={hcp.id}>{hcp.name}</option>
        ))}
      </select>

      {active && (
        <div className="hcp-profile">
          <h2>{active.name}</h2>
          <p><Stethoscope size={16} /> {active.specialty}</p>
          <p><Building2 size={16} /> {active.institution}</p>
          <p><MapPin size={16} /> {active.territory}</p>
          <div className="insight-box">
            <span>AI context</span>
            <strong>{active.prescribing_interest}</strong>
          </div>
        </div>
      )}
    </aside>
  );
}
