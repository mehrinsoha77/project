const fs = require("node:fs");
const path = require("node:path");

// Short QR paths on the printed brief: /t/NN -> /today/<union> (codes in public/data/print/unions.json).
function unionCodes() {
  try {
    return JSON.parse(fs.readFileSync(path.join(__dirname, "public", "data", "print", "unions.json"), "utf8"));
  } catch {
    return [];
  }
}

const U = "(?<u>[a-z0-9-]+)";
const D = "(?<d>\\d{4}-\\d{2}-\\d{2})";

/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  images: { unoptimized: true },
  // The precomputed data in public/data is served as static files, so the app
  // runs with no backend (Vercel-only, or a laptop with no network).
  async headers() {
    return [
      {
        source: "/data/:path*",
        headers: [{ key: "Cache-Control", value: "public, max-age=3600" }],
      },
      {
        source: "/discover/sw.js",
        headers: [{ key: "Cache-Control", value: "no-cache" }, { key: "Service-Worker-Allowed", value: "/discover/" }],
      },
      {
        source: "/field-check/sw.js",
        headers: [{ key: "Cache-Control", value: "no-cache" }, { key: "Service-Worker-Allowed", value: "/field-check/" }],
      },
      {
        source: "/today/sw.js",
        headers: [{ key: "Cache-Control", value: "no-cache" }, { key: "Service-Worker-Allowed", value: "/today/" }],
      },
    ];
  },
  async redirects() {
    return [
      { source: "/about", destination: "/evidence", permanent: false },
      { source: "/discover", destination: "/discover/1", permanent: false },
      ...unionCodes().map((u) => ({ source: `/t/${u.code}`, destination: `/today/${u.slug}`, permanent: false })),
      // /f/NN: the brief's field-check QR -> Screen C for that union (static pages from scripts/gen_today.py).
      ...unionCodes().map((u) => ({ source: `/f/${u.code}`, destination: `/field-check/${u.slug}`, permanent: false })),
    ];
  },
  // /today is static HTML written by scripts/gen_today.py into public/today (U4). The share link
  // /today?u=<union>&d=<date> opens the pre-generated page for that union and pass.
  async rewrites() {
    const q = (key, value) => ({ type: "query", key, value });
    return {
      beforeFiles: [
        { source: "/today", has: [q("u", "(?<u>[a-z0-9-]+(,[a-z0-9-]+)+)")], destination: "/today/multi/index.html" },
        { source: "/today", has: [q("u", U), q("d", D), q("lang", "en")], destination: "/today/:u/:d/en/index.html" },
        { source: "/today", has: [q("u", U), q("d", D)], destination: "/today/:u/:d/index.html" },
        { source: "/today", has: [q("u", U), q("lang", "en")], destination: "/today/:u/en/index.html" },
        { source: "/today", has: [q("u", U)], destination: "/today/:u/index.html" },
        { source: "/today", destination: "/today/index.html" },
        { source: "/today/:u([a-z0-9-]+)/:d(\\d{4}-\\d{2}-\\d{2})/en", destination: "/today/:u/:d/en/index.html" },
        { source: "/today/:u([a-z0-9-]+)/:d(\\d{4}-\\d{2}-\\d{2})", destination: "/today/:u/:d/index.html" },
        { source: "/today/:u([a-z0-9-]+)/en", destination: "/today/:u/en/index.html" },
        { source: "/today/:u([a-z0-9-]+)", destination: "/today/:u/index.html" },
        { source: "/field-check", destination: "/field-check/index.html" },
        { source: "/field-check/:u([a-z0-9-]+)/en", destination: "/field-check/:u/en/index.html" },
        { source: "/field-check/:u([a-z0-9-]+)", destination: "/field-check/:u/index.html" },
      ],
    };
  },
};

module.exports = nextConfig;
