"use client";

import { useEffect, useMemo, useState } from "react";
import { CheckCircle2, FileDown, Phone, ShieldAlert, ShieldCheck, Volume2 } from "lucide-react";
import { alertsApi, DISCLAIMER, type AlertDraft, type Prediction } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { cn, segmentLabel, signedMetres, TIER_WORD } from "@/lib/utils";

type Props = {
  date: string;
  preds: Prediction[];
  onFocus?: (id: string) => void;
  /** most recent date that has Warning-eligible segments, offered when this date has none */
  jumpDate?: string;
  onJump?: () => void;
  /** stretch to pre-select (from the /today sheet's "draft a warning" link) */
  initial?: string | null;
};

/** U5: who does what, by role. The drafter can be any of these; the approver is always the UNO of the
 *  upazila the stretch is in (named in person at approval); the message reaches only that union. */
const DRAFTER_ROLES = ["PIO (Project Implementation Officer)", "NGO field officer", "BWDB engineer", "UP chair or member"];
type Places = Record<string, [string, string, string, number]>;

/**
 * Human-in-the-loop alert path. The software proposes; an official decides.
 * Nothing reaches residents without a named official's approval, and in this
 * build the only recipient is a test phone (or the console outbox).
 */
export function AlertPanel({ date, preds, onFocus, jumpDate, onJump, initial }: Props) {
  const eligible = useMemo(() => preds.filter((p) => p.tier === "warning_eligible").sort((a, b) => a.rank - b.rank), [preds]);
  const [selected, setSelected] = useState<string[]>([]);
  const [place, setPlace] = useState("");
  const [draft, setDraft] = useState<AlertDraft | null>(null);
  const [official, setOfficial] = useState("");
  const [role, setRole] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [backend, setBackend] = useState<string | null>(null);
  const [clip, setClip] = useState<boolean | null>(null);
  const [drafter, setDrafter] = useState(DRAFTER_ROLES[0]);
  const [places, setPlaces] = useState<Places>({});
  useEffect(() => {
    fetch("/data/print/segments.json").then((r) => (r.ok ? r.json() : {})).then(setPlaces).catch(() => setPlaces({}));
  }, []);
  const unions = Array.from(new Set(selected.map((id) => places[id]?.[0]).filter(Boolean)));
  const upazilas = Array.from(new Set(selected.map((id) => places[id]?.[1]).filter(Boolean)));
  const step = !draft ? 1 : draft.status === "awaiting_approval" ? 2 : draft.status === "sent" ? 4 : 3;

  useEffect(() => {
    setSelected(initial && eligible.some((p) => p.id === initial) ? [initial] : []);
    setDraft(null);
    setError(null);
  }, [date, initial, eligible]);
  useEffect(() => {
    if (!place && unions.length === 1) setPlace(unions[0] as string);
  }, [unions.join(",")]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    alertsApi.health().then((h) => setBackend(h ? h.gateway : null));
    fetch("/voices/warning_bangla.mp3", { method: "HEAD" })
      .then((r) => setClip(r.ok && (r.headers.get("content-type") ?? "").includes("audio")))
      .catch(() => setClip(false));
  }, []);

  const doDraft = async () => {
    setBusy(true);
    setError(null);
    try {
      setDraft(await alertsApi.draft(date, selected, place.trim(), preds));
    } catch (e: any) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  };
  const doApprove = async () => {
    if (!draft) return;
    setBusy(true);
    setError(null);
    try {
      setDraft(await alertsApi.approve(draft, official.trim(), role.trim()));
    } catch (e: any) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  };

  const briefHref = backend !== null ? `/api/proxy/brief/${date}` : `/data/briefs/${date}.pdf`;

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center gap-2 text-[11px] text-muted-foreground">
        <Badge variant={backend ? "measured" : "target"}>{backend ? `Backend: ${backend} gateway` : "Offline demo mode"}</Badge>
        <span>{backend === "console" ? "Messages are written to the outbox, not sent." : backend ? "Sends to the registered test phone." : "No backend: approvals are logged in this browser only. Nothing is sent."}</span>
      </div>

      <a href={briefHref} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1.5 text-xs font-medium text-primary hover:underline">
        <FileDown className="h-3.5 w-3.5" /> Weekly risk brief for {date} (PDF, for officials and partners)
      </a>

      <div>
        <div className="mb-1 flex items-center gap-1.5 text-xs font-medium">
          <ShieldAlert className="h-3.5 w-3.5 text-status-critical" /> Highest places on this pass ({eligible.length})
        </div>
        {eligible.length === 0 ? (
          <div className="space-y-2">
            <p className="text-xs text-muted-foreground">
              None on this pass. &ldquo;Highest&rdquo; needs a top-20 rank, risk above the floor set on the calibration year, and retreat on the latest pass.
            </p>
            {jumpDate && onJump && (
              <Button size="sm" variant="outline" onClick={onJump}>
                Go to the latest pass with Highest places ({jumpDate})
              </Button>
            )}
          </div>
        ) : (
          <ul className="max-h-40 space-y-1 overflow-y-auto pr-1">
            {eligible.map((p) => (
              <li key={p.id}>
                <label className="flex cursor-pointer items-center gap-2 rounded-md border px-2 py-1 text-xs hover:bg-muted">
                  <input
                    type="checkbox"
                    checked={selected.includes(p.id)}
                    onChange={(e) => setSelected((s) => (e.target.checked ? [...s, p.id] : s.filter((x) => x !== p.id)))}
                  />
                  <span className="font-medium">#{p.rank}</span>
                  <button type="button" className="truncate text-left hover:underline" onClick={() => onFocus?.(p.id)}>
                    {segmentLabel(p.id)}
                  </button>
                  <span className="ml-auto tabular text-muted-foreground">
                    {places[p.id]?.[0] ?? ""} · {TIER_WORD[p.tier]} · {signedMetres(p.last)}
                  </span>
                </label>
              </li>
            ))}
          </ul>
        )}
      </div>

      {eligible.length > 0 && (
        <section aria-label="Approval chain" className="rounded-md border p-2.5 text-xs">
          <div className="mb-1.5 font-medium">Who does what</div>
          <ol className="space-y-1.5">
            <li className="flex flex-wrap items-center gap-2">
              <StepDot n={1} state={step > 1 ? "done" : "current"} />
              <span className="text-muted-foreground">Drafts:</span>
              <select className="rounded border bg-card px-1.5 py-1" value={drafter} onChange={(e) => setDrafter(e.target.value)} aria-label="Drafter's role">
                {DRAFTER_ROLES.map((r) => (
                  <option key={r}>{r}</option>
                ))}
              </select>
            </li>
            <li className="flex flex-wrap items-center gap-2">
              <StepDot n={2} state={step > 2 ? "done" : step === 2 ? "current" : "todo"} />
              <span className="text-muted-foreground">Must approve:</span>
              <span className="font-medium">UNO, {upazilas.length ? upazilas.join(" / ") : "the stretch's upazila"}</span>
              <span className="text-muted-foreground">(named in person; nothing is sent before this)</span>
            </li>
            <li className="flex flex-wrap items-center gap-2">
              <StepDot n={3} state={step > 3 ? "done" : step === 3 ? "current" : "todo"} />
              <span className="text-muted-foreground">Reaches:</span>
              <span className="font-medium">registered households and volunteers in {unions.length ? unions.join(", ") : "the stretch's union"}</span>
            </li>
            <li className="flex flex-wrap items-center gap-2">
              <StepDot n={4} state={step === 4 ? "done" : "todo"} />
              <span className="text-muted-foreground">Then:</span>
              <span>the approver can print the community notice for the union notice board.</span>
            </li>
          </ol>
        </section>
      )}

      {eligible.length > 0 && !draft && (
        <div className="space-y-2">
          <input
            className="w-full rounded-md border bg-card px-2.5 py-1.5 text-sm"
            placeholder="Village or union name for the message"
            value={place}
            onChange={(e) => setPlace(e.target.value)}
          />
          <Button size="sm" disabled={!selected.length || place.trim().length < 2 || busy} onClick={doDraft}>
            Draft Warning for official review
          </Button>
        </div>
      )}

      {draft && (
        <div className="space-y-2 rounded-md border p-2.5">
          <div className="text-xs font-medium">Draft {draft.alert_id}</div>
          <div className="rounded bg-muted p-2">
            <div className="text-[10px] uppercase tracking-wide text-muted-foreground">SMS (Bangla)</div>
            <p className="bn text-sm" lang="bn">
              {draft.sms}
            </p>
          </div>
          <div className="rounded bg-muted p-2">
            <div className="flex items-center gap-1 text-[10px] uppercase tracking-wide text-muted-foreground">
              <Volume2 className="h-3 w-3" /> Voice call (prerecorded clip)
            </div>
            <p className="bn text-sm" lang="bn">
              {draft.voice_bn}
            </p>
            <p className="mt-1 text-xs text-muted-foreground">{draft.voice_en}</p>
            {clip ? (
              <audio className="mt-1 h-8 w-full" controls src="/voices/warning_bangla.mp3" />
            ) : (
              <p className="mt-1 text-[11px] text-muted-foreground">
                No voice call: the Bangla clip is cut from scope, and NadiNet never synthesises speech. The warning goes by SMS
                and on the printed community notice through the union parishad.
              </p>
            )}
          </div>

          {draft.status === "awaiting_approval" ? (
            <div className="space-y-2">
              <div className="grid grid-cols-2 gap-2">
                <input className="rounded-md border bg-card px-2 py-1.5 text-sm" placeholder="Official's name" value={official} onChange={(e) => setOfficial(e.target.value)} />
                <input className="rounded-md border bg-card px-2 py-1.5 text-sm" placeholder="Role (the UNO approves)" value={role} onChange={(e) => setRole(e.target.value)} />
              </div>
              <p className="text-[11px] text-muted-foreground">{DISCLAIMER}</p>
              <div className="flex gap-2">
                <Button size="sm" variant="danger" disabled={official.trim().length < 3 || role.trim().length < 3 || busy} onClick={doApprove}>
                  <ShieldCheck className="h-4 w-4" /> Approve &amp; send Warning
                </Button>
                <Button size="sm" variant="ghost" onClick={() => setDraft(null)}>
                  Discard
                </Button>
              </div>
            </div>
          ) : (
            <div className={cn("flex items-start gap-2 rounded-md p-2 text-xs", "bg-[#0ca30c]/10")}>
              <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-status-good" />
              <div>
                <div className="font-medium">
                  {draft.status === "sent" && "Approved and sent through the gateway."}
                  {draft.status === "logged_not_sent" && "Approved. Console gateway: written to the outbox, not sent."}
                  {draft.status === "offline_logged" && "Approved (offline demo). Logged in this browser; nothing was sent."}
                </div>
                {draft.dispatch?.messages?.map((m, i) => (
                  <div key={i} className="flex items-center gap-1 text-muted-foreground">
                    <Phone className="h-3 w-3" /> {m.kind} → {m.to} · {String(m.status)}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
      {error && <p className="text-xs text-status-critical">{error}</p>}
    </div>
  );
}

function StepDot({ n, state }: { n: number; state: "done" | "current" | "todo" }) {
  return (
    <span
      aria-current={state === "current" ? "step" : undefined}
      className={cn(
        "inline-flex h-5 w-5 shrink-0 items-center justify-center rounded-full text-[10px] font-semibold",
        state === "done" && "bg-primary text-primary-foreground",
        state === "current" && "border-2 border-primary text-primary",
        state === "todo" && "border text-muted-foreground",
      )}
    >
      {state === "done" ? "✓" : n}
    </span>
  );
}
