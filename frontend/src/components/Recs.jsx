import { Thumb } from './ui'

/** Foods the expert system recommends, with the rules behind each one. */
export default function Recs({ items }) {
  return (
    <ul className="grid sm:grid-cols-2 gap-x-10 gap-y-9">
      {items.map((r) => (
        <li key={r.food_id} className="border-t-[1.5px] border-ink pt-3">
          <div className="flex gap-4 items-center"><Thumb id={r.food_id} size={124} className="-ml-2" />
            <div className="min-w-0"><h3 className="text-[1.3rem]! tracking-[-.02em]! leading-tight!">{r.name}</h3>{r.at_home && <p className="text-leafdk font-semibold text-[.95rem]">You have this at home</p>}<p className="text-soft text-[.95rem] mt-1">{r.nutrients.slice(0, 3).map((n) => `${n.name} ${n.dv_percent}%`).join(', ')} of the Daily Value</p></div>
          </div>
          <details className="mt-1.5"><summary className="link min-h-9 inline-flex items-center">Why this food?</summary>
            <ol className="mt-1 space-y-1.5 text-[.95rem]">{r.reasons.map((x, i) => <li key={i} className="flex gap-2.5"><b className="num shrink-0 w-8">{x.rule}</b><span>{x.text}</span></li>)}{r.pairs.map((p) => <li key={p.food_id} className="text-soft">{p.why}</li>)}</ol>
            <p className="mt-2 text-soft text-[.95rem]">Certainty of this conclusion: {Math.round(r.certainty * 100)}%. Serving: {r.serving_label} ({r.serving_g} g).</p>
          </details>
        </li>
      ))}
    </ul>
  )
}
