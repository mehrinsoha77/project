/* /discover offline cache (Module 8). On install it caches both booth screens and every static file their HTML,
   inline payload and CSS refer to (JS chunks, CSS, fonts, the two images), so a laptop that opened /discover once
   keeps working with no network. Pages: cache first, refreshed in the background. */
const CACHE = "nadinet-discover-v1";
const PAGES = ["/discover/1", "/discover/2"];

async function precache() {
  const c = await caches.open(CACHE);
  const urls = new Set();
  for (const p of PAGES) {
    const r = await fetch(p, { cache: "no-cache" });
    if (!r.ok) throw new Error(p + " " + r.status);
    const html = await r.clone().text();
    await c.put(p, r);
    for (const m of html.matchAll(/(?:src|href)="(\/[^"#?]+)"/g)) urls.add(m[1]);
    for (const m of html.matchAll(/static\/(?:chunks|css|media)\/[^"'\\\s)]+/g)) urls.add("/_next/" + m[0]);
  }
  for (const u of [...urls]) {
    if (!u.endsWith(".css")) continue;
    const r = await fetch(u);
    if (!r.ok) continue;
    for (const m of (await r.clone().text()).matchAll(/url\((\/[^)"']+)\)/g)) urls.add(m[1]);
  }
  await Promise.all([...urls].filter((u) => !PAGES.includes(u) && !u.startsWith("/discover/sw")).map((u) =>
    fetch(u).then((r) => (r.ok ? c.put(u, r) : null)).catch(() => null)));
}

self.addEventListener("install", (e) => e.waitUntil(precache().then(() => self.skipWaiting())));
self.addEventListener("activate", (e) => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k.startsWith("nadinet-discover-") && k !== CACHE) await caches.delete(k);
  await self.clients.claim();
})()));

self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET") return;
  const u = new URL(req.url);
  if (u.origin !== self.location.origin || u.searchParams.has("_rsc")) return;
  const nav = req.mode === "navigate";
  const key = nav ? u.pathname : u.pathname + u.search;
  e.respondWith((async () => {
    const c = await caches.open(CACHE);
    const hit = await c.match(key);
    const net = fetch(req).then((r) => {
      if (r.ok && r.type === "basic") c.put(key, r.clone());
      return r;
    });
    if (hit) {
      e.waitUntil(net.catch(() => null));
      return hit;
    }
    return net.catch(async () => (await c.match(key, { ignoreSearch: true })) || Response.error());
  })());
});
