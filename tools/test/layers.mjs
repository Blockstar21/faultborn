import fs from 'fs';
// LAYERS=1: the newer way a headset hands over its screen (a projection layer made of textures), which is what current Quest browsers offer. Must load before the game does.
if (process.env.LAYERS === '1') globalThis.XRWebGLBinding = class { constructor(s, gl) { this.gl = gl } createProjectionLayer(o) { return globalThis.__layer(this.gl, o) } getViewSubImage(p, v) { return p.view(v) } };
// KEEP=file: start with progress and settings saved earlier
if (process.env.KEEP) globalThis.__keep = JSON.parse(fs.readFileSync(process.env.KEEP, 'utf8'));
