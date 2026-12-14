// bob-site: serves the static files, and answers Range requests with 206.
// Workers static assets return the whole file for a Range request; Safari asks
// for video in ranges and waits for the full download when it gets a 200.
// The asset binding gives no Content-Length, so deploy-site.sh writes the size
// of every video to .site-sizes.json.
import SIZES from "../.site-sizes.json";

function slice(body, start, stop) {
  const reader = body.getReader();
  let pos = 0;
  return new ReadableStream({
    async pull(ctrl) {
      for (;;) {
        const { done, value } = await reader.read();
        if (done) { ctrl.close(); return; }
        const s = pos, e = pos + value.byteLength;
        pos = e;
        if (e <= start) continue;
        const a = Math.max(0, start - s), b = Math.min(value.byteLength, stop - s);
        if (b > a) ctrl.enqueue(value.subarray(a, b));
        if (e >= stop) { ctrl.close(); reader.cancel().catch(() => {}); }
        return;
      }
    },
    cancel(reason) { return reader.cancel(reason); },
  });
}

export default {
  async fetch(request, env, ctx) {
    // The site moved to bob.gistory.work; keep old links and printed QR codes working.
    const host = new URL(request.url).hostname;
    if (host === "bob.vehicledesign.studio") {
      const to = new URL(request.url); to.hostname = "bob.gistory.work"; to.protocol = "https:"; to.port = "";
      return Response.redirect(to.href, 301);
    }
    const path = decodeURIComponent(new URL(request.url).pathname);
    const size = SIZES[path];
    const range = request.headers.get("Range");
    const m = size && range && /^bytes=(\d*)-(\d*)$/.exec(range.trim());
    // Everything but a well-formed Range on a video goes straight to the asset,
    // untouched (re-wrapping the body slows full downloads).
    if (!m || (m[1] === "" && m[2] === "")) return env.ASSETS.fetch(request);
    // The edge cache answers Range natively, so a video is put there once in full
    // and later ranges come straight from it. Only the first request slices.
    const url = new URL(request.url); url.search = "?s=" + size;   // a new file gets a new cache entry
    const key = new Request(url.toString());
    const cache = caches.default;
    const hit = await cache.match(new Request(key.url, { headers: { Range: range } }));
    if (hit) return hit;

    const res = await env.ASSETS.fetch(new Request(new URL(request.url).origin + path));
    if (res.status !== 200 || !res.body) return res;

    const headers = new Headers(res.headers);
    headers.set("Accept-Ranges", "bytes");
    const [toClient, toCache] = res.body.tee();
    const full = new Headers(headers);
    full.set("Content-Length", String(size));
    full.set("Cache-Control", "public, max-age=86400");
    const fixedFull = new FixedLengthStream(size);
    toCache.pipeTo(fixedFull.writable).catch(() => {});
    ctx.waitUntil(cache.put(key, new Response(fixedFull.readable, { status: 200, headers: full })).catch(() => {}));

    let start, end;
    if (m[1] === "") { start = Math.max(0, size - Number(m[2])); end = size - 1; }
    else { start = Number(m[1]); end = m[2] === "" ? size - 1 : Math.min(Number(m[2]), size - 1); }
    if (start >= size || start > end) {
      toClient.cancel();
      return new Response(null, { status: 416, headers: { "Content-Range": `bytes */${size}` } });
    }

    const length = end - start + 1;
    headers.set("Content-Range", `bytes ${start}-${end}/${size}`);
    headers.set("Content-Length", String(length));
    const fixed = new FixedLengthStream(length);
    slice(toClient, start, end + 1).pipeTo(fixed.writable).catch(() => {});
    return new Response(fixed.readable, { status: 206, headers });
  },
};
