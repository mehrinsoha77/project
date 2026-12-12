"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import type { CSSProperties } from "react";
import type { Day, Discover, Pin } from "@/lib/discover-data";

/* The booth screens. DESIGN_SPEC 2.4 (/discover/1: monsoon frame, then the 56%), 2.5 (/discover/2: the replay, then
   all test days) and Part 4 (timings, keys, idle reset). Every number shown comes from props `d`
   (public/data/discover.json, written by scripts/gen_discover.py from src/claims.py); none is typed here. */

const LAST = { 1: 1, 2: 2 } as const;
const IDLE_MS = 90_000;
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

const at = (x: number, y: number, w?: number, h?: number): CSSProperties => ({ left: x, top: y, width: w, height: h });
const fmtDay = (iso: string) => {
  const [y, m, dd] = iso.split("-").map(Number);
  return `${dd} ${MONTHS[m - 1]} ${y}`;
};

export function Stage({ screen, d }: { screen: 1 | 2; d: Discover }) {
  const [step, setStep] = useState(0);
  const [anim, setAnim] = useState(false); // true only when a forward key press brought us to this step
  const [blank, setBlank] = useState(false);
  const [fade, setFade] = useState<"" | "fade" | "fade-slow">("");
  const [scale, setScale] = useState(1);
  const idle = useRef<ReturnType<typeof setTimeout>>();
  const reduced = useRef(false);

  // ?s=<step> opens a step's final frame (screenshots, the End key, a reload)
  useEffect(() => {
    reduced.current = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const s = Number(new URLSearchParams(window.location.search).get("s"));
    if (Number.isInteger(s) && s > 0 && s <= LAST[screen]) setStep(s);
    if ("serviceWorker" in navigator) navigator.serviceWorker.register("/discover/sw.js", { scope: "/discover/" }).catch(() => {});
  }, [screen]);

  useEffect(() => {
    const fit = () => setScale(Math.min(window.innerWidth / 1280, window.innerHeight / 720));
    fit();
    window.addEventListener("resize", fit);
    return () => window.removeEventListener("resize", fit);
  }, []);

  useEffect(() => {
    const u = new URL(window.location.href);
    if (step) u.searchParams.set("s", String(step));
    else u.searchParams.delete("s");
    window.history.replaceState(null, "", u.pathname + u.search);
  }, [step]);

  const leave = useCallback((href: string, slow = false) => {
    setFade(slow ? "fade-slow" : "fade");
    setTimeout(() => window.location.assign(href), slow ? 400 : 200);
  }, []);

  const show = useCallback((s: number, animate: boolean) => {
    setAnim(animate && !reduced.current);
    setStep(s);
  }, []);

  const next = useCallback(() => {
    if (step < LAST[screen]) show(step + 1, true);
    else if (screen === 1) leave("/discover/2");
  }, [screen, step, show, leave]);

  const prev = useCallback(() => {
    if (step > 0) show(step - 1, false);
    else if (screen === 2) leave("/discover/1?s=1");
  }, [screen, step, show, leave]);

  const resetIdle = useCallback(() => {
    clearTimeout(idle.current);
    idle.current = setTimeout(() => {
      if (screen === 2) leave("/discover/1", true);
      else if (step !== 0) {
        setFade("fade-slow");
        setTimeout(() => { show(0, false); setFade(""); }, 400);
      }
    }, IDLE_MS);
  }, [screen, step, show, leave]);

  useEffect(() => {
    resetIdle();
    return () => clearTimeout(idle.current);
  }, [resetIdle]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      resetIdle();
      if (blank) { setBlank(false); e.preventDefault(); return; }
      const k = e.key;
      if (k === "ArrowRight" || k === " " || k === "PageDown") { e.preventDefault(); next(); }
      else if (k === "ArrowLeft" || k === "PageUp") { e.preventDefault(); prev(); }
      else if (k === "Home") { e.preventDefault(); if (screen === 1) show(0, false); else leave("/discover/1"); }
      else if (k === "End") { e.preventDefault(); if (screen === 2) show(2, false); else leave("/discover/2?s=2"); }
      else if (k === "b" || k === "B" || k === ".") setBlank(true);
      else if (k === "f" || k === "F") {
        if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
        else document.documentElement.requestFullscreen().catch(() => {});
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [blank, next, prev, show, leave, screen, resetIdle]);

  return (
    <div className="viewport">
      <main
        className={`stage ${fade}`}
        style={{ transform: `translate(-50%, -50%) scale(${scale})` }}
        data-screen={screen}
        data-step={step}
        aria-live="polite"
      >
        {screen === 1 && step === 0 && <Monsoon d={d} />}
        {screen === 1 && step === 1 && <Finding key={`f${anim}`} d={d} anim={anim} />}
        {screen === 2 && step < 2 && <Replay key={`r${step}${anim}`} d={d} step={step} anim={anim} />}
        {screen === 2 && step === 2 && <Days key={`s${anim}`} d={d} anim={anim} />}
        {screen === 1 && step === 0 && (
          <p className="abs fs-micro slate" style={{ ...at(1048, 688, 200), textAlign: "right" }} aria-hidden>→ next</p>
        )}
      </main>
      {blank && <div className="blank" data-blank />}
    </div>
  );
}

/* ---------------------------------------------------------------- /discover/1 step 0 */
function Monsoon({ d }: { d: Discover }) {
  const m = d.monsoon;
  return (
    <>
      <h1 className="abs fs-display" style={at(32, 40, 344)}>{m.headline}</h1>
      <p className="abs fs-h1r" style={at(32, 176, 344)}>{m.body}</p>
      <p className="abs fs-micro slate" style={at(32, 356, 344)}>{m.source}</p>
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img className="abs" src={m.optical.url} alt={m.optical.label} style={{ ...at(408, 80, 404, 560), objectFit: "contain" }} />
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img className="abs" src={m.radar.url} alt={m.radar.label} style={{ ...at(844, 80, 404, 560), objectFit: "contain" }} />
      <p className="abs fs-small" style={{ ...at(408, 648, 404), fontWeight: 700, textAlign: "center" }}>{m.optical.label}</p>
      <p className="abs fs-small" style={{ ...at(844, 648, 404), fontWeight: 700, textAlign: "center" }}>{m.radar.label}</p>
    </>
  );
}

/* ---------------------------------------------------------------- /discover/1 step 1 (4.2) */
function Finding({ d, anim }: { d: Discover; anim: boolean }) {
  const f = d.finding;
  const later = (ms: number, dur: number, name = "rise"): CSSProperties =>
    anim ? { animation: `${name} ${dur}ms ease-out ${ms}ms both` } : {};
  return (
    <>
      <h1 className="abs fs-display" style={at(32, 40, 1216)} data-testid="finding-headline">{f.headline}</h1>
      <svg
        className="abs" style={{ ...at(32, 176, 472, 472), ...(anim ? { animation: "appear 300ms ease-out both" } : {}) }}
        viewBox="0 0 472 472" role="img" aria-label={`${f.back_squares} of 100 squares came back`}
      >
        {Array.from({ length: 100 }, (_, i) => {
          const back = i < f.back_squares;
          const st: CSSProperties = back && anim ? { animation: `unfill 200ms linear ${600 + 15 * i}ms both` } : {};
          return (
            <rect
              key={i} x={(i % 10) * 48 + 1} y={Math.floor(i / 10) * 48 + 1} width={38} height={38}
              fill={back ? "var(--paper)" : "var(--river-deep)"} stroke="var(--river-deep)" strokeWidth={2}
              style={st} data-back={back ? 1 : 0}
            />
          );
        })}
      </svg>
      <p className="abs fs-hero deep" style={{ ...at(568, 176, 680, 132), ...later(1625, 400) }} data-testid="hero">{f.hero}</p>
      <p className="abs fs-h1" style={{ ...at(568, 324, 680), ...later(1625, 400) }} data-testid="finding-caption">{f.caption}</p>
      <p className="abs fs-h1 slate" style={{ ...at(568, 438, 680), ...later(2025, 300, "appear") }} data-testid="split">{f.split}</p>
      <div className="abs" style={{ ...at(568, 500, 680, 72), ...later(2025, 300, "appear") }}>
        <Legend fill label={f.legend_stayed} />
        <Legend label={f.legend_back} />
      </div>
      <p className="abs fs-small" style={{ ...at(568, 600, 680), ...later(2025, 300, "appear") }} data-testid="cause">{f.cause}</p>
      <p className="abs fs-micro slate" style={at(32, 688, 1000)}>{f.source}</p>
    </>
  );
}

function Legend({ fill = false, label }: { fill?: boolean; label: string }) {
  return (
    <div className="fs-small" style={{ display: "flex", alignItems: "center", gap: 12, height: 36 }}>
      <svg width={24} height={24} aria-hidden>
        <rect x={1} y={1} width={22} height={22} fill={fill ? "var(--river-deep)" : "var(--paper)"} stroke="var(--river-deep)" strokeWidth={2} />
      </svg>
      {label}
    </div>
  );
}

/* ---------------------------------------------------------------- /discover/2 steps 0-1 (4.3) */
function Replay({ d, step, anim }: { d: Discover; step: number; anim: boolean }) {
  const r = d.replay;
  const [tick, setTick] = useState(step === 0 ? 0 : anim ? 0 : r.ticks.length - 1);
  useEffect(() => {
    if (!(anim && step === 1)) return;
    const ts = r.ticks.slice(1).map((_, i) => setTimeout(() => setTick(i + 1), 300 * (i + 1)));
    return () => ts.forEach(clearTimeout);
  }, [anim, step, r.ticks]);
  const done = step === 1;
  const markerX = done ? 512 : 0;
  return (
    <>
      <h1 className="abs fs-display" style={at(32, 32, 1216, 56)}>{r.headline}</h1>
      {[0, 1].map((i) => (
        <div key={i}>
          <p className="abs fs-h1" style={at(32 + 352 * i, 96, 320, 30)}>{r.titles[i]}</p>
          <p className="abs fs-small slate" style={at(32 + 352 * i, 126, 320, 22)}>{r.subtitles[i]}</p>
          <ReachMap d={d} pins={i === 0 ? r.maps.model : r.maps.usual} reveal={done} anim={anim} x={32 + 352 * i} label={r.titles[i]} />
        </div>
      ))}
      {/* timeline */}
      <div className="abs" style={at(736, 160, 512, 56)} aria-hidden>
        <div style={{ position: "absolute", left: 0, top: 24, width: 512, height: 8, background: "var(--river-shallow)", borderRadius: 4 }} />
        <div
          style={{
            position: "absolute", left: -12, top: 16, width: 24, height: 24, borderRadius: 12, background: "var(--river-deep)",
            transform: anim && done ? undefined : `translateX(${markerX}px)`,
            animation: anim && done ? "slide 1200ms ease-in-out both" : undefined,
          }}
        >
          <span className="fs-micro" data-tick style={{ position: "absolute", bottom: 28, whiteSpace: "nowrap", fontWeight: 700,
            ...(tick === 0 ? { left: 0 } : tick === r.ticks.length - 1 ? { right: 0 } : { left: "50%", transform: "translateX(-50%)" }) }}>
            {r.ticks[tick]}
          </span>
        </div>
      </div>
      <p className="abs fs-small" style={at(736, 200, 200)}>{r.ticks[0]}</p>
      <p className="abs fs-small" style={{ ...at(1048, 200, 200), textAlign: "right" }}>{r.ticks[r.ticks.length - 1]}</p>
      <Counter x={736} y={240} label={r.counters[0]} value={r.counter_model} blank={r.counter_blank} done={done} anim={anim} deep testid="counter-model" />
      <Counter x={736} y={420} label={r.counters[1]} value={r.counter_usual} blank={r.counter_blank} done={done} anim={anim} testid="counter-usual" />
      <p className="abs fs-small" style={at(736, 600, 512, 78)} data-testid="replay-caption">{r.caption}</p>
    </>
  );
}

function Counter(p: { x: number; y: number; label: string; value: string; blank: string; done: boolean; anim: boolean; deep?: boolean; testid: string }) {
  const hero = `fs-hero ${p.deep ? "deep" : ""}`;
  return (
    <div className="abs" style={at(p.x, p.y, 512, 164)}>
      <p className="fs-h1" style={{ margin: 0 }}>{p.label}</p>
      <div style={{ position: "relative", height: 120, marginTop: 4 }}>
        {(!p.done || p.anim) && (
          <p className={hero} style={{ position: "absolute", margin: 0, ...(p.done ? { animation: "fadeout 300ms linear 2080ms both" } : {}) }} aria-hidden={p.done}>
            {p.blank}
          </p>
        )}
        {p.done && (
          <p className={hero} style={{ position: "absolute", margin: 0, ...(p.anim ? { animation: "appear 300ms linear 2080ms both" } : {}) }} data-testid={p.testid}>
            {p.value}
          </p>
        )}
      </div>
    </div>
  );
}

function ReachMap({ d, pins, reveal, anim, x, label }: { d: Discover; pins: Pin[]; reveal: boolean; anim: boolean; x: number; label: string }) {
  const m = d.replay.maps;
  let k = 0;
  const hits = pins.filter((p) => p.hit).length;
  return (
    <svg className="abs" style={at(x, 160, m.w, m.h)} viewBox={`0 0 ${m.w} ${m.h}`} role="img"
      aria-label={reveal ? `${label}: ${hits} of ${pins.length} places really lost land` : `${label}: ${pins.length} places`}>
      {m.banks.map((b, i) => <path key={i} d={b} fill="none" stroke="var(--river-deep)" strokeWidth={2} strokeLinejoin="round" />)}
      {pins.filter((p) => p.x !== p.x0 || p.y !== p.y0).map((p) => (
        <line key={`l${p.id}`} x1={p.x0} y1={p.y0} x2={p.x} y2={p.y} stroke="var(--ink)" strokeWidth={1} />
      ))}
      {pins.map((p) => {
        const fillNow = reveal && p.hit;
        const order = p.hit ? ++k : 0;
        return (
          <g key={p.id}>
            <circle cx={p.x} cy={p.y} r={8} fill="var(--paper)" />
            <circle
              className="pin" cx={p.x} cy={p.y} r={6} stroke="var(--ink)" strokeWidth={2}
              fill={fillNow ? "var(--risk-high)" : "var(--paper)"} data-hit={fillNow ? 1 : 0}
              style={fillNow && anim ? { animation: `pop 240ms ease-out ${1200 + 80 * (order - 1)}ms both` } : undefined}
            />
          </g>
        );
      })}
      <g transform={`translate(8 ${m.h - 14})`}>
        <line x1={0} x2={m.km_bar.px} y1={0} y2={0} stroke="var(--ink)" strokeWidth={2} />
        <text x={0} y={-5} fontSize={13} fill="var(--slate)">{m.km_bar.label}</text>
      </g>
    </svg>
  );
}

/* ---------------------------------------------------------------- /discover/2 step 2 */
function Days({ d, anim }: { d: Discover; anim: boolean }) {
  const s = d.series;
  const [read, setRead] = useState<Day | null>(null);
  const W = 1216, H = 488, L = 56, R = 12, T = 48, B = 36;
  const pw = W - L - R, ph = H - T - B;
  const X = (i: number) => L + (s.n === 1 ? pw / 2 : (i * pw) / (s.n - 1));
  const Y = (v: number) => T + ph - (v / s.k) * ph;
  const ri = s.rows.findIndex((r) => r.date === d.replay.date);
  const grid = [0, 1, 2, 3, 4].map((i) => (s.k * i) / 4);
  const yearStart = s.years.map((y) => s.rows.findIndex((r) => r.date.startsWith(y)));
  const col = pw / Math.max(s.n - 1, 1);
  return (
    <div style={anim ? { animation: "appear 200ms linear both" } : undefined}>
      <h1 className="abs fs-display" style={at(32, 32, 1216, 56)}>{s.title}</h1>
      <svg className="abs" style={at(32, 112, W, H)} viewBox={`0 0 ${W} ${H}`} role="img"
        aria-label={s.caption} data-testid="days-chart">
        {grid.map((g) => (
          <g key={g}>
            <line x1={L} x2={W - R} y1={Y(g)} y2={Y(g)} stroke="var(--river-shallow)" strokeWidth={1} />
            <text x={L - 14} y={Y(g) + 5} fontSize={13} textAnchor="end" fill="var(--slate)">{g}</text>
          </g>
        ))}
        {yearStart.map((i, j) => i >= 0 && (
          <text key={s.years[j]} x={X(i)} y={H - 10} fontSize={13} fill="var(--slate)">{s.years[j]}</text>
        ))}
        {ri >= 0 && (
          <g>
            <line x1={X(ri)} x2={X(ri)} y1={T - 8} y2={T + ph} stroke="var(--ink)" strokeWidth={1} />
            <text x={X(ri) + 6} y={T - 12} fontSize={13} fill="var(--ink)">{s.replay_label}</text>
          </g>
        )}
        <line x1={L} x2={W - R} y1={Y(s.mean_model)} y2={Y(s.mean_model)} stroke="var(--river-deep)" strokeWidth={2} strokeDasharray="8 6" />
        <line x1={L} x2={W - R} y1={Y(s.mean_usual)} y2={Y(s.mean_usual)} stroke="var(--ink)" strokeWidth={2} strokeDasharray="8 6" />
        {s.rows.map((r, i) => (
          <circle key={`m${r.date}`} cx={X(i)} cy={Y(r.model)} r={5} fill="var(--river-deep)" />
        ))}
        {s.rows.map((r, i) => (
          <circle key={`u${r.date}`} cx={X(i)} cy={Y(r.usual)} r={4} fill="none" stroke="var(--ink)" strokeWidth={2} />
        ))}
        {s.rows.map((r, i) => (
          <rect key={`h${r.date}`} x={Math.max(X(i) - col / 2, L - 6)} y={T} width={col} height={ph} fill="transparent" tabIndex={0}
            aria-label={`${fmtDay(r.date)}: NadiNet ${r.model} of ${s.k}, the usual guess ${r.usual} of ${s.k}`}
            onMouseEnter={() => setRead(r)} onFocus={() => setRead(r)} />
        ))}
        <g transform={`translate(${L + 8} 14)`} fontSize={16}>
          <circle cx={6} cy={-5} r={5} fill="var(--river-deep)" />
          <text x={18} y={0}>{s.legend_model}</text>
          <circle cx={286} cy={-5} r={4} fill="none" stroke="var(--ink)" strokeWidth={2} />
          <text x={298} y={0}>{s.legend_usual}</text>
          <text x={620} y={0} fill="var(--slate)">dashed lines: the means</text>
        </g>
      </svg>
      <p className="abs fs-h1" style={at(32, 612, 1040)} data-testid="days-caption">{s.caption}</p>
      <p className="abs fs-small slate" style={at(32, 676, 1040)} data-testid="readout">
        {read ? `${fmtDay(read.date)} · NadiNet ${read.model} of ${s.k} · the usual guess ${read.usual} of ${s.k}` : "Point at a day to read its numbers."}
      </p>
      <Evidence d={d} />
    </div>
  );
}

function Evidence({ d }: { d: Discover }) {
  const e = d.evidence;
  const size = 80;
  if (!e.qr) {
    return (
      <a className="abs fs-micro" href={e.path} data-testid="evidence-noqr"
        style={{ ...at(1088, 604, 160, 100), border: "2px dashed var(--slate)", padding: "6px 8px", color: "var(--ink)", textDecoration: "none" }}>
        <b>{e.label} →</b>
        <span style={{ display: "block", color: "var(--slate)", marginTop: 4 }}>{e.qr_missing}</span>
      </a>
    );
  }
  const q = e.qr;
  const n = q.n;
  return (
    <a className="abs" href={e.path} data-testid="evidence-qr" aria-label={`${e.label} (${q.url})`}
      style={{ ...at(1088, 600, 160, 104), display: "flex", flexDirection: "column", alignItems: "flex-end", textDecoration: "none" }}>
      <svg width={size} height={size} viewBox={`0 0 ${n} ${n}`} shapeRendering="crispEdges" role="img" aria-label={`QR code: ${q.url}`}>
        <rect width={n} height={n} fill="#fff" />
        {q.rows.map((row, y) =>
          row.split("").map((c, x) => (c === "1" ? <rect key={`${x}-${y}`} x={x} y={y} width={1} height={1} fill="#000" /> : null)),
        )}
      </svg>
      <span className="fs-micro" style={{ whiteSpace: "nowrap", color: "var(--ink)", marginTop: 4 }}>{e.label} →</span>
    </a>
  );
}
