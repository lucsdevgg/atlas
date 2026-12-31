// Public read-only skill package download for the marketplace integration.
// GET /api/skills/<slug>.zip -> zip containing <slug>/SKILL.md
// (plus optional references/, assets/ or scripts/ from the canonical skill).

"use strict";

const data = require("../_skills-data.js");

function slugFromRequest(req) {
  const querySlug = req.query && req.query.slug;
  if (typeof querySlug === "string" && querySlug) return querySlug;
  const url = new URL(req.url || "/", "https://atlas-lg.vercel.app");
  const last = url.pathname.split("/").filter(Boolean).pop() || "";
  try { return decodeURIComponent(last); } catch { return ""; }
}

function handler(req, res) {
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("X-Content-Type-Options", "nosniff");
  res.setHeader("Access-Control-Allow-Methods", "GET, HEAD, OPTIONS");
  if (req.method === "OPTIONS") {
    res.status(204).send("");
    return;
  }
  if (req.method !== "GET" && req.method !== "HEAD") {
    res.setHeader("Allow", "GET, HEAD, OPTIONS");
    res.status(405).send(JSON.stringify({ error: "method_not_allowed" }) + "\n");
    return;
  }
  const requested = slugFromRequest(req);
  const slug = requested.endsWith(".zip") ? requested.slice(0, -4) : requested;
  const pkg = Object.prototype.hasOwnProperty.call(data.packages, slug)
    ? data.packages[slug]
    : null;
  if (!pkg) {
    res.setHeader("Content-Type", "application/json; charset=utf-8");
    res.status(404).send(JSON.stringify({ error: "skill_not_found", slug }) + "\n");
    return;
  }
  const body = Buffer.from(pkg.base64, "base64");
  res.setHeader("Content-Type", "application/zip");
  res.setHeader("Content-Disposition", `attachment; filename="${slug}.zip"`);
  res.setHeader("Content-Length", String(body.length));
  res.setHeader("ETag", `\"${pkg.sha256}\"`);
  res.setHeader("Cache-Control", "public, max-age=3600, stale-while-revalidate=86400");
  res.status(200).send(req.method === "HEAD" ? "" : body);
}

module.exports = handler;
module.exports.slugFromRequest = slugFromRequest;
