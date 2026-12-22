// Final pass: pigment pooling, paper tooth, bloom, deckled painted edge.
let _gl; function initPost() { const c = mk(W, H), g = c.getContext('webgl2', { preserveDrawingBuffer: true, antialias: false }); const sh = (t, s) => { const o = g.createShader(t); g.shaderSource(o, s); g.compileShader(o); if (!g.getShaderParameter(o, g.COMPILE_STATUS)) throw Error(g.getShaderInfoLog(o)); return o; };
  const p = g.createProgram(); g.attachShader(p, sh(g.VERTEX_SHADER, `#version 300 es
in vec2 a; out vec2 v; void main(){ v=a*.5+.5; gl_Position=vec4(a,0,1);} `)); g.attachShader(p, sh(g.FRAGMENT_SHADER, `#version 300 es
precision highp float; in vec2 v; out vec4 o; uniform sampler2D T,N; uniform float boil,fade,night; const vec2 R=vec2(${W}.,${H}.);
float lum(vec3 c){return dot(c,vec3(.3,.59,.11));}
void main(){ vec2 px=v*R; vec4 n1=texture(N,px/512.), n2=texture(N,px/1400.+.3), nb=texture(N,px/260.+boil*vec2(.37,.61));
 vec2 d=(n1.rg-.5)*3.2+(nb.rg-.5)*1.5; vec2 uv=(px+d)/R; vec3 c=texture(T,uv).rgb; vec3 b2=textureLod(T,uv,2.6).rgb,b5=textureLod(T,uv,5.).rgb,b6=textureLod(T,uv,6.3).rgb;
 float e=lum(b2)-lum(c); c*=1.-clamp(e*.55,0.,.22); c+= (c-b2)*.12;                       // pigment pools at edges
 float den=1.-lum(c); float g=n1.b-.5; c-= g*(.045+.10*den*(1.-den)*2.); c*=1.+(n2.g-.5)*.10;   // granulation, uneven wash
 vec3 bl=max(b5-.62,0.)*.5+max(b6-.6,0.)*.45; c=1.-(1.-c)*(1.-bl*vec3(1.,.9,.68)*.62);          // soft light bloom
 c=mix(vec3(lum(c)),c,1.04); c=pow(max(c,0.),vec3(.98,1.,1.04)); 
 vec2 q=v-.5; c*=1.-dot(q,q)*.42;
 float tooth=(n1.a-.5); vec3 paper=vec3(.955,.92,.845)*(1.+tooth*.05+(n2.r-.5)*.03);
 vec2 ed=min(px,R-px); float m=min(ed.x,ed.y)-20.-(texture(N,px/1500.).r-.5)*20.-(n1.g-.5)*5.; float k=smoothstep(-1.5,2.5,m); float pool=exp(-max(m,0.)*.16)*.16; c*=1.-pool; 
 c*=1.+tooth*.07; float f=smoothstep(0.,1.,clamp(fade*1.9-(n2.r*.55+n1.r*.35),0.,1.)); float rim=f*(1.-f)*4.; c=mix(c,paper,f)*(1.-rim*.06);
 o=vec4(mix(paper,c,k),1.); }`)); g.linkProgram(p); g.useProgram(p); g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), g.STATIC_DRAW); g.enableVertexAttribArray(0); g.bindAttribLocation(p, 0, 'a'); g.vertexAttribPointer(g.getAttribLocation(p, 'a'), 2, g.FLOAT, false, 0, 0);
  const n = 512, a = tileNoise(n, 8, 101, 5), b = tileNoise(n, 8, 202, 5), f = blurNoise(n, 1, 303), k = blurNoise(n, 2, 404), D = new Uint8Array(n * n * 4); const S = (x, m) => clamp((x - .5) * m + .5) * 255; for (let i = 0; i < n * n; i++) { D[i * 4] = S(a[i], 2.2); D[i * 4 + 1] = S(b[i], 2.2); D[i * 4 + 2] = S(f[i], 1.5); D[i * 4 + 3] = S(k[i], 2); }
  const tx = (u, wrap) => { const t = g.createTexture(); g.activeTexture(g.TEXTURE0 + u); g.bindTexture(g.TEXTURE_2D, t); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_S, wrap); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_WRAP_T, wrap); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.LINEAR_MIPMAP_LINEAR); return t; };
  tx(1, g.REPEAT); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, n, n, 0, g.RGBA, g.UNSIGNED_BYTE, D); g.generateMipmap(g.TEXTURE_2D); tx(0, g.CLAMP_TO_EDGE); g.uniform1i(g.getUniformLocation(p, 'T'), 0); g.uniform1i(g.getUniformLocation(p, 'N'), 1); g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL, true); g.viewport(0, 0, W, H); _gl = { c, g, p }; }
function post(src, o) { const { c, g, p } = _gl; g.activeTexture(g.TEXTURE0); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, src); g.generateMipmap(g.TEXTURE_2D); g.uniform1f(g.getUniformLocation(p, 'boil'), o.boil); g.uniform1f(g.getUniformLocation(p, 'fade'), o.fade || 0); g.drawArrays(g.TRIANGLES, 0, 3); return c; }
