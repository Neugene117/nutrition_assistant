import { useMemo } from 'react'
import { useGLTF } from '@react-three/drei'
import * as THREE from 'three'
import { graphics } from './Stage'
import { V } from '../version'

/*
 * The foods are 3D scans of real food, or were modelled grain by grain (tools/food3d). The soft shadows between the pieces were calculated in Blender
 * and are stored in the corners of each model. With a graphics chip the studio light is worked out live; without one a small shader below does the same job cheaply.
 */
const WIN = 'const vec3 win = vec3(-.5179, .7445, .4208);'
const vert = `varying vec2 vUv; varying vec3 n, v; varying vec3 vC;
void main() { vUv = uv; vec4 w = modelMatrix * vec4(position, 1.); n = mat3(modelMatrix) * normal; v = cameraPosition - w.xyz;
  #ifdef USE_COLOR
    vC = color.rgb;
  #else
    vC = vec3(1.);
  #endif
  gl_Position = projectionMatrix * viewMatrix * w; }`
const end = '\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n'

/** Food without a graphics chip: stored shadows, one window of light and its reflection. */
const plain = (m) => new THREE.ShaderMaterial({
  name: 'food', vertexColors: true, vertexShader: vert, side: m.side, defines: m.map ? { PIC: '' } : {},
  uniforms: { map: { value: m.map }, tint: { value: m.color }, gloss: { value: 1 - m.roughness }, lit: { value: m.userData.lit ?? 0 }, metal: { value: m.map ? 0 : m.metalness } },
  fragmentShader: `uniform sampler2D map; uniform vec3 tint; uniform float gloss, lit, metal; varying vec2 vUv; varying vec3 n, v, vC; ${WIN}
    void main() { vec3 c = tint; 
      #ifdef PIC
        c *= texture2D(map, vUv).rgb;
      #endif
      vec3 N = normalize(n), V = normalize(v); if (!gl_FrontFacing) N = -N; float e = pow(1. - max(dot(N, V), 0.), 5.), d = dot(N, win), w = mix(.03, .6, 1. - gloss), s = smoothstep(.955 - w, .965 + .03 * (1. - gloss), dot(reflect(-V, N), win));
      vec3 l = vC * (vec3(.52, .55, .58) + .2 * N.y + vec3(.66, .63, .58) * max(d * .8 + .2, 0.)); vec3 R = reflect(-V, N); float room = .44 + .2 * smoothstep(-.35, .1, R.y) + .3 * smoothstep(.1, .62, R.y) + .5 * smoothstep(.5, .9, dot(R, win)) - .2 * smoothstep(.72, .95, R.y); // metal mirrors the studio
      gl_FragColor = vec4(mix(c * (l + lit * .5), c * room * (.35 + .65 * vC), metal) + (s * (.05 + .26 * gloss + .5 * e) * gloss + e * .1 * gloss) * vC, 1.); ${end} }`,
})
/** Glass, oil, honey: clear in the middle, denser where you look through more of it, with the reflection of the window. */
const clear = (m) => {
  const c = m.color.clone(), white = Math.min(c.r, c.g, c.b) > 0.75
  return new THREE.ShaderMaterial({
    name: 'glass', vertexShader: vert, transparent: true, depthWrite: !white, side: white ? THREE.DoubleSide : THREE.FrontSide, uniforms: { tint: { value: c }, body: { value: white ? 0.05 : 0.86 }, lit: { value: m.userData.lit ?? 0 } },
    fragmentShader: `uniform vec3 tint; uniform float body, lit; varying vec2 vUv; varying vec3 n, v, vC; ${WIN}
      void main() { vec3 N = normalize(n), V = normalize(v); if (!gl_FrontFacing) N = -N; float k = max(dot(N, V), 0.), e = pow(1. - k, 3.), s = smoothstep(.93, .965, dot(reflect(-V, N), win)) + .55 * smoothstep(.975, .99, dot(reflect(-V, N), vec3(.80, .35, .49)));
        vec3 c = body > .5 ? tint * mix(1.9, .62, pow(k, .8)) + tint * lit * (1. - k) * 2.2 : mix(vec3(.86, .93, .95), vec3(.42, .54, .6), e); gl_FragColor = vec4(mix(c, vec3(1.), min(s, 1.)), clamp(body + e * (body > .5 ? .1 : .55) + s * .8, 0., 1.)); ${end} }`,
  })
}
const done = new WeakMap()
export function dress(scene) {
  if (done.has(scene)) return scene
  done.set(scene, 1); const soft = graphics() !== 'gpu', made = new Map()
  scene.traverse((o) => {
    if (!o.isMesh) return
    const m = o.material, u = m.userData; o.castShadow = o.receiveShadow = true
    if (!made.has(m)) {
      let x = m; if (m.map) m.map.anisotropy = soft ? 2 : 8
      if (m.name === 'shadow') x = new THREE.MeshBasicMaterial({ name: 'shadow', map: m.map, color: '#3d5a66', transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, toneMapped: false })
      else if (u.glass) x = clear(m)
      else if (soft) x = plain(m)
      else {
        const ware = u.tint === false && !u.lit // plates, bowls and boards stay quiet beside the food
        if ((u.sheen > 0.15 && !ware) || u.lit) { x = new THREE.MeshPhysicalMaterial({ clearcoat: u.lit ? 0 : u.sheen * 0.8, clearcoatRoughness: 0.16, specularIntensity: u.lit ? 0.3 : 1 }); // oil and honey keep their own colour
          THREE.MeshStandardMaterial.prototype.copy.call(x, m); x.defines = { STANDARD: '', PHYSICAL: '' } }
        if (u.bump > 0 && m.map && !m.normalMap) { x.bumpMap = m.map; x.bumpScale = u.bump * 1.6 }
        if (u.lit) { x.emissive = m.color.clone(); x.emissiveMap = m.map; x.emissiveIntensity = u.lit * 0.5 }
        if (ware && m.metalness < 0.5) x.roughness = Math.max(m.roughness, 0.52)
        x.metalness = Math.min(m.metalness, 0.9)
      }
      made.set(m, x)
    }
    o.material = made.get(m)
    if (o.material.name === 'shadow') { o.castShadow = o.receiveShadow = false; o.renderOrder = -1 } else if (u.glass) { o.castShadow = false; o.renderOrder = 2 }
  })
  return scene
}
export const source = (id) => `/models/food/${id}.glb${V}`

/** Any food as a real 3D object that stands on y = 0. fit: how wide it may be; without it the food keeps its true size (1 = 10 cm). */
export default function FoodModel({ id, fit, shadow = true, ...props }) {
  const { scene } = useGLTF(source(id), false)
  const [copy, k] = useMemo(() => {
    const c = dress(scene).clone(), b = c.getObjectByName('body'), [w, h, d] = b?.userData.size ?? [1, 1, 1]
    c.traverse((o) => { if (o.isMesh && o.material.name === 'shadow') o.visible = shadow })
    return [c, fit ? fit / Math.max(w, d * 0.92, h * 0.95) : 1]
  }, [scene, shadow, fit])
  return <group {...props}><primitive object={copy} scale={k} /></group>
}
