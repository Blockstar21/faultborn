// Late sun over the gorge: sky, haze, and two shadow maps, one sharp picture of the land drawn once and a small moving one for people.
import { T, clamp } from './geo.js'; import { U } from './mats.js';
const C = T.ShaderChunk; C.common += '\nfloat gSh=1.;\n'; // a headset draws straight to the eyes with no finishing pass, so the same film curve and grade go into every surface
C.tonemapping_pars_fragment = C.tonemapping_pars_fragment.replace(/vec3 CustomToneMapping\(\s*vec3 color\s*\)\s*\{\s*return color;\s*\}/, `vec3 CustomToneMapping( vec3 c ) { c*=toneMappingExposure; float l=dot(c,vec3(.3,.59,.11)); c=max(mix(vec3(l),c,1.10),vec3(0.)); vec3 x=c*.62; c=clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); c=mix(c,c*c*(3.-2.*c),.18); return mix(c*vec3(.94,1.,1.07),c*vec3(1.05,1.,.93),smoothstep(.05,.75,l)); }`);
 // how much sun reaches this spot, kept for skin and leaves
C.lights_fragment_begin = C.lights_fragment_begin.replace('directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowIntensity, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;', `
#if UNROLLED_LOOP_INDEX == 0
		if ( receiveShadow ) { float sh = getShadow( directionalShadowMap[ 0 ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowIntensity, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ 0 ] );
		float gp = 0.;
		#ifdef USE_FOG
			/* breaks in the cloud: slanting columns of real sunlight, dappled at the rim, that light the ground and whoever walks through */
			{ vec3 wq = cameraPosition + ( vec4( vFogP, 0. ) * viewMatrix ).xyz; for ( int k = 0; k < 2; k ++ ) { vec3 q = wq - uGap[ k ].xyz; q -= uFogDir * dot( q, uFogDir ); float dn = length( q ) / max( uGap[ k ].w, .01 ); if ( dn < 1.4 ) gp = max( gp, smoothstep( 1., .74, dn + ( textureLod( uFogN, q.xy * .13 + q.zz * .09 + uFogP.x * .003, 1. ).r - .5 ) * 1.1 ) ); } sh = max( sh, gp ); }
		#endif
		#if NUM_DIR_LIGHT_SHADOWS > 1
			DirectionalLightShadow s1 = directionalLightShadows[ 1 ]; sh = min( sh, getShadow( directionalShadowMap[ 1 ], s1.shadowMapSize, s1.shadowIntensity, s1.shadowBias, s1.shadowRadius, vDirectionalShadowCoord[ 1 ] ) );
		#endif
			directLight.color *= sh * ( 1. + .75 * gp ); gSh = sh; }
#endif`);
// haze pools low over the water, drifts, and glows toward the sun
const live = v => { v.clone = () => v; return v }; // every material reads the same values, so they can change while you play
export const HAZE = { uFogSun: { value: live(new T.Color()) }, uFogDir: { value: live(new T.Vector3(0, 1, 0)) }, uFogP: { value: live(new T.Vector2(0, 1)) }, uFogN: { value: null }, uLamp: { value: [0, 1, 2, 3].map(() => live(new T.Vector4(0, -99, 0, 0))) }, uGap: { value: [0, 1].map(() => live(new T.Vector4(0, -99, 0, 0))) } };
export const hazeNoise = t => { HAZE.uFogN.value = live(t); for (const k in T.ShaderLib) if (T.ShaderLib[k].uniforms.uFogN) T.ShaderLib[k].uniforms.uFogN.value = t };
// the four lanterns nearest you light what stands near them, worked out at each corner so it costs next to nothing
C.fog_pars_vertex = `#ifdef USE_FOG
 varying vec3 vFogP;
#ifdef STANDARD
 varying float vLampL; uniform vec4 uLamp[4];
#endif
#endif`; C.fog_vertex = `#ifdef USE_FOG
 vFogP = mvPosition.xyz;
#ifdef STANDARD
 vLampL=0.; { vec3 nn=normalize(transformedNormal); for(int i=0;i<4;i++){ vec3 l=(viewMatrix*vec4(uLamp[i].xyz,1.)).xyz-mvPosition.xyz; float d2=dot(l,l); vLampL+=uLamp[i].w*max(dot(nn,l)*inversesqrt(d2+.01)*.82+.18,0.)/(1.+d2*.42)*smoothstep(130.,25.,d2); } }
#endif
#endif`;
C.lights_fragment_end += `
#if defined(USE_FOG) && defined(STANDARD)
 reflectedLight.directDiffuse+=vLampL*vec3(1.,.56,.24)*BRDF_Lambert(material.diffuseColor);
#endif
`;
C.fog_pars_fragment = '#ifdef USE_FOG\n#ifdef STANDARD\n varying float vLampL;\n#endif\n uniform vec3 fogColor; varying vec3 vFogP; uniform float fogDensity; uniform vec2 uFogP; uniform vec3 uFogSun, uFogDir; uniform sampler2D uFogN;\n#ifdef STANDARD\n uniform vec4 uGap[2];\n#endif\n#endif';
C.fog_fragment = `#ifdef USE_FOG
 { float fd=length(vFogP); vec3 dv=vFogP/max(fd,.001); vec3 wd=(vec4(dv,0.)*viewMatrix).xyz; vec3 wp=cameraPosition+wd*fd; float hf=exp(-max(wp.y+1.5,0.)*.16)*.75+exp(-max(cameraPosition.y+1.5,0.)*.16)*.25; float n=texture2D(uFogN,wp.xz*.017+vec2(uFogP.x*.006,uFogP.x*.003)).r*.6+texture2D(uFogN,wp.zx*.043-vec2(uFogP.x*.011,0.)).g*.4; float dn=fogDensity*(.55+uFogP.y*hf*(.4+2.2*smoothstep(.30,.72,n))); float ff=1.-exp(-dn*fd-fogDensity*fogDensity*fd*fd*.35); float s=pow(max(dot(wd,uFogDir),0.),5.); gl_FragColor.rgb=mix(gl_FragColor.rgb,mix(fogColor,uFogSun,s*.8),ff); }
#endif`;
for (const k of ['standard', 'physical', 'basic', 'lambert', 'phong', 'sprite', 'points']) if (T.ShaderLib[k]) Object.assign(T.ShaderLib[k].uniforms, HAZE);
export const TIMES = { gold: { dir: [-.40, .52, .74], sun: '#ffc892', k: 7.2, zen: '#2f5c98', hor: '#efbd8c', gnd: '#3a3c44', fog: '#8c9db0', fsun: '#ffc489', amb: 1.46, cl: .46, dens: .0043, exp: 1.42, low: 1.35, ev: .16 },
  // a chapter's own weather: hard rain at midday, first sun above the cloud, a night indoors by firelight, and a white winter morning
  rain: { dir: [-.40, .62, .58], sun: '#cfd6d8', k: 2.3, zen: '#4b5a62', hor: '#8b989c', gnd: '#262c2e', fog: '#66747a', fsun: '#87949a', amb: 1.35, cl: 1.0, dens: .0052, exp: 1.24, low: 1.5, ev: .96 },
  high: { dir: [-.62, .34, .58], sun: '#ffd0a0', k: 6.6, zen: '#3a6cb4', hor: '#f6c3a0', gnd: '#8d8ea6', fog: '#b6bcd4', fsun: '#ffcf9c', amb: 1.40, cl: .26, dens: .0034, exp: 1.30, low: .5, ev: .72 },
  kiln: { dir: [.16, .96, .22], sun: '#9fb8e6', k: 1.5, zen: '#141c2e', hor: '#a8653a', gnd: '#3c2415', fog: '#2c1d18', fsun: '#7a4626', amb: 1.25, cl: .35, dens: .0062, exp: 1.62, low: .9, ev: .55 },
  frost: { dir: [-.66, .40, -.40], sun: '#ffd9b4', k: 4.4, zen: '#5f82b8', hor: '#dcc6c4', gnd: '#8b95a8', fog: '#a9b6c9', fsun: '#f0cbb0', amb: 1.12, cl: .50, dens: .0070, exp: .98, low: 1.2, ev: .80 },
  spring: { dir: [-.66, .40, -.40], sun: '#ffd79c', k: 7.0, zen: '#4a82c6', hor: '#f4d2a4', gnd: '#5d6a48', fog: '#bccac4', fsun: '#ffdca6', amb: 1.30, cl: .34, dens: .0030, exp: 1.12, low: 1.0, ev: .60 } };
