import { useState, useRef, useEffect } from "react";
import client from "../api/client";

const SOURCE_LABEL = {
  FACT: { text: "Fact", color: "text-jade" },
  USER_RECORD: { text: "From your records", color: "text-lantern" },
  EXTERNAL_INTERPRETATION: { text: "External take", color: "text-rose" },
  ELSIE_SYNTHESIS: { text: "Elsie's synthesis", color: "text-muted" },
};

export default function ElsieChat() {
  const [messages, setMessages] = useState([
    { role: "elsie", content: "Hi, I'm Elsie. Ask me about your watch history, notes, or for a recommendation.", source_type: "ELSIE_SYNTHESIS" },
  ]);
  const [input, setInput] = useState("");
  const [conversationId, setConversationId] = useState(null);
  const [sending, setSending] = useState(false);
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const send = async (e) => {
    e.preventDefault();
    if (!input.trim() || sending) return;
    const userMsg = { role: "user", content: input };
    setMessages((m) => [...m, userMsg]);
    setInput("");
    setSending(true);
    try {
      const { data } = await client.post("/elsie/chat", {
        conversation_id: conversationId,
        message: userMsg.content,
      });
      setConversationId(data.conversation_id);
      setMessages((m) => [...m, { role: "elsie", content: data.reply, source_type: data.source_type }]);
    } catch {
      setMessages((m) => [...m, { role: "elsie", content: "Something went wrong reaching Elsie. Try again.", source_type: "FACT" }]);
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="max-w-2xl flex flex-col h-[calc(100vh-6rem)]">
      <h1 className="font-display text-3xl mb-1">Elsie</h1>
      <p className="text-muted mb-4 text-sm">Your anime companion — every answer is labeled by where it came from.</p>

      <div className="flex-1 overflow-y-auto border border-line rounded-sm p-4 space-y-4 mb-3">
        {messages.map((m, i) => (
          <div key={i} className={m.role === "user" ? "text-right" : ""}>
            <div
              className={`inline-block max-w-[85%] text-left px-4 py-2 rounded-sm whitespace-pre-line ${
                m.role === "user" ? "bg-jade text-paper" : "bg-line/40"
              }`}
            >
              <p className="text-sm">{m.content}</p>
            </div>
            {m.role === "elsie" && SOURCE_LABEL[m.source_type] && (
              <p className={`text-[11px] mt-1 ${SOURCE_LABEL[m.source_type].color}`}>
                {SOURCE_LABEL[m.source_type].text}
              </p>
            )}
          </div>
        ))}
        <div ref={bottomRef} />
      </div>

      <form onSubmit={send} className="flex gap-2">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about your notes, progress, or for a recommendation…"
          className="flex-1 border border-line bg-transparent px-3 py-2 rounded-sm focus:outline-none focus:border-jade"
        />
        <button disabled={sending} className="bg-jade text-paper px-4 rounded-sm text-sm disabled:opacity-50">
          Send
        </button>
      </form>
    </div>
  );
}
