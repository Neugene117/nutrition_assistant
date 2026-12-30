import{r as e}from"./rolldown-runtime-BLXQ4ufn.js";import{B as f,C as t,D,E as i,H as a,J as o,K as s,L as c,O,P as u,S,St as n,U as p,V as m,Y,Z,_,_t as r,a as N,at as x,b,bt as ee,c as C,d,et as te,f as w,g,h as ne,i as E,it as v,l,lt as re,m as ie,nt as ae,o as oe,p as k,r as A,rt as j,s as se,w as ce,xt as M,y}from"./index-CXL09VJd.js";import{t as P}from"./rotate-ccw-CsFhpK4B.js";import{n as F,t as I}from"./FoodModel-CGzAmc0X.js";var L={name:`pause`,size:24,node:[[`rect`,{x:`14`,y:`3`,width:`5`,height:`18`,rx:`1`,key:`kaeet6`}],[`rect`,{x:`5`,y:`3`,width:`5`,height:`18`,rx:`1`,key:`1wsw3u`}]]};L.node;var R=r(L),z={name:`play`,size:24,node:[[`path`,{d:`M5 5a2 2 0 0 1 3.008-1.728l11.997 6.998a2 2 0 0 1 .003 3.458l-12 7A2 2 0 0 1 5 19z`,key:`10ikf1`}]]};z.node;var le=r(z),B=e(n()),V=e(n(),1),ue=e(M()),H=new a,de=new a,et=new a,tt=new m;function nt(e,t,n){let r=H.setFromMatrixPosition(e.matrixWorld);r.project(t);let i=n.width/2,a=n.height/2;return[r.x*i+i,-(r.y*a)+a]}var rt=e=>Math.abs(e)<1e-10?0:e;function U(e,t,n=``){let r=`matrix3d(`;for(let n=0;n!==16;n++)r+=rt(t[n]*e.elements[n])+(n===15?`)`:`,`);return n+r}var it=(e=>t=>U(t,e))([1,-1,1,1,1,-1,1,1,1,-1,1,1,1,-1,1,1]),at=(e=>(t,n)=>U(t,e(n),`translate(-50%,-50%)`))(e=>[1/e,1/e,1/e,1,-1/e,-1/e,-1/e,-1,1/e,1/e,1/e,1,1,1,1,1]),ot=B.forwardRef(({children:e,eps:t=.001,style:n,className:r,prepend:i,center:o,fullscreen:s,portal:c,distanceFactor:u,sprite:S=!1,transform:f=!1,occlude:p,onOcclude:m,castShadow:Y,receiveShadow:Z,material:_,geometry:N,zIndexRange:x=[16777271,0],calculatePosition:b=nt,as:ee=`div`,wrapperClass:d,pointerEvents:te=`auto`,...w},g)=>{let{gl:ne,camera:E,scene:v,size:l,raycaster:re,events:ie,viewport:ae}=C(),[k]=B.useState(()=>document.createElement(ee)),A=B.useRef(null),j=B.useRef(null),ce=B.useRef(0),M=B.useRef([0,0]),y=B.useRef(null),P=B.useRef(null),F=c?.current||ie.connected||ne.domElement.parentNode,I=B.useRef(null),L=B.useRef(!1),R=B.useMemo(()=>{var e;return p&&p!==`blending`||Array.isArray(p)&&p.length&&(e=p[0])&&typeof e==`object`&&`current`in e},[p]);B.useLayoutEffect(()=>{let e=ne.domElement;p&&p===`blending`?(e.style.zIndex=`${Math.floor(x[0]/2)}`,e.style.position=`absolute`,e.style.pointerEvents=`none`):(e.style.zIndex=null,e.style.position=null,e.style.pointerEvents=null)},[p]),B.useLayoutEffect(()=>{if(j.current){let e=A.current=ue.createRoot(k);if(v.updateMatrixWorld(),f)k.style.cssText=`position:absolute;top:0;left:0;pointer-events:none;overflow:hidden;`;else{let e=b(j.current,E,l);k.style.cssText=`position:absolute;top:0;left:0;transform:translate3d(${e[0]}px,${e[1]}px,0);transform-origin:0 0;`}return F&&(i?F.prepend(k):F.appendChild(k)),()=>{F&&F.removeChild(k),e.unmount()}}},[F,f]),B.useLayoutEffect(()=>{d&&(k.className=d)},[d]);let z=B.useMemo(()=>f?{position:`absolute`,top:0,left:0,width:l.width,height:l.height,transformStyle:`preserve-3d`,pointerEvents:`none`}:{position:`absolute`,transform:o?`translate3d(-50%,-50%,0)`:`none`,...s&&{top:-l.height/2,left:-l.width/2,width:l.width,height:l.height},...n},[n,o,s,l,f]),le=B.useMemo(()=>({position:`absolute`,pointerEvents:te}),[te]);B.useLayoutEffect(()=>{if(L.current=!1,f){var t;(t=A.current)==null||t.render(B.createElement(`div`,{ref:y,style:z},B.createElement(`div`,{ref:P,style:le},B.createElement(`div`,{ref:g,className:r,style:n,children:e}))))}else{var i;(i=A.current)==null||i.render(B.createElement(`div`,{ref:g,style:z,className:r,children:e}))}});let V=B.useRef(!0);se(e=>{if(j.current){E.updateMatrixWorld(),j.current.updateWorldMatrix(!0,!1);let e=f?M.current:b(j.current,E,l);if(f||Math.abs(ce.current-E.zoom)>t||Math.abs(M.current[0]-e[0])>t||Math.abs(M.current[1]-e[1])>t){let t=function(e,t){let n=H.setFromMatrixPosition(e.matrixWorld),r=de.setFromMatrixPosition(t.matrixWorld),i=n.sub(r),a=t.getWorldDirection(et);return i.angleTo(a)>Math.PI/2}(j.current,E),n=!1;R&&(Array.isArray(p)?n=p.map(e=>e.current):p!==`blending`&&(n=[v]));let r=V.current;if(n){let e=function(e,t,n,r){let i=H.setFromMatrixPosition(e.matrixWorld),a=i.clone();a.project(t),tt.set(a.x,a.y),n.setFromCamera(tt,t);let o=n.intersectObjects(r,!0);if(o.length){let e=o[0].distance;return i.distanceTo(n.ray.origin)<e}return!0}(j.current,E,re,n);V.current=e&&!t}else V.current=!t;r!==V.current&&(m?m(!V.current):k.style.display=V.current?`block`:`none`);let i=Math.floor(x[0]/2),a=p?R?[x[0],i]:[i-1,0]:x;if(k.style.zIndex=`${function(e,t,n){if(t instanceof O||t instanceof D){let r=H.setFromMatrixPosition(e.matrixWorld),i=de.setFromMatrixPosition(t.matrixWorld),a=r.distanceTo(i),o=(n[1]-n[0])/(t.far-t.near),s=n[1]-o*t.far;return Math.round(o*a+s)}}(j.current,E,a)}`,f){let[e,t]=[l.width/2,l.height/2],n=E.projectionMatrix.elements[5]*t,{isOrthographicCamera:r,top:i,left:a,bottom:o,right:s}=E,c=it(E.matrixWorldInverse),O=r?`scale(${n})translate(${rt(-(s+a)/2)}px,${rt((i+o)/2)}px)`:`translateZ(${n}px)`,f=j.current.matrixWorld;S&&(f=E.matrixWorldInverse.clone().transpose().copyPosition(f).scale(j.current.scale),f.elements[3]=f.elements[7]=f.elements[11]=0,f.elements[15]=1),k.style.width=l.width+`px`,k.style.height=l.height+`px`,k.style.perspective=r?``:`${n}px`,y.current&&P.current&&(y.current.style.transform=`${O}${c}translate(${e}px,${t}px)`,P.current.style.transform=at(f,1/((u||10)/400)))}else{let t=u===void 0?1:function(e,t){if(t instanceof D)return t.zoom;if(t instanceof O){let n=H.setFromMatrixPosition(e.matrixWorld),r=de.setFromMatrixPosition(t.matrixWorld),i=t.fov*Math.PI/180,a=n.distanceTo(r);return 1/(2*Math.tan(i/2)*a)}return 1}(j.current,E)*u;k.style.transform=`translate3d(${e[0]}px,${e[1]}px,0) scale(${t})`}M.current=e,ce.current=E.zoom}}if(!R&&I.current&&!L.current){if(f){if(y.current){let e=y.current.children[0];if(e!=null&&e.clientWidth&&e!=null&&e.clientHeight){let{isOrthographicCamera:t}=E;if(t||N)w.scale&&(Array.isArray(w.scale)?w.scale instanceof a?I.current.scale.copy(w.scale.clone().divideScalar(1)):I.current.scale.set(1/w.scale[0],1/w.scale[1],1/w.scale[2]):I.current.scale.setScalar(1/w.scale));else{let t=(u||10)/400,n=e.clientWidth*t,r=e.clientHeight*t;I.current.scale.set(n,r,1)}L.current=!0}}}else{let t=k.children[0];if(t!=null&&t.clientWidth&&t!=null&&t.clientHeight){let e=1/ae.factor,n=t.clientWidth*e,r=t.clientHeight*e;I.current.scale.set(n,r,1),L.current=!0}I.current.lookAt(e.camera.position)}}});let U=B.useMemo(()=>({vertexShader:f?void 0:`
          /*
            This shader is from the THREE's SpriteMaterial.
            We need to turn the backing plane into a Sprite
            (make it always face the camera) if "transfrom"
            is false.
          */
          #include <common>

          void main() {
            vec2 center = vec2(0., 1.);
            float rotation = 0.0;

            // This is somewhat arbitrary, but it seems to work well
            // Need to figure out how to derive this dynamically if it even matters
            float size = 0.03;

            vec4 mvPosition = modelViewMatrix * vec4( 0.0, 0.0, 0.0, 1.0 );
            vec2 scale;
            scale.x = length( vec3( modelMatrix[ 0 ].x, modelMatrix[ 0 ].y, modelMatrix[ 0 ].z ) );
            scale.y = length( vec3( modelMatrix[ 1 ].x, modelMatrix[ 1 ].y, modelMatrix[ 1 ].z ) );

            bool isPerspective = isPerspectiveMatrix( projectionMatrix );
            if ( isPerspective ) scale *= - mvPosition.z;

            vec2 alignedPosition = ( position.xy - ( center - vec2( 0.5 ) ) ) * scale * size;
            vec2 rotatedPosition;
            rotatedPosition.x = cos( rotation ) * alignedPosition.x - sin( rotation ) * alignedPosition.y;
            rotatedPosition.y = sin( rotation ) * alignedPosition.x + cos( rotation ) * alignedPosition.y;
            mvPosition.xy += rotatedPosition;

            gl_Position = projectionMatrix * mvPosition;
          }
      `,fragmentShader:`
        void main() {
          gl_FragColor = vec4(0.0, 0.0, 0.0, 0.0);
        }
      `}),[f]);return B.createElement(`group`,oe({},w,{ref:j}),p&&!R&&B.createElement(`mesh`,{castShadow:Y,receiveShadow:Z,ref:I},N||B.createElement(`planeGeometry`,null),_||B.createElement(`shaderMaterial`,{side:2,vertexShader:U.vertexShader,fragmentShader:U.fragmentShader})))}),st=N>=125?`uv1`:`uv2`,ct=new w,W=new a,lt=class extends ne{constructor(){super(),this.isLineSegmentsGeometry=!0,this.type=`LineSegmentsGeometry`,this.setIndex([0,2,1,2,3,1,2,4,3,4,5,3,4,6,5,6,7,5]),this.setAttribute(`position`,new ie([-1,2,0,1,2,0,-1,1,0,1,1,0,-1,0,0,1,0,0,-1,-1,0,1,-1,0],3)),this.setAttribute(`uv`,new ie([-1,2,1,2,-1,1,1,1,-1,-1,1,-1,-1,-2,1,-2],2))}applyMatrix4(e){let t=this.attributes.instanceStart,n=this.attributes.instanceEnd;return t!==void 0&&(t.applyMatrix4(e),n.applyMatrix4(e),t.needsUpdate=!0),this.boundingBox!==null&&this.computeBoundingBox(),this.boundingSphere!==null&&this.computeBoundingSphere(),this}setPositions(e){let t;e instanceof Float32Array?t=e:Array.isArray(e)&&(t=new Float32Array(e));let n=new g(t,6,1);return this.setAttribute(`instanceStart`,new _(n,3,0)),this.setAttribute(`instanceEnd`,new _(n,3,3)),this.computeBoundingBox(),this.computeBoundingSphere(),this}setColors(e,t=3){let n;e instanceof Float32Array?n=e:Array.isArray(e)&&(n=new Float32Array(e));let r=new g(n,t*2,1);return this.setAttribute(`instanceColorStart`,new _(r,t,0)),this.setAttribute(`instanceColorEnd`,new _(r,t,t)),this}fromWireframeGeometry(e){return this.setPositions(e.attributes.position.array),this}fromEdgesGeometry(e){return this.setPositions(e.attributes.position.array),this}fromMesh(e){return this.fromWireframeGeometry(new s(e.geometry)),this}fromLineSegments(e){let t=e.geometry;return this.setPositions(t.attributes.position.array),this}computeBoundingBox(){this.boundingBox===null&&(this.boundingBox=new w);let e=this.attributes.instanceStart,t=this.attributes.instanceEnd;e!==void 0&&t!==void 0&&(this.boundingBox.setFromBufferAttribute(e),ct.setFromBufferAttribute(t),this.boundingBox.union(ct))}computeBoundingSphere(){this.boundingSphere===null&&(this.boundingSphere=new c),this.boundingBox===null&&this.computeBoundingBox();let e=this.attributes.instanceStart,t=this.attributes.instanceEnd;if(e!==void 0&&t!==void 0){let n=this.boundingSphere.center;this.boundingBox.getCenter(n);let r=0;for(let i=0,a=e.count;i<a;i++)W.fromBufferAttribute(e,i),r=Math.max(r,n.distanceToSquared(W)),W.fromBufferAttribute(t,i),r=Math.max(r,n.distanceToSquared(W));this.boundingSphere.radius=Math.sqrt(r),isNaN(this.boundingSphere.radius)&&console.error(`THREE.LineSegmentsGeometry.computeBoundingSphere(): Computed radius is NaN. The instanced position data is likely to have NaN values.`,this)}}toJSON(){}applyMatrix(e){return console.warn(`THREE.LineSegmentsGeometry: applyMatrix() has been renamed to applyMatrix4().`),this.applyMatrix4(e)}},ut=class extends lt{constructor(){super(),this.isLineGeometry=!0,this.type=`LineGeometry`}setPositions(e){let t=e.length-3,n=new Float32Array(2*t);for(let r=0;r<t;r+=3)n[2*r]=e[r],n[2*r+1]=e[r+1],n[2*r+2]=e[r+2],n[2*r+3]=e[r+3],n[2*r+4]=e[r+4],n[2*r+5]=e[r+5];return super.setPositions(n),this}setColors(e,t=3){let n=e.length-t,r=new Float32Array(2*n);if(t===3)for(let i=0;i<n;i+=t)r[2*i]=e[i],r[2*i+1]=e[i+1],r[2*i+2]=e[i+2],r[2*i+3]=e[i+3],r[2*i+4]=e[i+4],r[2*i+5]=e[i+5];else for(let i=0;i<n;i+=t)r[2*i]=e[i],r[2*i+1]=e[i+1],r[2*i+2]=e[i+2],r[2*i+3]=e[i+3],r[2*i+4]=e[i+4],r[2*i+5]=e[i+5],r[2*i+6]=e[i+6],r[2*i+7]=e[i+7];return super.setColors(r,t),this}fromLine(e){let t=e.geometry;return this.setPositions(t.attributes.position.array),this}},dt=class extends u{constructor(e){super({type:`LineMaterial`,uniforms:f.clone(f.merge([l.common,l.fog,{worldUnits:{value:1},linewidth:{value:1},resolution:{value:new m(1,1)},dashOffset:{value:0},dashScale:{value:1},dashSize:{value:1},gapSize:{value:1}}])),vertexShader:`
				#include <common>
				#include <fog_pars_vertex>
				#include <logdepthbuf_pars_vertex>
				#include <clipping_planes_pars_vertex>

				uniform float linewidth;
				uniform vec2 resolution;

				attribute vec3 instanceStart;
				attribute vec3 instanceEnd;

				#ifdef USE_COLOR
					#ifdef USE_LINE_COLOR_ALPHA
						varying vec4 vLineColor;
						attribute vec4 instanceColorStart;
						attribute vec4 instanceColorEnd;
					#else
						varying vec3 vLineColor;
						attribute vec3 instanceColorStart;
						attribute vec3 instanceColorEnd;
					#endif
				#endif

				#ifdef WORLD_UNITS

					varying vec4 worldPos;
					varying vec3 worldStart;
					varying vec3 worldEnd;

					#ifdef USE_DASH

						varying vec2 vUv;

					#endif

				#else

					varying vec2 vUv;

				#endif

				#ifdef USE_DASH

					uniform float dashScale;
					attribute float instanceDistanceStart;
					attribute float instanceDistanceEnd;
					varying float vLineDistance;

				#endif

				void trimSegment( const in vec4 start, inout vec4 end ) {

					// trim end segment so it terminates between the camera plane and the near plane

					// conservative estimate of the near plane
					float a = projectionMatrix[ 2 ][ 2 ]; // 3nd entry in 3th column
					float b = projectionMatrix[ 3 ][ 2 ]; // 3nd entry in 4th column
					float nearEstimate = - 0.5 * b / a;

					float alpha = ( nearEstimate - start.z ) / ( end.z - start.z );

					end.xyz = mix( start.xyz, end.xyz, alpha );

				}

				void main() {

					#ifdef USE_COLOR

						vLineColor = ( position.y < 0.5 ) ? instanceColorStart : instanceColorEnd;

					#endif

					#ifdef USE_DASH

						vLineDistance = ( position.y < 0.5 ) ? dashScale * instanceDistanceStart : dashScale * instanceDistanceEnd;
						vUv = uv;

					#endif

					float aspect = resolution.x / resolution.y;

					// camera space
					vec4 start = modelViewMatrix * vec4( instanceStart, 1.0 );
					vec4 end = modelViewMatrix * vec4( instanceEnd, 1.0 );

					#ifdef WORLD_UNITS

						worldStart = start.xyz;
						worldEnd = end.xyz;

					#else

						vUv = uv;

					#endif

					// special case for perspective projection, and segments that terminate either in, or behind, the camera plane
					// clearly the gpu firmware has a way of addressing this issue when projecting into ndc space
					// but we need to perform ndc-space calculations in the shader, so we must address this issue directly
					// perhaps there is a more elegant solution -- WestLangley

					bool perspective = ( projectionMatrix[ 2 ][ 3 ] == - 1.0 ); // 4th entry in the 3rd column

					if ( perspective ) {

						if ( start.z < 0.0 && end.z >= 0.0 ) {

							trimSegment( start, end );

						} else if ( end.z < 0.0 && start.z >= 0.0 ) {

							trimSegment( end, start );

						}

					}

					// clip space
					vec4 clipStart = projectionMatrix * start;
					vec4 clipEnd = projectionMatrix * end;

					// ndc space
					vec3 ndcStart = clipStart.xyz / clipStart.w;
					vec3 ndcEnd = clipEnd.xyz / clipEnd.w;

					// direction
					vec2 dir = ndcEnd.xy - ndcStart.xy;

					// account for clip-space aspect ratio
					dir.x *= aspect;
					dir = normalize( dir );

					#ifdef WORLD_UNITS

						// get the offset direction as perpendicular to the view vector
						vec3 worldDir = normalize( end.xyz - start.xyz );
						vec3 offset;
						if ( position.y < 0.5 ) {

							offset = normalize( cross( start.xyz, worldDir ) );

						} else {

							offset = normalize( cross( end.xyz, worldDir ) );

						}

						// sign flip
						if ( position.x < 0.0 ) offset *= - 1.0;

						float forwardOffset = dot( worldDir, vec3( 0.0, 0.0, 1.0 ) );

						// don't extend the line if we're rendering dashes because we
						// won't be rendering the endcaps
						#ifndef USE_DASH

							// extend the line bounds to encompass  endcaps
							start.xyz += - worldDir * linewidth * 0.5;
							end.xyz += worldDir * linewidth * 0.5;

							// shift the position of the quad so it hugs the forward edge of the line
							offset.xy -= dir * forwardOffset;
							offset.z += 0.5;

						#endif

						// endcaps
						if ( position.y > 1.0 || position.y < 0.0 ) {

							offset.xy += dir * 2.0 * forwardOffset;

						}

						// adjust for linewidth
						offset *= linewidth * 0.5;

						// set the world position
						worldPos = ( position.y < 0.5 ) ? start : end;
						worldPos.xyz += offset;

						// project the worldpos
						vec4 clip = projectionMatrix * worldPos;

						// shift the depth of the projected points so the line
						// segments overlap neatly
						vec3 clipPose = ( position.y < 0.5 ) ? ndcStart : ndcEnd;
						clip.z = clipPose.z * clip.w;

					#else

						vec2 offset = vec2( dir.y, - dir.x );
						// undo aspect ratio adjustment
						dir.x /= aspect;
						offset.x /= aspect;

						// sign flip
						if ( position.x < 0.0 ) offset *= - 1.0;

						// endcaps
						if ( position.y < 0.0 ) {

							offset += - dir;

						} else if ( position.y > 1.0 ) {

							offset += dir;

						}

						// adjust for linewidth
						offset *= linewidth;

						// adjust for clip-space to screen-space conversion // maybe resolution should be based on viewport ...
						offset /= resolution.y;

						// select end
						vec4 clip = ( position.y < 0.5 ) ? clipStart : clipEnd;

						// back to clip space
						offset *= clip.w;

						clip.xy += offset;

					#endif

					gl_Position = clip;

					vec4 mvPosition = ( position.y < 0.5 ) ? start : end; // this is an approximation

					#include <logdepthbuf_vertex>
					#include <clipping_planes_vertex>
					#include <fog_vertex>

				}
			`,fragmentShader:`
				uniform vec3 diffuse;
				uniform float opacity;
				uniform float linewidth;

				#ifdef USE_DASH

					uniform float dashOffset;
					uniform float dashSize;
					uniform float gapSize;

				#endif

				varying float vLineDistance;

				#ifdef WORLD_UNITS

					varying vec4 worldPos;
					varying vec3 worldStart;
					varying vec3 worldEnd;

					#ifdef USE_DASH

						varying vec2 vUv;

					#endif

				#else

					varying vec2 vUv;

				#endif

				#include <common>
				#include <fog_pars_fragment>
				#include <logdepthbuf_pars_fragment>
				#include <clipping_planes_pars_fragment>

				#ifdef USE_COLOR
					#ifdef USE_LINE_COLOR_ALPHA
						varying vec4 vLineColor;
					#else
						varying vec3 vLineColor;
					#endif
				#endif

				vec2 closestLineToLine(vec3 p1, vec3 p2, vec3 p3, vec3 p4) {

					float mua;
					float mub;

					vec3 p13 = p1 - p3;
					vec3 p43 = p4 - p3;

					vec3 p21 = p2 - p1;

					float d1343 = dot( p13, p43 );
					float d4321 = dot( p43, p21 );
					float d1321 = dot( p13, p21 );
					float d4343 = dot( p43, p43 );
					float d2121 = dot( p21, p21 );

					float denom = d2121 * d4343 - d4321 * d4321;

					float numer = d1343 * d4321 - d1321 * d4343;

					mua = numer / denom;
					mua = clamp( mua, 0.0, 1.0 );
					mub = ( d1343 + d4321 * ( mua ) ) / d4343;
					mub = clamp( mub, 0.0, 1.0 );

					return vec2( mua, mub );

				}

				void main() {

					#include <clipping_planes_fragment>

					#ifdef USE_DASH

						if ( vUv.y < - 1.0 || vUv.y > 1.0 ) discard; // discard endcaps

						if ( mod( vLineDistance + dashOffset, dashSize + gapSize ) > dashSize ) discard; // todo - FIX

					#endif

					float alpha = opacity;

					#ifdef WORLD_UNITS

						// Find the closest points on the view ray and the line segment
						vec3 rayEnd = normalize( worldPos.xyz ) * 1e5;
						vec3 lineDir = worldEnd - worldStart;
						vec2 params = closestLineToLine( worldStart, worldEnd, vec3( 0.0, 0.0, 0.0 ), rayEnd );

						vec3 p1 = worldStart + lineDir * params.x;
						vec3 p2 = rayEnd * params.y;
						vec3 delta = p1 - p2;
						float len = length( delta );
						float norm = len / linewidth;

						#ifndef USE_DASH

							#ifdef USE_ALPHA_TO_COVERAGE

								float dnorm = fwidth( norm );
								alpha = 1.0 - smoothstep( 0.5 - dnorm, 0.5 + dnorm, norm );

							#else

								if ( norm > 0.5 ) {

									discard;

								}

							#endif

						#endif

					#else

						#ifdef USE_ALPHA_TO_COVERAGE

							// artifacts appear on some hardware if a derivative is taken within a conditional
							float a = vUv.x;
							float b = ( vUv.y > 0.0 ) ? vUv.y - 1.0 : vUv.y + 1.0;
							float len2 = a * a + b * b;
							float dlen = fwidth( len2 );

							if ( abs( vUv.y ) > 1.0 ) {

								alpha = 1.0 - smoothstep( 1.0 - dlen, 1.0 + dlen, len2 );

							}

						#else

							if ( abs( vUv.y ) > 1.0 ) {

								float a = vUv.x;
								float b = ( vUv.y > 0.0 ) ? vUv.y - 1.0 : vUv.y + 1.0;
								float len2 = a * a + b * b;

								if ( len2 > 1.0 ) discard;

							}

						#endif

					#endif

					vec4 diffuseColor = vec4( diffuse, alpha );
					#ifdef USE_COLOR
						#ifdef USE_LINE_COLOR_ALPHA
							diffuseColor *= vLineColor;
						#else
							diffuseColor.rgb *= vLineColor;
						#endif
					#endif

					#include <logdepthbuf_fragment>

					gl_FragColor = diffuseColor;

					#include <tonemapping_fragment>
					#include <${N>=154?`colorspace_fragment`:`encodings_fragment`}>
					#include <fog_fragment>
					#include <premultiplied_alpha_fragment>

				}
			`,clipping:!0}),this.isLineMaterial=!0,this.onBeforeCompile=function(){this.transparent?this.defines.USE_LINE_COLOR_ALPHA=`1`:delete this.defines.USE_LINE_COLOR_ALPHA},Object.defineProperties(this,{color:{enumerable:!0,get:function(){return this.uniforms.diffuse.value},set:function(e){this.uniforms.diffuse.value=e}},worldUnits:{enumerable:!0,get:function(){return`WORLD_UNITS`in this.defines},set:function(e){e===!0?this.defines.WORLD_UNITS=``:delete this.defines.WORLD_UNITS}},linewidth:{enumerable:!0,get:function(){return this.uniforms.linewidth.value},set:function(e){this.uniforms.linewidth.value=e}},dashed:{enumerable:!0,get:function(){return`USE_DASH`in this.defines},set(e){!!e!=`USE_DASH`in this.defines&&(this.needsUpdate=!0),e===!0?this.defines.USE_DASH=``:delete this.defines.USE_DASH}},dashScale:{enumerable:!0,get:function(){return this.uniforms.dashScale.value},set:function(e){this.uniforms.dashScale.value=e}},dashSize:{enumerable:!0,get:function(){return this.uniforms.dashSize.value},set:function(e){this.uniforms.dashSize.value=e}},dashOffset:{enumerable:!0,get:function(){return this.uniforms.dashOffset.value},set:function(e){this.uniforms.dashOffset.value=e}},gapSize:{enumerable:!0,get:function(){return this.uniforms.gapSize.value},set:function(e){this.uniforms.gapSize.value=e}},opacity:{enumerable:!0,get:function(){return this.uniforms.opacity.value},set:function(e){this.uniforms.opacity.value=e}},resolution:{enumerable:!0,get:function(){return this.uniforms.resolution.value},set:function(e){this.uniforms.resolution.value.copy(e)}},alphaToCoverage:{enumerable:!0,get:function(){return`USE_ALPHA_TO_COVERAGE`in this.defines},set:function(e){!!e!=`USE_ALPHA_TO_COVERAGE`in this.defines&&(this.needsUpdate=!0),e===!0?(this.defines.USE_ALPHA_TO_COVERAGE=``,this.extensions.derivatives=!0):(delete this.defines.USE_ALPHA_TO_COVERAGE,this.extensions.derivatives=!1)}}}),this.setValues(e)}},en=new p,tn=new a,nn=new a,G=new p,K=new p,q=new p,rn=new a,an=new t,J=new y,on=new a,sn=new w,cn=new c,h=new p,X,T;function ln(e,t,n){return h.set(0,0,-t,1).applyMatrix4(e.projectionMatrix),h.multiplyScalar(1/h.w),h.x=T/n.width,h.y=T/n.height,h.applyMatrix4(e.projectionMatrixInverse),h.multiplyScalar(1/h.w),Math.abs(Math.max(h.x,h.y))}var un=class extends ce{constructor(e=new lt,t=new dt({color:Math.random()*0xffffff})){super(e,t),this.isLineSegments2=!0,this.type=`LineSegments2`}computeLineDistances(){let e=this.geometry,t=e.attributes.instanceStart,n=e.attributes.instanceEnd,r=new Float32Array(2*t.count);for(let e=0,i=0,a=t.count;e<a;e++,i+=2)tn.fromBufferAttribute(t,e),nn.fromBufferAttribute(n,e),r[i]=i===0?0:r[i-1],r[i+1]=r[i]+tn.distanceTo(nn);let i=new g(r,2,1);return e.setAttribute(`instanceDistanceStart`,new _(i,1,0)),e.setAttribute(`instanceDistanceEnd`,new _(i,1,1)),this}raycast(e,t){let n=this.material.worldUnits,r=e.camera;r===null&&!n&&console.error(`LineSegments2: "Raycaster.camera" needs to be set in order to raycast against LineSegments2 while worldUnits is set to false.`);let i=e.params.Line2===void 0?0:e.params.Line2.threshold||0;X=e.ray;let o=this.matrixWorld,s=this.geometry,c=this.material,O,u;T=c.linewidth+i,s.boundingSphere===null&&s.computeBoundingSphere(),cn.copy(s.boundingSphere).applyMatrix4(o),O=n?T*.5:ln(r,Math.max(r.near,cn.distanceToPoint(X.origin)),c.resolution),cn.radius+=O,X.intersectsSphere(cn)!==!1&&(s.boundingBox===null&&s.computeBoundingBox(),sn.copy(s.boundingBox).applyMatrix4(o),u=n?T*.5:ln(r,Math.max(r.near,sn.distanceToPoint(X.origin)),c.resolution),sn.expandByScalar(u),X.intersectsBox(sn)!==!1&&(n?function(e,t){let n=e.matrixWorld,r=e.geometry,i=r.attributes.instanceStart,o=r.attributes.instanceEnd,s=Math.min(r.instanceCount,i.count);for(let r=0,c=s;r<c;r++){J.start.fromBufferAttribute(i,r),J.end.fromBufferAttribute(o,r),J.applyMatrix4(n);let s=new a,c=new a;X.distanceSqToSegment(J.start,J.end,c,s),c.distanceTo(s)<T*.5&&t.push({point:c,pointOnLine:s,distance:X.origin.distanceTo(c),object:e,face:null,faceIndex:r,uv:null,[st]:null})}}(this,t):function(e,t,n){let r=t.projectionMatrix,i=e.material.resolution,o=e.matrixWorld,s=e.geometry,c=s.attributes.instanceStart,O=s.attributes.instanceEnd,u=Math.min(s.instanceCount,c.count),f=-t.near;X.at(1,q),q.w=1,q.applyMatrix4(t.matrixWorldInverse),q.applyMatrix4(r),q.multiplyScalar(1/q.w),q.x*=i.x/2,q.y*=i.y/2,q.z=0,rn.copy(q),an.multiplyMatrices(t.matrixWorldInverse,o);for(let t=0,s=u;t<s;t++){if(G.fromBufferAttribute(c,t),K.fromBufferAttribute(O,t),G.w=1,K.w=1,G.applyMatrix4(an),K.applyMatrix4(an),G.z>f&&K.z>f)continue;if(G.z>f){let e=G.z-K.z,t=(G.z-f)/e;G.lerp(K,t)}else if(K.z>f){let e=K.z-G.z,t=(K.z-f)/e;K.lerp(G,t)}G.applyMatrix4(r),K.applyMatrix4(r),G.multiplyScalar(1/G.w),K.multiplyScalar(1/K.w),G.x*=i.x/2,G.y*=i.y/2,K.x*=i.x/2,K.y*=i.y/2,J.start.copy(G),J.start.z=0,J.end.copy(K),J.end.z=0;let s=J.closestPointToPointParameter(rn,!0);J.at(s,on);let u=S.lerp(G.z,K.z,s),p=u>=-1&&u<=1,m=rn.distanceTo(on)<T*.5;if(p&&m){J.start.fromBufferAttribute(c,t),J.end.fromBufferAttribute(O,t),J.start.applyMatrix4(o),J.end.applyMatrix4(o);let r=new a,i=new a;X.distanceSqToSegment(J.start,J.end,i,r),n.push({point:i,pointOnLine:r,distance:X.origin.distanceTo(i),object:e,face:null,faceIndex:t,uv:null,[st]:null})}}}(this,r,t)))}onBeforeRender(e){let t=this.material.uniforms;t&&t.resolution&&(e.getViewport(en),this.material.uniforms.resolution.value.set(en.z,en.w))}},dn=class extends un{constructor(e=new ut,t=new dt({color:Math.random()*0xffffff})){super(e,t),this.isLine2=!0,this.type=`Line2`}},er=B.forwardRef(function({points:e,color:t=0xffffff,vertexColors:n,linewidth:r,lineWidth:i,segments:o,dashed:s,...c},O){var u;let S=C(e=>e.size),f=B.useMemo(()=>o?new un:new dn,[o]),[Y]=B.useState(()=>new dt),Z=(n==null||(u=n[0])==null?void 0:u.length)===4?4:3,_=B.useMemo(()=>{let r=o?new lt:new ut,i=e.map(e=>{let t=Array.isArray(e);return e instanceof a||e instanceof p?[e.x,e.y,e.z]:e instanceof m?[e.x,e.y,0]:t&&e.length===3?[e[0],e[1],e[2]]:t&&e.length===2?[e[0],e[1],0]:e});if(r.setPositions(i.flat()),n){t=0xffffff;let e=n.map(e=>e instanceof k?e.toArray():e);r.setColors(e.flat(),Z)}return r},[e,o,n,Z]);return B.useLayoutEffect(()=>{f.computeLineDistances()},[e,f]),B.useLayoutEffect(()=>{s?Y.defines.USE_DASH=``:delete Y.defines.USE_DASH,Y.needsUpdate=!0},[s,Y]),B.useEffect(()=>()=>{_.dispose(),Y.dispose()},[_]),B.createElement(`primitive`,oe({object:f,ref:O},c),B.createElement(`primitive`,{object:_,attach:`geometry`}),B.createElement(`primitive`,oe({object:Y,attach:`material`,color:t,vertexColors:!!n,resolution:[S.width,S.height],linewidth:r??i??1,dashed:s,transparent:Z===4},c)))}),Q=v(),tr={fridge:1.9,stove:.9,counter:.9,pantry:1,shelf:1,fruit_stand:.7,island:.85,table:.75,basket:.55},nr={fridge:`#dfe7ea`,stove:`#46535c`,counter:`#e6dccb`,pantry:`#b98a5a`,shelf:`#a5774a`,fruit_stand:`#c79a62`,island:`#f0e9dc`,table:`#b98a5a`,basket:`#cfa66b`},$=(e,[t,n])=>[t-e.width/2+.5,0,n-e.height/2+.5];function rr({l:e}){return e.furniture.map(({name:t,x:n,y:r,w:i,d:a})=>{let o=tr[t],[s,,c]=$(e,[n+(i-1)/2,r+(a-1)/2]);return Q.jsxs(`group`,{position:[s,0,c],children:[Q.jsxs(`mesh`,{position:[0,o/2,0],castShadow:!0,receiveShadow:!0,children:[Q.jsx(`boxGeometry`,{args:[i-.08,o,a-.08]}),Q.jsx(`meshStandardMaterial`,{color:nr[t],roughness:.7})]}),t!==`fridge`&&Q.jsxs(`mesh`,{position:[0,o+.025,0],receiveShadow:!0,children:[Q.jsx(`boxGeometry`,{args:[i,.05,a]}),Q.jsx(`meshStandardMaterial`,{color:t===`stove`?`#20292f`:`#ffffff`,roughness:.3})]}),t===`fridge`&&Q.jsxs(Q.Fragment,{children:[Q.jsxs(`mesh`,{position:[0,1.25,a/2-.03],children:[Q.jsx(`boxGeometry`,{args:[i-.12,.02,.02]}),Q.jsx(`meshStandardMaterial`,{color:`#8b9aa3`})]}),Q.jsxs(`mesh`,{position:[.05,1.5,a/2],children:[Q.jsx(`boxGeometry`,{args:[.05,.35,.05]}),Q.jsx(`meshStandardMaterial`,{color:`#72828c`,metalness:.6,roughness:.3})]})]}),t===`stove`&&[-.45,.45].map(e=>Q.jsxs(`mesh`,{position:[e,o+.06,0],children:[Q.jsx(`cylinderGeometry`,{args:[.28,.28,.02,28]}),Q.jsx(`meshStandardMaterial`,{color:`#c8412b`,emissive:`#7a1d0f`})]},e)),Q.jsx(ot,{center:!0,position:[0,o+(t===`fridge`?.55:.75),0],zIndexRange:[5,0],style:{pointerEvents:`none`},children:Q.jsx(`span`,{className:`hidden sm:inline text-[11px] font-semibold bg-deep/75 text-white rounded px-1.5 py-0.5 whitespace-nowrap`,children:t.replace(`_`,` `)})})]},t)})}function ir({l:e,frame:t,next:n,speed:r,playing:o,carried:s}){let{scene:c,animations:O}=E(`/models/robot.glb`,!1),u=V.useRef(),{actions:f}=function(e,t){let n=B.useRef(null),[r]=B.useState(()=>t?t instanceof i?{current:t}:t:n),[a]=B.useState(()=>new d(void 0));B.useLayoutEffect(()=>{t&&(r.current=t instanceof i?t:t.current),a._root=r.current});let o=B.useRef({}),s=B.useMemo(()=>{let t={};return e.forEach(e=>Object.defineProperty(t,e.name,{enumerable:!0,get(){if(r.current)return o.current[e.name]||(o.current[e.name]=a.clipAction(e,r.current))},configurable:!0})),{ref:r,clips:e,actions:t,names:e.map(e=>e.name),mixer:a}},[e]);return se((e,t)=>a.update(t)),B.useEffect(()=>{let e=r.current;return()=>{o.current={},a.stopAllAction(),Object.values(s.actions).forEach(t=>{e&&a.uncacheAction(t,e)})}},[e]),s}(O,u),p=V.useMemo(()=>new a(...$(e,t.pos)),[t,e]),m=o&&n?.event===`move`,Y=t.event===`done`?`ThumbsUp`:t.event===`fail`?`No`:m||t.event===`move`&&o?`Walking`:`Idle`;return V.useEffect(()=>{c.traverse(e=>{e.isMesh&&(e.castShadow=!0)})},[c]),V.useEffect(()=>{let e=f[Y];if(e)return e.reset().fadeIn(.2).play(),[`ThumbsUp`,`No`].includes(Y)&&(e.setLoop(b),e.clampWhenFinished=!0),()=>{e.fadeOut(.2)}},[Y,f]),se((e,t)=>{let n=u.current,i=p.clone().sub(n.position),a=i.length();if(a>2.5)n.position.copy(p);else if(a>.01){n.position.add(i.multiplyScalar(Math.min(1,t*1.25/Math.max(a*r,.02))));let e=Math.atan2(p.x-n.position.x||i.x,p.z-n.position.z||i.z),o=S.euclideanModulo(e-n.rotation.y+Math.PI,Math.PI*2)-Math.PI;n.rotation.y+=o*Math.min(1,t*12)}}),Q.jsxs(`group`,{ref:u,position:$(e,e.home),children:[Q.jsx(`primitive`,{object:c,scale:.27}),s&&Q.jsx(I,{food:{...s,id:s.food_id},position:[0,1.32,0],scale:.42})]})}function ar({l:e}){let{camera:t,size:n}=C();return V.useEffect(()=>{let e=Math.max(1,1.42/(n.width/n.height));t.position.set(0,11.2*e,9.6*e),t.lookAt(0,0,.3)},[t,n.width,n.height,e]),null}function or({layout:e,run:t,step:n,speed:r,playing:i,planned:a,onCell:o}){let s=t?.frames[n]??{pos:e.home,event:`idle`,path:[],known:[]},c=new Set(s.known.map(String)),O=t?t.obstacles:a,{dropped:u,taken:S}=V.useMemo(()=>{let e=[],r=new Set;return t?.frames.slice(0,n+1).forEach(t=>{t.event===`pick`&&r.add(t.target),t.event===`drop`&&e.push(t.target)}),{dropped:e,taken:r}},[t,n]),f=e.furniture.find(e=>e.name===`island`),p=s.path.length>1?s.path.map(t=>{let[n,,r]=$(e,t);return[n,.06,r]}):null,m=e=>({id:e.food_id,model:e.model,color:e.color});return Q.jsxs(Q.Fragment,{children:[Q.jsx(ar,{l:e}),Q.jsx(F,{target:[0,0,.3],minDistance:5,maxDistance:34,maxPolarAngle:1.4,makeDefault:!0}),Q.jsxs(`mesh`,{rotation:[-Math.PI/2,0,0],position:[0,-.02,0],receiveShadow:!0,onClick:n=>{n.delta>4||t||(n.stopPropagation(),o([Math.floor(n.point.x+e.width/2),Math.floor(n.point.z+e.height/2)]))},children:[Q.jsx(`planeGeometry`,{args:[e.width,e.height]}),Q.jsx(`meshStandardMaterial`,{color:`#cddbdf`,roughness:.9})]}),Array.from({length:e.width+1},(t,n)=>Q.jsx(er,{points:[[n-e.width/2,0,-e.height/2],[n-e.width/2,0,e.height/2]],color:`#a9bcc4`,lineWidth:1},`x`+n)),Array.from({length:e.height+1},(t,n)=>Q.jsx(er,{points:[[-e.width/2,0,n-e.height/2],[e.width/2,0,n-e.height/2]],color:`#a9bcc4`,lineWidth:1},`y`+n)),Q.jsxs(`mesh`,{position:[0,1.1,-e.height/2-.08],receiveShadow:!0,children:[Q.jsx(`boxGeometry`,{args:[e.width,2.3,.12]}),Q.jsx(`meshStandardMaterial`,{color:`#5f8ea3`})]}),Q.jsx(rr,{l:e}),O.map(n=>{let r=c.has(String(n));return Q.jsxs(`mesh`,{position:[$(e,n)[0],.3,$(e,n)[2]],castShadow:!0,onClick:e=>{t||(e.stopPropagation(),o(n))},children:[Q.jsx(`boxGeometry`,{args:[.72,.6,.72]}),Q.jsx(`meshStandardMaterial`,{color:r?`#d1451f`:`#7c8f99`,transparent:!r,opacity:r?1:.55})]},String(n))}),t?.items.filter(e=>!S.has(e.food_id)).map(t=>{let[n,,r]=$(e,t.cell),i=tr[t.storage]+.05+t.layer*.5;return Q.jsx(I,{food:m(t),position:[n,i,r],scale:.62},t.food_id)}),u.map((n,r)=>{let i=t.items.find(e=>e.food_id===n),[a,,o]=$(e,[f.x+r%4,f.y+Math.floor(r/4)%2]);return Q.jsx(I,{food:m(i),position:[a,.9,o],scale:.6},`d`+n)}),p&&Q.jsx(er,{points:p,color:`#e59a1b`,lineWidth:5}),Q.jsxs(`mesh`,{rotation:[-Math.PI/2,0,0],position:[$(e,s.pos)[0],.02,$(e,s.pos)[2]],children:[Q.jsx(`planeGeometry`,{args:[e.sensor_range*2+1,e.sensor_range*2+1]}),Q.jsx(`meshBasicMaterial`,{color:`#0b7a5e`,transparent:!0,opacity:.13,depthWrite:!1})]}),Q.jsx(ir,{l:e,frame:s,next:t?.frames[n+1],speed:r,playing:i,carried:s.carry&&t.items.find(e=>e.food_id===s.carry)})]})}var sr={perceive:`#2f6f9f`,localise:`#2f6f9f`,target:`#0b7a5e`,plan:`#dd9a22`,replan:`#c93f1c`,obstacle:`#c93f1c`,arrive:`#0b7a5e`,deliver:`#0b7a5e`,done:`#0b7a5e`,fail:`#c93f1c`};function cr(){let{byId:e,say:t}=ae(),[n]=ee(),{data:r,error:i,reload:a}=j(()=>x(`/robot/layout`),[]),s=(n.get(`foods`)??``).split(`,`).filter(t=>e[t]).slice(0,5),[c,O]=V.useState(s.length?s:[`banana`,`white_rice`,`kidney_beans`]),[u,S]=V.useState([[9,3],[9,2],[9,1],[10,3],[2,6]]),[f,p]=V.useState(null),[m,_]=V.useState(0),[D,N]=V.useState(!1),[b,C]=V.useState(!1),d=V.useRef(),w=b?150:380;V.useEffect(()=>{if(!D||!f)return;if(m>=f.frames.length-1){N(!1);return}let e=setTimeout(()=>_(m+1),f.frames[m].event===`move`?w:w*1.7);return()=>clearTimeout(e)},[D,m,f,w]);let g=f?f.log.filter(e=>e.step<=m):[];if(V.useEffect(()=>{d.current&&(d.current.scrollTop=d.current.scrollHeight)},[g.length]),i)return Q.jsx(Z,{text:i,retry:a});if(!r)return Q.jsx(Y,{});let ne=e=>{r.furniture.some(t=>e[0]>=t.x&&e[0]<t.x+t.w&&e[1]>=t.y&&e[1]<t.y+t.d)||String(e)===String(r.home)||e[0]<0||e[1]<0||e[0]>=r.width||e[1]>=r.height||S(t=>t.some(t=>String(t)===String(e))?t.filter(t=>String(t)!==String(e)):[...t,e])},E=async()=>{try{let e=await re(`/robot/run`,{food_ids:c,obstacles:u});p(e),_(0),N(!0)}catch(e){t(e.message,!0)}},v=f?f.frames.slice(0,m+1):[],l=e=>v.filter(t=>t.event===e).length;return Q.jsxs(Q.Fragment,{children:[Q.jsx(te,{text:`A simulated robot finds the foods for your meal. It knows the furniture, but discovers the boxes only when its sensor sees them.`,children:`Kitchen robot`}),Q.jsxs(`div`,{className:`grid gap-5 xl:grid-cols-[1.6fr_1fr] items-start`,children:[Q.jsxs(`div`,{children:[Q.jsxs(`section`,{className:`stage h-[400px] sm:h-[560px]`,children:[Q.jsx(A,{camera:{position:[0,10.5,10],fov:42},shadows:!0,label:`3D kitchen with a robot`,children:Q.jsx(or,{layout:r,run:f,step:m,speed:w/1e3,playing:D,planned:u,onCell:ne})}),!f&&Q.jsx(`p`,{className:`absolute left-4 bottom-3 text-sm text-white/80 pointer-events-none`,children:`Click a floor square to add or remove a box`})]}),Q.jsx(`div`,{className:`card mt-4 flex flex-wrap items-center gap-3`,children:f?Q.jsxs(Q.Fragment,{children:[Q.jsxs(`button`,{className:`btn-main`,onClick:()=>{m>=f.frames.length-1&&_(0),N(!D)},children:[D?Q.jsx(R,{size:18,"aria-hidden":!0}):Q.jsx(le,{size:18,"aria-hidden":!0}),D?`Pause`:`Play`]}),Q.jsxs(`button`,{className:`btn-ghost`,onClick:()=>{p(null),N(!1),_(0)},children:[Q.jsx(P,{size:16,"aria-hidden":!0}),`Change the task`]}),Q.jsx(`input`,{type:`range`,"aria-label":`Simulation step`,min:`0`,max:f.frames.length-1,value:m,onChange:e=>{N(!1),_(+e.target.value)},className:`flex-1 min-w-40 accent-leaf h-11`}),Q.jsxs(`label`,{className:`flex items-center gap-2 min-h-11`,children:[Q.jsx(`input`,{type:`checkbox`,className:`w-5 h-5 accent-leaf`,checked:b,onChange:e=>C(e.target.checked)}),`Fast`]})]}):Q.jsxs(`button`,{className:`btn-main`,disabled:!c.length,onClick:E,children:[Q.jsx(le,{size:18,"aria-hidden":!0}),`Start the robot`]})})]}),f?Q.jsxs(`section`,{className:`card`,children:[Q.jsx(`dl`,{className:`grid grid-cols-4 gap-2 text-center mb-4`,children:[[`${l(`drop`)}/${f.items.length}`,`delivered`],[l(`move`),`moves`],[l(`replan`),`replans`],[f.stats.collisions,`collisions`]].map(([e,t])=>Q.jsxs(`div`,{className:`rounded-xl bg-mist py-2 flex flex-col-reverse`,children:[Q.jsx(`dt`,{className:`text-xs text-soft`,children:t}),Q.jsx(`dd`,{className:`font-display font-bold text-xl`,children:e})]},t))}),Q.jsxs(`h2`,{className:`font-bold mb-2`,children:[`Robot report `,Q.jsxs(`span`,{className:`font-normal text-soft text-sm`,children:[`position (`,f.frames[m].pos.join(`, `),`)`]})]}),Q.jsx(`ol`,{ref:d,className:`space-y-1.5 text-sm h-[420px] overflow-auto pr-1`,children:g.map((e,t)=>Q.jsxs(`li`,{className:`flex gap-2`,children:[Q.jsx(`span`,{className:`w-2 h-2 rounded-full mt-1.5 shrink-0`,style:{background:sr[e.kind]}}),e.text]},t))})]}):Q.jsx(`section`,{className:`card`,children:Q.jsx(o,{label:`Foods to collect`,value:c,onChange:O,max:5,height:`max-h-[420px]`})})]})]})}export{cr as default};