const V = `varying vec3 vD; void main(){ vD=normalize(position); vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.); gl_Position=p.xyww; }`;
const F = `
#ifdef LOW
#define OC 3
#else
#define OC 5
#endif
varying vec3 vD; uniform vec3 uZ,uH,uG,uS,uC,uFg; uniform vec3 uSun; uniform float uCl,uT,uEnv,uEv;
float h(vec2 p){ p=fract(p*vec2(123.34,345.45)); p+=dot(p,p+34.345); return fract(p.x*p.y); } float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
float fb(vec2 p){ float s=0.,a=.5; for(int i=0;i<OC;i++){ s+=a*n(p); p=mat2(1.6,1.2,-1.2,1.6)*p+vec2(3.1,1.7); a*=.5; } return s/(1.-a*2.+.03125*2.); }
float bi(vec2 p){ float s=0.,a=.5; for(int i=0;i<OC-1;i++){ float q=n(p)*2.-1.; s+=a*(1.-sqrt(q*q+.02)); p=mat2(1.7,1.1,-1.1,1.7)*p+vec2(5.2,1.3); a*=.5; } return s; }
float cl(vec2 p){ vec2 w=vec2(n(p*1.1+3.),n(p*1.1+8.))-.5; return fb(p*.95+w*.8)*.70+bi(p*2.1+w)*.29; }
void main(){ vec3 d=normalize(vD); float y=d.y; float t=pow(clamp(y,0.,1.),.52); float sd=max(dot(d,uSun),0.), az=clamp(dot(normalize(d.xz+vec2(1e-3,2e-3)),normalize(uSun.xz))*.5+.5,0.,1.); vec3 hz=mix(uH*vec3(.56,.74,.90),uH*1.15,pow(az,1.6)); vec3 zc=uZ;
#ifndef ENV
 zc=mix(mix(vec3(.070,.080,.145),vec3(.128,.104,.180),pow(az,1.4)*.8),uZ,uEv); /* overhead it is already evening: slate and violet, not noon blue */
#endif
 vec3 c=mix(hz,zc,t); c=mix(c,c*vec3(1.10,.88,.98)+vec3(.030,.006,.018),smoothstep(.0,.5,t)*smoothstep(1.,.5,t)*.8); c+=uS*(pow(sd,6.)*.22+pow(sd,60.)*.55); 
#ifdef ENV
 if(y>.01){ vec2 q=d.xz/(y+.14)*.85+uT*.0028; float f=fb(q*vec2(.8,1.5)+fb(q*.7)*.7), g=fb(q*3.4+7.); float cv=smoothstep(1.-uCl*.80-.10,1.-uCl*.30+.14,f*.80+g*.30+.10); float lit=fb(q*vec2(.8,1.5)+uSun.xz*.22+fb(q*.7)*.7); float th=smoothstep(.05,.55,f-lit*.55+.1); vec3 cc=mix(mix(uZ*.9,uC*.66,.6),uC*1.25,1.-th*.85)*mix(.72,1.15,pow(az,1.3))+uS*pow(sd,3.)*.40; c=mix(c,cc,cv*smoothstep(.015,.22,y)*.92); }
#else
 if(y>.01){ vec2 S=normalize(uSun.xz); vec2 q=d.xz/(y+.16)+uT*vec2(.0030,.0012); float edge=smoothstep(.02,.20,y);
  vec2 w=vec2(dot(q,vec2(.86,.5)),dot(q,vec2(-.5,.86))); float ci=fb(vec2(w.x*.55+fb(q*.6)*1.3,w.y*3.1+fb(q*.9+4.)*1.1)); ci=smoothstep(.50,.86,ci)*smoothstep(.35,.62,fb(q*.42+9.)); vec3 cic=mix(uC*1.05,vec3(1.25,.80,.62),.35*az); c=mix(c,cic,ci*.55*edge);
  float a=cl(q), b=cl(q+S*.16), cov=1.-uCl; float dn=smoothstep(cov+.00,cov+.20,a); float lt=clamp(.42+(a-b)*4.2,0.,1.); float core=smoothstep(cov+.10,cov+.42,a); vec3 sh=mix(zc*1.25+vec3(.045,.030,.055),vec3(.50,.40,.46),.55*az+.15), li=uC*mix(1.05,1.55,az); vec3 cc=mix(sh,li,lt*(1.-core*.45)); cc+=uS*(pow(sd,8.)*.9*(1.-core)+pow(sd,2.)*.10)*dn; cc=mix(cc,hz*1.02,smoothstep(.34,.04,y)*.62); c=mix(c,cc,dn*edge*.96); }
#endif
 // far ridges, one behind another
 vec2 dd=normalize(d.xz+vec2(1e-4,2e-4)); vec3 mist=mix(uFg*.54,uH*.60,.12+.48*pow(az,1.6)); /* walked round a circle, so the ridges meet up all the way round; mist lies in the valleys between them */
 for(int i=0;i<3;i++){ float k=float(i); vec2 a=dd*(2.2+k*1.4)+k*vec2(17.,9.); float r=(.150-.045*k)*(.45+fb(a)*1.05)+.022*n(a*9.); float m=smoothstep(.003,-.003,y-r); vec3 rc=mix(mix(hz,uZ,.25)*.62,uFg*.40,k*.36)*(1.-.16*k);
#ifndef ENV
 rc=mix(rc,mist,smoothstep(.150-.048*k,-.015-.01*k,y)*(.72+.12*k));
#endif
 c=mix(c,rc,m*(1.-uEnv*.4)); }

#ifdef ENV
 c=mix(c,uG,smoothstep(.0,-.10,y));
#else
 c=mix(c,mist*.86,smoothstep(.0,-.12,y));
#endif
 c+=uS*smoothstep(.99955,.99982,sd)*24.*step(0.,y)*(1.-uEnv)+uS*uEnv*smoothstep(.995,.999,sd)*3.; gl_FragColor=vec4(c,1.);
#ifndef ENV
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
#endif
}`;
export class Sky {
  constructor(scene, renderer) { this.scene = scene; this.r = renderer; const c = () => ({ value: new T.Color() }); this.u = { uZ: c(), uH: c(), uG: c(), uS: c(), uC: c(), uFg: c(), uSun: { value: new T.Vector3() }, uCl: { value: .4 }, uT: { value: 0 }, uEnv: { value: 0 }, uEv: { value: .16 } }; const g = new T.SphereGeometry(1, 40, 24);
    this.m = new T.Mesh(g, new T.ShaderMaterial({ vertexShader: V, fragmentShader: F, uniforms: this.u, side: T.BackSide, depthWrite: false, fog: false })); this.m.frustumCulled = false; this.m.renderOrder = -10; scene.add(this.m); this.es = new T.Scene(); this.es.add(new T.Mesh(g, new T.ShaderMaterial({ vertexShader: V, fragmentShader: '#define ENV\n' + F, uniforms: this.u, side: T.BackSide, depthWrite: false }))); this.pm = new T.PMREMGenerator(renderer);
    this.sun = new T.DirectionalLight('#fff', 3); this.mov = new T.DirectionalLight('#000', 1e-6); for (const l of [this.sun, this.mov]) { l.castShadow = true; scene.add(l, l.target) } this.sun.shadow.autoUpdate = false; this.fill = new T.HemisphereLight('#fff', '#888', .3); scene.add(this.fill); scene.fog = new T.FogExp2('#ccc', .001); this.dir = this.u.uSun.value; this.a = new T.Vector3(); this.b = new T.Vector3(); this.up = new T.Vector3(0, 1, 0) }
  quality(big, small) { if (big <= 2048) { this.m.material.defines = { LOW: 1 }; this.m.material.needsUpdate = true } for (const [l, px] of [[this.sun, big], [this.mov, small]]) { const s = l.shadow; s.mapSize.set(px, px); if (s.map) { s.map.dispose(); s.map = null } } this.sun.shadow.bias = -.0006; this.sun.shadow.normalBias = .10; this.sun.shadow.radius = 2.2; this.mov.shadow.bias = -.0006; this.mov.shadow.normalBias = .02; this.mov.shadow.radius = 2 }
  set(name) { this.now = name; const t = this.t = TIMES[name], u = this.u; u.uSun.value.set(...t.dir).normalize(); u.uZ.value.set(t.zen); u.uH.value.set(t.hor); u.uG.value.set(t.gnd); u.uS.value.set(t.sun); u.uFg.value.set(t.fog); u.uC.value.set('#ffffff').lerp(new T.Color(t.sun), .40); u.uCl.value = t.cl; u.uEv.value = t.ev; this.sun.color.set(t.sun); this.sun.intensity = t.k; this.fill.color.set(t.zen).lerp(new T.Color(t.hor), .30); this.fill.groundColor.set('#4a4a3c'); this.fill.intensity = 1.55 * t.amb; const f = this.scene.fog; f.color.set(t.fog); f.density = t.dens; HAZE.uFogSun.value.set(t.fsun); HAZE.uFogDir.value.copy(this.dir); HAZE.uFogP.value.y = t.low; u.uEnv.value = 1; const rt = this.pm.fromScene(this.es, .008, .1, 10); u.uEnv.value = 0; if (this.rt) this.rt.dispose(); this.rt = rt; this.scene.environment = rt.texture; this.scene.environmentIntensity = 1.1 * t.amb; this.r.toneMappingExposure = t.exp }
  box(l, p, rx, ry, far) { const c = l.shadow.camera; c.left = -rx; c.right = rx; c.top = ry; c.bottom = -ry; c.near = 1; c.far = far; c.updateProjectionMatrix(); const tx = rx * 2 / l.shadow.mapSize.x, ty = ry * 2 / l.shadow.mapSize.y; this.a.crossVectors(this.dir, this.up).normalize(); this.b.crossVectors(this.a, this.dir).normalize(); const u = Math.round(p.dot(this.a) / tx) * tx - p.dot(this.a), v = Math.round(p.dot(this.b) / ty) * ty - p.dot(this.b); l.target.position.copy(p).addScaledVector(this.a, u).addScaledVector(this.b, v); l.position.copy(l.target.position).addScaledVector(this.dir, far * .5); l.target.updateMatrixWorld(); l.updateMatrixWorld() }
  land(b) { b = this.bx = b === undefined ? this.bx : b; b ? this.box(this.sun, new T.Vector3(...b.c), b.rx, b.ry, b.far) : this.box(this.sun, new T.Vector3(10, 8, -56), 92, 74, 330); this.sun.shadow.needsUpdate = true }
  follow(p, r, dt) { this.u.uT.value += dt; HAZE.uFogP.value.x = this.u.uT.value; this.box(this.mov, p, r, r, 150) }
}
