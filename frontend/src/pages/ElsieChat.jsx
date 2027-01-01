import { useState, useRef, useEffect } from "react";
import client from "../api/client";

const SOURCE_LABEL = {
  FACT: { text: "Fact", color: "text-sage" },
  USER_RECORD: { text: "From your records", color: "text-lantern" },
  EXTERNAL_INTERPRETATION: { text: "External take", color: "text-rose" },
  ELSIE_SYNTHESIS: { text: "Elsie's synthesis", color: "text-muted" },
};

const STARTERS = [
  "What am I watching?",
  "Recommend something short",
  "What is my favorite genre?",
  "What can you do?",
];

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

  const send = async (text) => {
    if (!text.trim() || sending) return;
    const userMsg = { role: "user", content: text };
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
    <div className="cinematic-page mx-auto flex h-[calc(100vh-8rem)] max-w-3xl flex-col">
      <header className="mb-5">
        <p className="hero-kicker mb-2">YOUR ANIME COMPANION</p>
        <h1 className="page-heading text-[#eee6d7]">Elsie</h1>
        <p className="mt-2 text-sm text-muted">Ask about your history, notes, or next watch.</p>
      </header>

      <div className="elsie-panel mb-3 flex-1 space-y-5 overflow-y-auto p-4 sm:p-6">
        {messages.map((m, i) => (
          <div key={i} className={m.role === "user" ? "flex flex-col items-end" : "flex flex-col items-start"}>
            <div
              className={`max-w-[88%] whitespace-pre-line rounded-2xl px-4 py-3 text-sm leading-relaxed sm:max-w-[75%] ${
                m.role === "user" ? "rounded-br-md bg-jade text-paper" : "rounded-bl-md bg-white/[0.07]"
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
        {messages.length === 1 && (
          <div className="flex flex-wrap gap-2">
            {STARTERS.map((text) => (
              <button
                key={text}
                type="button"
                onClick={() => send(text)}
                className="rounded-full border border-[#b95b43]/60 px-3.5 py-2 text-xs text-paper transition hover:bg-[#b95b43]/20"
              >
                {text}
              </button>
            ))}
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <form onSubmit={(e) => { e.preventDefault(); send(input); }} className="flex gap-2">
        <input
          aria-label="Message Elsie"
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
