import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { bnDigits, briefIndex, readBrief, type Brief, type BriefPlace, type QR } from "@/lib/print-data";

// U2 official brief: one A4 sheet per union (more if > 4 places), Bangla, 100% black.
// Everything shown comes from app/public/data/print/brief/<union>.json (scripts/gen_brief.py).
export const dynamicParams = false;

export function generateStaticParams() {
  return (briefIndex()?.unions ?? []).map((u) => ({ union: u.slug }));
}

export function generateMetadata({ params }: { params: { union: string } }): Metadata {
  const b = readBrief(params.union);
  return { title: b ? `${b.text.title} · ${b.pass_date}` : "NadiNet brief" };
}

// Re-checks the list's age on the day the page is opened or printed (DESIGN_SPEC 1.8), so an old
// brief can't be printed as if it were current. Skipped for the demo, which is dated on purpose.
const LIVE_CHECK = `(function(){try{var m=JSON.parse(document.getElementById('brief-meta').textContent);
var d=new Date(new Date().toLocaleString('en-US',{timeZone:'Asia/Dhaka'}));
var iso=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
document.querySelectorAll('[data-printed]').forEach(function(e){e.textContent=iso;});
if(m.demo)return;var p=m.pass_date.split('-');
var age=Math.round((Date.UTC(d.getFullYear(),d.getMonth(),d.getDate())-Date.UTC(+p[0],+p[1]-1,+p[2]))/864e5);
function bn(s){return String(s).replace(/[0-9]/g,function(c){return m.digits[+c];});}
var st=age>m.limits.verystale?'expired':age>m.limits.stale?'verystale':age>m.limits.fresh?'stale':'fresh';
document.documentElement.setAttribute('data-fresh',st);
if(st==='expired'){document.querySelectorAll('.sheet').forEach(function(e){e.style.display='none';});
document.getElementById('refuse').classList.add('on');return;}
document.querySelectorAll('[data-stale]').forEach(function(e){e.hidden=st!=='stale';e.textContent=m.old.replace('{n}',bn(age));});
document.querySelectorAll('[data-verystale]').forEach(function(e){e.hidden=st!=='verystale';e.textContent=m.verystale.replace('{n}',bn(age));});
}catch(e){}})();`;

function Qr({ qr, caption, missing }: { qr: QR; caption: string; missing: string }) {
  return (
    <div className="qr">
      {qr ? (
        <div dangerouslySetInnerHTML={{ __html: qr.svg }} aria-label={qr.url} />
      ) : (
        <div className="qr-missing">{missing}</div>
      )}
      <p>{caption}</p>
    </div>
  );
}

function Head({ b, age }: { b: Brief; age: string }) {
  const t = b.text;
  return (
    <header>
      <h1 className="b-title">{t.title}</h1>
      <p className="b-pass">{t.passline}</p>
      {b.demo || b.strings_status !== "REVIEWED" || b.names_status !== "REVIEWED" ? (
        <p className="b-flag">{[b.demo ? t.demo : null, b.strings_status !== "REVIEWED" ? t.draft : null].filter(Boolean).join(" · ")}</p>
      ) : null}
      <p className="b-flag" data-stale="" suppressHydrationWarning hidden={b.freshness !== "stale"}>{t.old.replace("{n}", age)}</p>
      <p className="b-box" data-verystale="" suppressHydrationWarning hidden={b.freshness !== "verystale"}>{t.verystale.replace("{n}", age)}</p>
      <hr className="b-rule" />
    </header>
  );
}

function Rows({ b, rows }: { b: Brief; rows: BriefPlace[] }) {
  const t = b.text;
  return (
    <table className="b-table">
      <thead>
        <tr>
          <th className="b-n">{t.col_n}</th>
          <th>{t.col_place}</th>
          <th className="b-res">{t.col_result}</th>
        </tr>
      </thead>
      <tbody>
        {rows.map((p) => (
          <tr key={p.id}>
            <td className="b-n">
              <span className={`disc ${p.tier === "warning_eligible" ? "high" : "watch"}`}>{bnDigits(p.n, t.digits)}</span>
            </td>
            <td>
              <p className="b-place">{p.place_bn}</p>
              <p className="b-why">
                <b>{p.tier_bn}</b> · {p.reason_bn}
              </p>
              <p className="b-id">{p.id}</p>
            </td>
            <td className="b-res">
              {t.boxes.map((x: string) => (
                <div className="cb" key={x}>
                  <i />
                  {x}
                </div>
              ))}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

export default function BriefPage({ params }: { params: { union: string } }) {
  const b = readBrief(params.union);
  if (!b) notFound();
  const t = b.text;
  const age = bnDigits(b.age_days, t.digits);
  const byN = new Map(b.places.map((p) => [p.n, p]));
  const pages = b.pages.length ? b.pages : [[]];
  const meta = {
    demo: b.demo, pass_date: b.pass_date, limits: b.limits, digits: t.digits, old: t.old, verystale: t.verystale,
  };
  const foot = (i: number) => (
    <footer className="b-foot">
      <span>
        NadiNet · {b.union} · pass {b.pass_id} · printed <span data-printed="" suppressHydrationWarning>{b.printed}</span> · rev {b.git_rev}
      </span>
      <span>
        page {i}/{pages.length}
      </span>
    </footer>
  );
  return (
    <>
      <script id="brief-meta" type="application/json" dangerouslySetInnerHTML={{ __html: JSON.stringify(meta) }} />
      {pages.map((ns, i) => {
        const rows = ns.map((n) => byN.get(n)!).filter(Boolean);
        return (
          <section className="sheet" key={i} data-page={i + 1}>
            <Head b={b} age={age} />
            {i === 0 ? <p className="b-instr">{t.instruction}</p> : null}
            <div className="b-body">
              {i === 0 ? (
                <div className="b-map" dangerouslySetInnerHTML={{ __html: b.map_svg }} />
              ) : null}
              {rows.length ? <Rows b={b} rows={rows} /> : <p className="b-instr">{t.empty}</p>}
            </div>
            {rows.some((r) => !r.verified) && t.km_key ? <p className="b-key">{t.km_key}</p> : null}
            {i === 0 && pages.length > 1 ? <p className="b-flag">{t.more}</p> : null}
            {i === 0 ? (
              <div className="b-bottom">
                <div className="b-report">
                  <div className="b-report-text">
                    <p>
                      <b>{t.report}</b>
                    </p>
                    <p>{t.report2}</p>
                  </div>
                  <Qr qr={b.qr.field} caption={t.qr_field} missing={t.qr_missing} />
                  <Qr qr={b.qr.today} caption={t.qr_today} missing={t.qr_missing} />
                </div>
                <ul className="b-notes">
                  {t.notes.map((x: string) => (
                    <li key={x}>{x}</li>
                  ))}
                </ul>
                {foot(1)}
              </div>
            ) : (
              <div className="b-bottom">{foot(i + 1)}</div>
            )}
          </section>
        );
      })}
      <section id="refuse" className="sheet b-refuse">
        <p className="n-blocked">{t.refuse}</p>
      </section>
      <script dangerouslySetInnerHTML={{ __html: LIVE_CHECK }} />
    </>
  );
}
