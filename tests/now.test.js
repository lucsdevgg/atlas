// Plain-node tests for api/now.js: node tests/now.test.js
"use strict";
const assert = require("assert");
const { buildNow, validTimeZone } = require("../api/now.js");

const fixed = new Date("2026-12-23T23:13:19.000Z");

// Explicit IANA zone wins; offset is computed from tz rules, not typed.
let r = buildNow({ now: fixed, tzParam: "America/Campo_Grande", country: "BR" });
assert.strictEqual(r.timezone, "America/Campo_Grande");
assert.strictEqual(r.timezone_source, "query");
assert.strictEqual(r.date, "2026-12-23");
assert.strictEqual(r.time, "19:13:19");
assert.strictEqual(r.utc_offset, "-04:00");
assert.strictEqual(r.iso_local, "2026-12-23T19:13:19-04:00");
assert.strictEqual(r.country, "BR");
assert.strictEqual(r.now_utc, "2026-12-23T23:13:19.000Z");

// Platform header is used when no tz is passed.
r = buildNow({ now: fixed, headerTz: "Europe/Lisbon", country: "PT" });
assert.strictEqual(r.timezone, "Europe/Lisbon");
assert.strictEqual(r.timezone_source, "platform-geolocation");

// Invalid tz never guesses: UTC fallback, clearly labeled.
r = buildNow({ now: fixed, tzParam: "Mars/Olympus", headerTz: "not-a-zone" });
assert.strictEqual(r.timezone, "UTC");
assert.strictEqual(r.timezone_source, "fallback-utc");
assert.strictEqual(r.utc_offset, "+00:00");

// DST is honored by the tz database (New York: EST in Dec, EDT in Jul).
assert.strictEqual(buildNow({ now: fixed, tzParam: "America/New_York" }).utc_offset, "-05:00");
assert.strictEqual(
  buildNow({ now: new Date("2026-07-01T12:00:00Z"), tzParam: "America/New_York" }).utc_offset,
  "-04:00");

// Country is a bare ISO code or null; nothing precise ever leaks.
assert.strictEqual(buildNow({ now: fixed, country: "Brazil" }).country, null);
assert.strictEqual(buildNow({ now: fixed }).country, null);
assert.strictEqual(validTimeZone(""), null);
assert.strictEqual(validTimeZone("UTC"), "UTC");

console.log("api/now tests passed");
