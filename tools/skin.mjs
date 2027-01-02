// puts the new trunks and the corrected skin picture into the body model
import fs from 'node:fs'
import { NodeIO } from '@gltf-transform/core'
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions'
import { mergeDocuments, prune, quantize, reorder, unpartition, weld } from '@gltf-transform/functions'
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer'
import sharp from 'sharp'
await MeshoptDecoder.ready; await MeshoptEncoder.ready
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder })
const [raw, shorts, out] = process.argv.slice(2), d = await io.read(raw), s = await io.read(shorts), root = d.getRoot()
for (const n of root.listNodes()) if (n.getName() === 'shorts') { n.getMesh()?.dispose(); n.dispose() }
mergeDocuments(d, s)
const scene = root.listScenes()[0]; for (const o of root.listScenes().slice(1)) { for (const n of o.listChildren()) scene.addChild(n); o.dispose() }
const tex = root.listTextures(), big = tex.find((t) => t.getSize()[0] === 2048), { data, info } = await sharp(big.getImage()).removeAlpha().raw().toBuffer({ resolveWithObject: true }), W = info.width
// palms and soles: closer to the tone of the skin, as in real life
const k = W / 1100, areas = [[395, 515, 875, 1012], [720, 846, 875, 1012], [118, 200, 938, 1058], [226, 308, 938, 1058], [560, 690, 945, 1060]]
for (const [x0, x1, y0, y1] of areas) for (let y = Math.round(y0 * k); y < y1 * k; y++) for (let x = Math.round(x0 * k); x < x1 * k; x++) {
  const i = (y * W + x) * 3, r = data[i], g = data[i + 1], b = data[i + 2], l = (r + g + b) / 3, t = Math.min(1, Math.max(0, (l - 78) / 70)); if (!t) continue
  const c = [r * 0.70 + 6, g * 0.64 + 6, b * 0.66 + 8]; for (let j = 0; j < 3; j++) data[i + j] = Math.round(data[i + j] * (1 - t * 0.92) + c[j] * t * 0.92)
}
big.setImage(new Uint8Array(await sharp(data, { raw: { width: W, height: info.height, channels: 3 } }).webp({ quality: 88 }).toBuffer())).setMimeType('image/webp')
await d.transform(prune(), weld(), unpartition(), reorder({ encoder: MeshoptEncoder, target: 'size' }), quantize({ quantizePosition: 14, quantizeNormal: 10, quantizeTexcoord: 13, quantizeColor: 8 }))
d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.FILTER }); await io.write(out, d); console.log('skin', (fs.statSync(out).size / 1024).toFixed(0), 'KB', root.listNodes().map((n) => n.getName()).join())
