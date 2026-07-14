import { useState } from "react";
import { Save } from "lucide-react";
import { useDispatch, useSelector } from "react-redux";

import { fetchInteractions, logInteraction } from "../store/crmSlice.js";

const today = new Date().toISOString().slice(0, 10);

export default function InteractionForm() {
  const dispatch = useDispatch();
  const activeHcpId = useSelector((state) => state.crm.activeHcpId);
  const [form, setForm] = useState({
    channel: "In-person",
    interaction_date: today,
    product: "CardioMet XR",
    objective: "Discuss evidence and identify objections",
    discussion: "",
    samples: "",
    next_step: ""
  });

  function updateField(event) {
    setForm({ ...form, [event.target.name]: event.target.value });
  }

  async function submit(event) {
    event.preventDefault();
    await dispatch(logInteraction({ ...form, hcp_id: activeHcpId }));
    dispatch(fetchInteractions());
    setForm({ ...form, discussion: "", samples: "", next_step: "" });
  }

  return (
    <form className="interaction-form" onSubmit={submit}>
      <div className="form-row">
        <label>
          <span>Channel</span>
          <select name="channel" value={form.channel} onChange={updateField}>
            <option>In-person</option>
            <option>Phone</option>
            <option>Email</option>
            <option>Conference</option>
            <option>Virtual</option>
          </select>
        </label>
        <label>
          <span>Date</span>
          <input type="date" name="interaction_date" value={form.interaction_date} onChange={updateField} />
        </label>
      </div>
      <label>
        <span>Product</span>
        <input name="product" value={form.product} onChange={updateField} />
      </label>
      <label>
        <span>Objective</span>
        <input name="objective" value={form.objective} onChange={updateField} />
      </label>
      <label>
        <span>Discussion notes</span>
        <textarea
          name="discussion"
          value={form.discussion}
          onChange={updateField}
          required
          placeholder="Capture clinical questions, objections, sentiment, samples, and next steps..."
        />
      </label>
      <div className="form-row">
        <label>
          <span>Samples/materials</span>
          <input name="samples" value={form.samples} onChange={updateField} />
        </label>
        <label>
          <span>Next step</span>
          <input name="next_step" value={form.next_step} onChange={updateField} />
        </label>
      </div>
      <button className="primary-button" type="submit">
        <Save size={18} /> Save Interaction
      </button>
    </form>
  );
}
