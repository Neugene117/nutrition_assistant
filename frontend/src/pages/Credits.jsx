import list from '../credits.json'
import { Brand } from '../components/ui'

const LICENCE = { 'CC BY 4.0': 'https://creativecommons.org/licenses/by/4.0/', CC0: 'https://creativecommons.org/publicdomain/zero/1.0/', 'CC BY-SA 2.1 JP': 'https://creativecommons.org/licenses/by-sa/2.1/jp/deed.en' }
const BODY = [
  { name: 'BodyParts3D', by: 'The Database Center for Life Science', licence: 'CC BY-SA 2.1 JP', url: 'https://dbarchive.biosciencedbc.jp/en/bodyparts3d/desc.html', used: ['Skin, muscles, bones, heart, vessels and other organs. The changed files keep this licence.'] },
  { name: '3D Reference Object Library', by: 'Human Reference Atlas (HuBMAP)', licence: 'CC BY 4.0', url: 'https://humanatlas.io/3d-reference-library', used: ['Brain, eyes, kidneys and intestines'] },
]
const few = (x) => (x.length > 6 ? `${x.slice(0, 5).join(', ')} and ${x.length - 5} more` : x.join(', '))

function Part({ title, rows }) {
  return (
    <section className="mt-12"><div className="bar-rule" /><h2 className="mt-3 mb-2">{title}</h2>
      <ul>{rows.map((r) => <li key={r.url} className="grid gap-x-6 py-3 border-t border-ink/25 sm:grid-cols-[minmax(0,1.25fr)_minmax(0,1.35fr)_8.5rem]"><span className="min-w-0"><a className="link break-words" href={r.url} target="_blank" rel="noreferrer">{r.name}</a><span className="block text-soft break-words">{r.by}</span></span><span className="min-w-0 text-soft">{few(r.used)}</span><a className="link justify-self-start self-start" href={LICENCE[r.licence]} target="_blank" rel="noreferrer">{r.licence}</a></li>)}</ul></section>
  )
}

/** Who made the 3D scans. The licences ask for this page. */
export default function Credits() {
  const kitchen = (r) => r.used.every((u) => u === 'Kitchen')
  return (
    <div className="paper-plain min-h-dvh sm:p-6"><main className="sheet max-w-4xl mx-auto px-5 py-9 sm:px-12 sm:py-14">
      <Brand /><h1 className="mt-12">3D model credits</h1>
      <p className="text-soft text-[1.05rem] mt-4 max-w-[38rem]">Most foods, the furniture and the body in this app are based on real scans and open anatomy data. They were cleaned, made smaller, recoloured and combined for this project. Grains, beans, leaves and drinks were modelled for it. Thank you to everybody who shared their work.</p>
      <Part title="Foods" rows={list.filter((r) => !kitchen(r))} /><Part title="Kitchen" rows={list.filter(kitchen)} /><Part title="Human body" rows={BODY} />
      <p className="mt-12"><a className="btn-main" href="/">Open the app</a></p>
    </main></div>
  )
}
