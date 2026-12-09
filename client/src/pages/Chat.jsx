import { useState } from "react";
import Layout from "../components/layout/Layout";
import { Notice, PageTitle } from "../components/WorkUI";
import { sendChat } from "../api/analysis";
import { apiErrorMessage } from "../api/client";

const limit = 4000;
const suggestions = ["Explain my latest ride estimate", "How should I review a payout difference?"];

export default function Chat() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(event) {
    event.preventDefault();
    const content = input.trim();
    if (!content || busy) return;
    setBusy(true); setError("");
    const next = [...messages, { role: "user", content }];
    try {
      const request = next.slice(-11).map((message) => ({ ...message, content: Array.from(message.content).slice(0, limit).join("") }));
      const { data } = await sendChat(request);
      setMessages([...next, { role: "assistant", content: data.response }]);
      setInput("");
    } catch (failure) { setError(apiErrorMessage(failure)); }
    finally { setBusy(false); }
  }

  return <Layout>
    <PageTitle title="AI assistant" description="Ask about your recent ride estimates and payment-review options."
      action={<button className="action secondary" disabled={busy || !messages.length} onClick={() => { setMessages([]); setError(""); }}>Clear conversation</button>} />
    <section className="panel conversation" aria-live="polite">
      {messages.length ? messages.map((message, index) => <article key={index} className={`message ${message.role}`}>
        <strong>{message.role === "assistant" ? "VeroPay" : "You"}</strong><p>{message.content}</p>
      </article>) : <div><h2>Start a conversation</h2><div className="action-row">{suggestions.map((item) =>
        <button key={item} type="button" className="action secondary" disabled={busy} onClick={() => setInput(item)}>{item}</button>)}</div></div>}
    </section>
    <Notice error>{error}</Notice>
    <form className="panel composer" onSubmit={submit}>
      <label>Your message<textarea value={input} onChange={(event) => setInput(event.target.value)} maxLength={limit} rows={3} disabled={busy} /></label>
      <div className="action-row"><button className="action" disabled={busy || !input.trim()}>{busy ? "Sending…" : "Send message"}</button></div>
      <p>Sending shares this conversation and recent ride estimates with Gemini when chat is configured. Avoid including personal identifiers.</p>
    </form>
  </Layout>;
}
