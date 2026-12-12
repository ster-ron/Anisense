import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import client from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function Dashboard() {
  const { user } = useAuth();
  const [watching, setWatching] = useState([]);
  const [recs, setRecs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      client.get("/library?status=watching"),
      client.get("/recommendations?limit=4"),
    ])
      .then(([lib, rec]) => {
        setWatching(lib.data);
        setRecs(rec.data);
      })
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="cinematic-page">
      <section className="bastion-hero relative isolate mb-10 overflow-hidden border border-white/10">
        <div className="hero-glow" />
        <div className="relative z-10 grid min-h-[440px] items-center gap-8 px-6 py-10 sm:px-10 lg:grid-cols-[minmax(0,1fr)_230px] lg:px-14">
          <div className="max-w-[760px] text-center lg:text-left">
            <p className="hero-kicker">PERSONAL WATCH DISPATCH · VOL. 3</p>
            <h1 className="hero-title">
              <span>YOUR NEXT</span>
              <strong>CHAPTER</strong>
            </h1>
            <p className="hero-copy">
              Welcome back, {user?.username}. Every episode leaves a trace.
              Continue the stories that shaped your journey.
            </p>
            <div className="mt-7 flex flex-wrap justify-center gap-3 lg:justify-start">
              <Link to="/library" className="hero-primary">CONTINUE WATCHING</Link>
              <Link to="/discover" className="hero-secondary">DISCOVER STORIES</Link>
            </div>
          </div>

          <aside className="hero-status mx-auto w-full max-w-[230px] lg:mx-0">
            <div className="status-row"><span>STATUS</span><b>{watching.length ? "ACTIVE" : "READY"}</b></div>
            <div className="status-row"><span>IN PROGRESS</span><b>{watching.length}</b></div>
            <div className="status-row"><span>PICKS FOUND</span><b>{recs.length}</b></div>
            <div className="status-row"><span>NEXT SORTIE</span><b>NOW</b></div>
          </aside>
        </div>
      </section>

      <section className="mb-10">
        <div className="mb-5 flex items-end justify-between">
          <div>
            <p className="hero-kicker !text-[#bd4f43]">IN PROGRESS</p>
            <h2 className="section-title">Continue watching</h2>
          </div>
          <Link to="/library" className="section-link">VIEW LIBRARY</Link>
        </div>
        {loading ? (
          <div className="grid gap-4 sm:grid-cols-2">
            {[1, 2].map((n) => <div key={n} className="h-40 animate-pulse border border-white/10 bg-white/5"/>)}
          </div>
        ) : watching.length === 0 ? (
          <div className="empty-story">
            <p className="font-display text-2xl">A fresh episode awaits</p>
            <p className="mt-2 text-sm text-white/55">Nothing is in progress yet.</p>
            <Link to="/discover" className="section-link mt-5 inline-block">FIND SOMETHING TO START</Link>
          </div>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2">
            {watching.map((w) => (
              <Link to={`/anime/${w.anime.id}`} key={w.id} className="story-card group">
                <div>
                  <p className="story-index">EP. {w.progress}{w.anime.episodes ? ` / ${w.anime.episodes}` : ""}</p>
                  <p className="story-title">{w.anime.title}</p>
                </div>
                <div>
                  <div className="mb-2 flex justify-between text-[10px] uppercase tracking-[0.16em] text-white/45">
                    <span>Progress</span><span>Continue</span>
                  </div>
                  <div className="h-1 bg-white/10">
                    <div className="h-full bg-[#b95b43]" style={{ width: w.anime.episodes ? `${Math.min(100, (w.progress / w.anime.episodes) * 100)}%` : "10%" }} />
                  </div>
                </div>
              </Link>
            ))}
          </div>
        )}
      </section>

      <section>
        <div className="mb-5 flex items-end justify-between">
          <div>
            <p className="hero-kicker !text-[#bd4f43]">RECOMMENDATION SIGNAL</p>
            <h2 className="section-title">Picked for you</h2>
          </div>
          <Link to="/discover" className="section-link">SEE ALL</Link>
        </div>
        {loading ? (
          <div className="grid gap-3 sm:grid-cols-2">{[1, 2].map(n => <div key={n} className="h-24 animate-pulse border border-white/10 bg-white/5"/>)}</div>
        ) : (
          <div className="grid gap-3 sm:grid-cols-2">
            {recs.map((r) => (
              <Link to={`/anime/${r.anime.id}`} key={r.id} className="recommendation-card">
                <span className="text-[#b95b43]">↗</span>
                <div>
                  <p className="font-display text-lg">{r.anime.title}</p>
                  <p className="mt-1 text-xs text-white/45">{r.reason}</p>
                </div>
              </Link>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
