// Makes the exported foods small enough for a web page: WebP pictures, compact numbers, meshopt compression.
// npm i @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions meshoptimizer sharp
// node pack.mjs <folder with raw .glb> <frontend/public> [id ...]      all foods, or the named ones
// node pack.mjs --file <in.glb> <out.glb> [largest picture]           one other model
import fs from 'node:fs'
import path from 'node:path'
import { NodeIO } from '@gltf-transform/core'
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions'
import { dedup, join, prune, quantize, reorder, resample, textureCompress, weld } from '@gltf-transform/functions'
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer'
import sharp from 'sharp'

await MeshoptDecoder.ready; await MeshoptEncoder.ready
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder })
async function pack(from, to, px = 2048) {
  const doc = await io.read(from)
  for (const m of doc.getRoot().listMeshes()) for (const p of m.listPrimitives()) for (const s of p.listSemantics()) if (s === 'TANGENT' || s === 'TEXCOORD_1') p.setAttribute(s, null)
  await doc.transform(dedup(), prune(), weld(), join({ keepNamed: true }), resample(),
    textureCompress({ encoder: sharp, targetFormat: 'webp', slots: /^(?!normalTexture).*$/, quality: 84, resize: [px, px] }),
    textureCompress({ encoder: sharp, targetFormat: 'webp', slots: /^normalTexture$/, quality: 78, nearLossless: false, resize: [Math.min(px, 1024), Math.min(px, 1024)] }),
    reorder({ encoder: MeshoptEncoder, target: 'size' }), quantize({ quantizePosition: 14, quantizeNormal: 9, quantizeTexcoord: 12, quantizeColor: 8 }))
  doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.FILTER })
  await io.write(to, doc); return fs.statSync(to).size / 1024
}
const args = process.argv.slice(2)
if (args[0] === '--file') { console.log(path.basename(args[2]), `${(await pack(args[1], args[2], +args[3] || 2048)).toFixed(0)} KB`); process.exit() }

const [src, out, ...only] = args, dir = path.join(out, 'models/food'), photos = path.join(out, 'photos'), thumbs = path.join(out, 'thumbs')
for (const d of [dir, photos, thumbs]) fs.mkdirSync(d, { recursive: true })
const ids = only.length ? only : fs.readdirSync(src).filter((f) => f.endsWith('.glb')).map((f) => f.slice(0, -4))
let sum = 0
for (const id of ids) {
  const kb = await pack(path.join(src, `${id}.glb`), path.join(dir, `${id}.glb`)); sum += kb
  const png = path.join(src, `${id}.png`)
  if (fs.existsSync(png)) { // the same crop for every size, with the food in the middle
    await sharp(png).resize(760).webp({ quality: 86, alphaQuality: 90, effort: 6 }).toFile(path.join(photos, `${id}.webp`))
    await sharp(png).resize(240).sharpen({ sigma: 0.5 }).webp({ quality: 86, alphaQuality: 90, effort: 6 }).toFile(path.join(thumbs, `${id}.webp`))
  }
  console.log(id.padEnd(18), `${kb.toFixed(0)} KB`)
}
console.log('total', (sum / 1024).toFixed(1), 'MB')
