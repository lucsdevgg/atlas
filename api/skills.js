// Public read-only marketplace feed for the marketplace integration.
// GET /api/skills -> { skills: [{ slug, name, description, version,
// package_url, updated_at }] }
// All 65 catalog entries are listed; see scripts/build_marketplace_catalog.py.

"use strict";

const data = require("./_skills-data.js");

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
  const body = JSON.stringify({ skills: data.skills }, null, 2) + "\n";
  res.setHeader("Content-Type", "application/json; charset=utf-8");
  res.setHeader("Cache-Control", "public, max-age=3600, stale-while-revalidate=86400");
  res.status(200).send(req.method === "HEAD" ? "" : body);
}

module.exports = handler;
module.exports.skills = data.skills;
