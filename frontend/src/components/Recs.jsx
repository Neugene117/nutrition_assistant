import { Thumb } from './ui'

export default function Recs({ items }) {
  return (
    <ul className="space-y-3">
      {items.map((r) => (
        <li key={r.food_id} className="rounded-xl border border-line p-3">
          <div className="flex gap-3 items-center"><Thumb id={r.food_id} size={52} />
            <div className="flex-1 min-w-0"><p className="font-semibold">{r.name}{r.at_home && <span className="ml-2 text-xs font-semibold bg-leaflt text-leafdk rounded-full px-2 py-0.5">at home</span>}</p><p className="text-sm text-soft">{r.nutrients.slice(0, 3).map((n) => `${n.name} ${n.dv_percent}% DV`).join(', ')}</p></div>
          </div>
          <details className="mt-2 text-sm"><summary className="cursor-pointer font-semibold text-leafdk min-h-8 flex items-center">Why this food?</summary>
            <ol className="mt-1 space-y-1">{r.reasons.map((x, i) => <li key={i} className="flex gap-2"><code className="text-xs bg-mist rounded px-1.5 py-0.5 h-fit">{x.rule}</code><span>{x.text}</span></li>)}{r.pairs.map((p) => <li key={p.food_id} className="text-soft">{p.why}</li>)}</ol>
            <p className="mt-1.5 text-soft">Certainty of this conclusion: {Math.round(r.certainty * 100)}%. Serving: {r.serving_label} ({r.serving_g} g).</p>
          </details>
        </li>
      ))}
    </ul>
  )
}
