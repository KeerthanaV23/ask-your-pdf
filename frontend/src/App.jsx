import { useEffect, useRef, useState } from "react";

const IDEAS = ["What is this document about?", "What are the key skills?", "Which projects are mentioned?"];

export default function App() {
  const [token, setToken] = useState("");
  const [user, setUser] = useState("");
  const [chat, setChat] = useState([]);
  const [docs, setDocs] = useState([]);
  const [question, setQuestion] = useState("");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState("");
  const end = useRef(null);

  useEffect(() => { end.current?.scrollIntoView({ behavior: "smooth" }); }, [chat, busy]);

  function logout(message = "") {
    setToken(""); setChat([]); setDocs([]); setNotice(message);
  }

  async function api(url, body) {
    const headers = token ? { Authorization: `Bearer ${token}` } : {};
    const res = await fetch(url, { method: "POST", headers, body });
    const data = await res.json().catch(() => ({}));
    if (res.status === 401 && token) logout("Session expired. Please log in again.");
    if (!res.ok) throw new Error(data.error || data.detail || `Error ${res.status}`);
    return data;
  }

  async function auth(e) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    const signup = e.nativeEvent.submitter?.name === "signup";
    setBusy("auth"); setNotice("");
    try {
      const data = await api(signup ? "/api/register/" : "/api/token/", form);
      if (signup) setNotice("Account created. Now log in.");
      else { setUser(form.get("username")); setToken(data.access); }
    } catch (err) { setNotice(err.message); }
    setBusy("");
  }

  async function upload(file) {
    if (!file || busy) return;
    const form = new FormData();
    form.append("file", file);
    setBusy("upload"); setNotice("");
    try {
      const data = await api("/api/documents/", form);
      setDocs((d) => [...d, { name: file.name, pages: data.pages }]);
    } catch (err) { setNotice(err.message); }
    setBusy("");
  }

  async function ask(text) {
    const q = text.trim();
    if (!q || busy) return;
    const form = new FormData();
    form.append("question", q);
    setQuestion(""); setNotice(""); setBusy("ask");
    setChat((c) => [...c, { from: "me", text: q }]);
        try {
      const data = await api("/api/ask/", form);
      const cited = [...new Set([...data.answer.matchAll(/page (\d+)/gi)].map((m) => Number(m[1])))];
      const clean = data.answer.replace(/\s*\[page[^\]]*\]/gi, "").replace(/\*\*/g, "");
      setChat((c) => [...c, { from: "ai", text: clean, pages: cited }]);
    } catch (err) {
      setChat((c) => [...c, { from: "ai", text: err.message, error: true }]);
    }
    setBusy("");
  }

  if (!token) return (
    <main className="auth">
      <div className="card">
        <div className="logo">✦</div>
        <h1>Ask your PDF</h1>
        <p className="muted">Upload a document. Get answers with page citations.</p>
        <form onSubmit={auth}>
          <input name="username" placeholder="Username" required />
          <input name="password" type="password" placeholder="Password" required />
          <button className="primary" disabled={!!busy}>Log in</button>
          <button className="ghost" name="signup" disabled={!!busy}>Create account</button>
        </form>
        {notice && <p className="notice">{notice}</p>}
      </div>
    </main>
  );

  return (
    <div className="app">
      <aside>
        <h2>✦ Ask your PDF</h2>
        <label className="drop"
          onDragOver={(e) => e.preventDefault()}
          onDrop={(e) => { e.preventDefault(); upload(e.dataTransfer.files[0]); }}>
          <input type="file" accept=".pdf" hidden
            onChange={(e) => { upload(e.target.files[0]); e.target.value = ""; }} />
          <strong>{busy === "upload" ? "Reading your PDF..." : "⬆ Upload PDF"}</strong>
          <span>Click or drag a file here</span>
        </label>
        {docs.map((d, i) => (
          <div className="doc" key={i}>📄 <span>{d.name}</span><small>{d.pages}p</small></div>
        ))}
        {notice && <p className="notice">{notice}</p>}
        <div className="user"><span>👤 {user}</span><button className="ghost" onClick={() => logout()}>Log out</button></div>
      </aside>

      <section>
        <div className="messages">
          {chat.length === 0 && (
            <div className="empty">
              <h1>Hi {user} 👋</h1>
              <p className="muted">Upload a PDF, then ask anything about it.</p>
              <div className="ideas">
                {IDEAS.map((t) => <button key={t} onClick={() => ask(t)}>{t}</button>)}
              </div>
            </div>
          )}
          {chat.map((m, i) => (
            <div key={i} className={`bubble ${m.from} ${m.error ? "error" : ""}`}>
              {m.text}
              {m.pages?.length > 0 && (
                <div className="chips">{m.pages.map((p) => <span key={p}>Page {p}</span>)}</div>
              )}
            </div>
          ))}
          {busy === "ask" && <div className="bubble ai typing"><i /><i /><i /></div>}
          <div ref={end} />
        </div>
        <form className="composer" onSubmit={(e) => { e.preventDefault(); ask(question); }}>
          <input value={question} onChange={(e) => setQuestion(e.target.value)} placeholder="Ask a question about your document..." />
          <button className="primary" disabled={!!busy || !question.trim()}>Send ➤</button>
        </form>
      </section>
    </div>
  );
}