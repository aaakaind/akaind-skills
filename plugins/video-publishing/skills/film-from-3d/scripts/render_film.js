#!/usr/bin/env node
/* Render a shot list from a browser 3D scene, one MP4 per shot.

   The page must provide window.__film = {
     setup(),                    // async: load assets, stop the live loop
     shots: [{ name, frames }],
     init(name),                 // reset the scene to the start of a shot
     frame(i, quality)           // draw frame i, return a JPEG data URL
   }
   node render_film.js film.html out/ [--shots a,b] [--preview] [--size 1440] [--gpu] [--channel msedge]
   --preview writes first, middle and last frames as JPEGs instead of video.
   Needs: playwright, a Chromium-based browser, ffmpeg on PATH. */
const { spawn } = require('child_process');
const { once } = require('events');
const fs = require('fs');
const path = require('path');
const { pathToFileURL } = require('url');
const { chromium } = require('playwright');

const FPS = 30, args = process.argv.slice(2);
const opt = (n) => { const i = args.indexOf('--' + n); return i < 0 ? null : args.splice(i, 2)[1]; };
const flag = (n) => { const i = args.indexOf('--' + n); return i >= 0 && !!args.splice(i, 1); };
const only = opt('shots')?.split(','), size = Number(opt('size') || 1440), channel = opt('channel') || undefined;
const preview = flag('preview'), gpu = flag('gpu');
const [html, outDir] = args;

async function encode(file, frames, grab) {
  const part = file.replace(/\.mp4$/, '.part.mp4'); // a crash never leaves a clip that looks finished
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'fast', '-crf', '15', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', part],
    { stdio: ['pipe', 'inherit', 'inherit'] });
  const closed = once(ff, 'close');
  closed.catch(() => {});
  ff.stdin.on('error', () => {});
  try {
    for (let i = 0; i < frames && ff.exitCode === null; i++) {
      if (!ff.stdin.write(await grab(i))) await Promise.race([once(ff.stdin, 'drain'), closed]);
    }
  } catch (e) { ff.kill(); throw e; }
  ff.stdin.end();
  const [code] = await closed;
  if (code !== 0) throw new Error('ffmpeg exited with ' + code);
  fs.renameSync(part, file);
}

async function main() {
  if (!html || !outDir) throw new Error('usage: render_film.js film.html out/ [--shots a,b] [--preview] [--size N] [--gpu] [--channel name]');
  fs.mkdirSync(outDir, { recursive: true });
  // On a machine with a GPU, a visible window is the reliable way to get hardware WebGL.
  const browser = await chromium.launch({ channel, headless: !gpu, args: ['--ignore-gpu-blocklist', '--disable-background-timer-throttling'] });
  try {
    const page = await browser.newPage({ viewport: { width: size / 2, height: size / 2 }, deviceScaleFactor: 2 });
    const errors = [];
    page.on('pageerror', (e) => errors.push(e.message));
    await page.route('**/*', (r) => (/^(file|data|blob):/.test(r.request().url()) ? r.continue() : r.abort())); // offline = repeatable
    await page.goto(pathToFileURL(html).href);
    console.log('WebGL:', await page.evaluate(() => {
      const gl = document.createElement('canvas').getContext('webgl2');
      const x = gl?.getExtension('WEBGL_debug_renderer_info');
      return gl ? gl.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : gl.RENDERER) : 'none';
    }));
    await page.evaluate(() => window.__film.setup());
    const all = await page.evaluate(() => window.__film.shots.map(({ name, frames }) => ({ name, frames })));
    const unknown = (only || []).filter((n) => !all.some((s) => s.name === n));
    if (unknown.length) throw new Error('no such shot: ' + unknown.join(', '));
    const grab = async (i) => {
      const url = await page.evaluate((i) => window.__film.frame(i, 0.94), i);
      if (errors.length) throw new Error('page error: ' + errors[0]);
      return Buffer.from(url.split(',')[1], 'base64');
    };
    for (const [n, shot] of all.entries()) {
      if (only && !only.includes(shot.name)) continue;
      const base = path.join(outDir, `${String(n + 1).padStart(2, '0')}-${shot.name}`);
      if (preview) {
        for (const i of new Set([0, shot.frames >> 1, shot.frames - 1])) {
          await page.evaluate((s) => window.__film.init(s), shot.name);
          fs.writeFileSync(`${base}-${String(i).padStart(4, '0')}.jpg`, await grab(i));
        }
        console.log('preview', shot.name);
        continue;
      }
      if (fs.existsSync(base + '.mp4')) { console.log('exists, skipped:', shot.name); continue; }
      const t0 = Date.now();
      await page.evaluate((s) => window.__film.init(s), shot.name);
      await encode(base + '.mp4', shot.frames, grab);
      console.log(`${shot.name}: ${shot.frames} frames, ${((Date.now() - t0) / shot.frames).toFixed(0)} ms each`);
    }
  } finally {
    await browser.close();
  }
}
main().catch((e) => { console.error(e.message); process.exit(1); });
