// Plain-node tests for the marketplace feed: node tests/skills-api.test.js
"use strict";

const assert = require("node:assert");
const crypto = require("node:crypto");
const listHandler = require("../api/skills.js");
const packageHandler = require("../api/skills/[slug].js");
const data = require("../api/_skills-data.js");

function call(handler, req) {
  const res = {
    headers: {},
    statusCode: null,
    body: null,
    setHeader(k, v) { this.headers[k.toLowerCase()] = v; },
    status(code) { this.statusCode = code; return this; },
    send(body) { this.body = body; return this; },
  };
  handler({ method: "GET", headers: {}, ...req }, res);
  return res;
}

const list = call(listHandler, { url: "/api/skills" });
assert.strictEqual(list.statusCode, 200);
assert.match(list.headers["content-type"], /application\/json/);
const parsed = JSON.parse(list.body);
assert.ok(Array.isArray(parsed.skills) && parsed.skills.length === 65);
for (const skill of parsed.skills) {
  assert.deepStrictEqual(Object.keys(skill), [
    "slug", "name", "description", "version", "package_url", "updated_at",
  ]);
  assert.strictEqual(
    skill.package_url,
    `https://atlas-lg.vercel.app/api/skills/${skill.slug}.zip`,
  );
  const pkg = call(packageHandler, { url: `/api/skills/${skill.slug}.zip` });
  assert.strictEqual(pkg.statusCode, 200, skill.slug);
  assert.strictEqual(pkg.headers["content-type"], "application/zip");
  assert.ok(Buffer.isBuffer(pkg.body));
  assert.strictEqual(pkg.body.subarray(0, 2).toString(), "PK");
  assert.strictEqual(pkg.body.length, data.packages[skill.slug].bytes);
  assert.strictEqual(
    crypto.createHash("sha256").update(pkg.body).digest("hex"),
    data.packages[skill.slug].sha256,
  );
}

const missing = call(packageHandler, { url: "/api/skills/nao-existe.zip" });
assert.strictEqual(missing.statusCode, 404);
const post = call(listHandler, { method: "POST", url: "/api/skills" });
assert.strictEqual(post.statusCode, 405);

for (const bad of ["../x.zip","%2e%2e%2fx.zip","%zz.zip","__proto__.zip","constructor.zip"]) assert.strictEqual(call(packageHandler,{url:"/api/skills/"+bad}).statusCode,404,bad);
assert.strictEqual(call(listHandler,{method:"HEAD",url:"/api/skills"}).body,"");
assert.strictEqual(call(packageHandler,{method:"POST",url:"/api/skills/atlas-consult.zip"}).statusCode,405);
console.log(`api/skills tests passed (${parsed.skills.length} skills)`);
