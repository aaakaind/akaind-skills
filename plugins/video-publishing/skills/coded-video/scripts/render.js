#!/usr/bin/env node
/* Render an animation page to MP4, one exact frame at a time.

   The page must provide: window.__ready (promise), window.__frame(t), <canvas id="c">
   It receives:           window.__RENDER, window.__TL (timeline), window.__LAYOUT ("16x9" | "9x16")

   node render.js page.html timeline.json out.mp4 [--layout 9x16] [--audio mix.wav]
   node render.js page.html timeline.json out/still --stills 0,2.5,7
   Needs: playwright with Chromium, and ffmpeg on PATH. */
const { spawn } = require('child_process');
const { once } = require('events');
const fs = require('fs');
const { pathToFileURL } = require('url');
const { chromium } = require('playwright');

const args = process.argv.slice(2);
const opt = (name) => { const i = args.indexOf('--' + name); return i < 0 ? null : args.splice(i, 2)[1]; };
const layout = opt('layout') || '16x9', audio = opt('audio'), stills = opt('stills');
const [html, timelinePath, out] = args;

async function main() {
  if (!out || !['16x9', '9x16'].includes(layout)) throw new Error('usage: render.js page.html timeline.json out [--layout 16x9|9x16] [--audio f] [--stills t,t]');
  const TL = JSON.parse(fs.readFileSync(timelinePath, 'utf8'));
  const [width, height] = layout === '9x16' ? [1080, 1920] : [1920, 1080];
  const browser = await chromium.launch({ args: ['--force-color-profile=srgb'] });
  try {
    const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
    const errors = [];
    page.on('pageerror', (e) => errors.push(e.message));
    await page.addInitScript(([tl, l]) => { window.__RENDER = true; window.__TL = tl; window.__LAYOUT = l; }, [TL, layout]);
    await page.goto(pathToFileURL(html).href);
    await page.evaluate(() => window.__ready);
    const grab = async (t) => {
      const data = await page.evaluate((t) => { window.__frame(t); return document.getElementById('c').toDataURL('image/jpeg', 0.94); }, t);
      if (errors.length) throw new Error('page error: ' + errors[0]);
      return Buffer.from(data.split(',')[1], 'base64');
    };
    if (stills) {
      for (const t of stills.split(',').map(Number)) {
        const f = `${out}-${layout}-${t.toFixed(2)}s.jpg`;
        fs.writeFileSync(f, await grab(t));
        console.log(f);
      }
      return;
    }
    const frames = Math.ceil(TL.duration * TL.fps);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(TL.fps), '-c:v', 'mjpeg', '-i', '-',
      ...(audio ? ['-i', audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k'] : []),
      '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out],
      { stdio: ['pipe', 'inherit', 'inherit'] });
    const closed = once(ff, 'close');
    closed.catch(() => {});
    ff.stdin.on('error', () => {}); // a dead ffmpeg is reported by its exit code below
    for (let f = 0; f < frames && ff.exitCode === null; f++) {
      if (!ff.stdin.write(await grab(f / TL.fps))) await Promise.race([once(ff.stdin, 'drain'), closed]);
      if (f % (TL.fps * 5) === 0) console.log(`${f}/${frames}`);
    }
    ff.stdin.end();
    const [code] = await closed;
    if (code !== 0) throw new Error('ffmpeg exited with ' + code);
    console.log(`${out}: ${frames} frames, ${layout}`);
  } finally {
    await browser.close();
  }
}
main().catch((e) => { console.error(e.message); process.exit(1); });
