// ATLAS real-time clock for web agents that do not know the date/time.
//
// GET /api/now                  -> JSON, timezone and country from the
//                                  platform's coarse IP geolocation of the
//                                  requester (see below).
// GET /api/now?tz=America/Sao_Paulo -> JSON in that IANA timezone.
// GET /api/now?format=text      -> one plain-text line for weak parsers.
//
// What "country" means: the ISO country code the platform derives from
// the IP address that made this request. That is the requester — for a
// web agent, typically its host/datacenter — NOT necessarily the human
// user. Never present it as the user's country.
// Privacy: only that country code and IANA timezone are reflected back.
// No city, coordinates, IP or any precise location is read, returned or
// logged by this handler.
// Freshness: Cache-Control no-store; every response is computed at request
// time from the server clock. Nothing here is a fixed string that ages.

"use strict";

function validTimeZone(tz) {
  if (!tz || typeof tz !== "string" || tz.length > 64) return null;
  try {
    return new Intl.DateTimeFormat("en-US", { timeZone: tz }).resolvedOptions().timeZone;
  } catch {
    return null;
  }
}

function partsInZone(date, timeZone) {
  const fmt = new Intl.DateTimeFormat("en-CA", {
    timeZone,
    year: "numeric", month: "2-digit", day: "2-digit",
    hour: "2-digit", minute: "2-digit", second: "2-digit",
    hourCycle: "h23", weekday: "long", timeZoneName: "longOffset",
  });
  const parts = {};
  for (const p of fmt.formatToParts(date)) parts[p.type] = p.value;
  return parts;
}

function offsetMinutes(date, timeZone) {
  // Wall-clock in the zone, reinterpreted as UTC, minus the real instant.
  const p = partsInZone(date, timeZone);
  const asUtc = Date.UTC(+p.year, +p.month - 1, +p.day, +p.hour, +p.minute, +p.second);
  return Math.round((asUtc - Math.floor(date.getTime() / 1000) * 1000) / 60000);
}

function formatOffset(minutes) {
  const sign = minutes < 0 ? "-" : "+";
  const abs = Math.abs(minutes);
  const hh = String(Math.floor(abs / 60)).padStart(2, "0");
  const mm = String(abs % 60).padStart(2, "0");
  return `${sign}${hh}:${mm}`;
}

function buildNow({ now = new Date(), tzParam = null, headerTz = null, country = null } = {}) {
  const requested = validTimeZone(tzParam);
  const detected = requested ? null : validTimeZone(headerTz);
  const timeZone = requested || detected || "UTC";
  const source = requested ? "query" : detected ? "platform-geolocation" : "fallback-utc";
  const p = partsInZone(now, timeZone);
  const offset = formatOffset(offsetMinutes(now, timeZone));
  const date = `${p.year}-${p.month}-${p.day}`;
  const time = `${p.hour}:${p.minute}:${p.second}`;
  return {
    now_utc: now.toISOString(),
    unix_ms: now.getTime(),
    date,
    time,
    weekday: p.weekday,
    timezone: timeZone,
    utc_offset: offset,
    iso_local: `${date}T${time}${offset}`,
    country: country && /^[A-Z]{2}$/.test(country) ? country : null,
    timezone_source: source,
    clock_source: "server clock at request time; IANA timezone rules via Intl",
    note: "Computed live on every request. country is the ISO code derived from the requester's IP (for a web agent, its host — not necessarily the user). If timezone_source is fallback-utc, pass ?tz=<IANA zone> (e.g. ?tz=America/Sao_Paulo) or ask the user; never guess the user's timezone or country.",
  };
}

function handler(req, res) {
  const url = new URL(req.url || "/api/now", "https://atlas-lg.vercel.app");
  const headers = req.headers || {};
  const payload = buildNow({
    tzParam: url.searchParams.get("tz"),
    headerTz: headers["x-vercel-ip-timezone"] || null,
    country: headers["x-vercel-ip-country"] || null,
  });
  res.setHeader("Cache-Control", "no-store, max-age=0");
  res.setHeader("Access-Control-Allow-Origin", "*");
  if (url.searchParams.get("format") === "text") {
    res.setHeader("Content-Type", "text/plain; charset=utf-8");
    res.status(200).send(
      `Now: ${payload.weekday}, ${payload.date} ${payload.time} ${payload.timezone} (UTC${payload.utc_offset})` +
      `${payload.country ? `, country ${payload.country}` : ""}. UTC: ${payload.now_utc}. ` +
      `Timezone source: ${payload.timezone_source}.\n`);
    return;
  }
  res.setHeader("Content-Type", "application/json; charset=utf-8");
  res.status(200).send(JSON.stringify(payload, null, 2) + "\n");
}

module.exports = handler;
module.exports.buildNow = buildNow;
module.exports.validTimeZone = validTimeZone;
