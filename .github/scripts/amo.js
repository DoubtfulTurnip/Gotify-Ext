"use strict";

const crypto = require("crypto");
const fs = require("fs");

const BASE = "https://addons.mozilla.org/api/v5/";

function b64url(input) {
  return Buffer.from(input).toString("base64url");
}

function authHeader() {
  const key = process.env.AMO_JWT_ISSUER;
  const secret = process.env.AMO_JWT_SECRET;
  if (!key || !secret) {
    throw new Error("AMO_JWT_ISSUER and AMO_JWT_SECRET must be set");
  }
  const iat = Math.floor(Date.now() / 1000);
  const head = b64url(JSON.stringify({alg: "HS256", typ: "JWT"}));
  const body = b64url(JSON.stringify({iss: key, jti: crypto.randomUUID(), iat, exp: iat + 60}));
  const sig = crypto.createHmac("sha256", secret).update(head + "." + body).digest("base64url");
  return "JWT " + head + "." + body + "." + sig;
}

async function status(guid, version) {
  const url = BASE + "addons/addon/" + encodeURIComponent(guid) + "/versions/v" + encodeURIComponent(version) + "/";
  const res = await fetch(url, {headers: {Authorization: authHeader()}});
  if (res.status === 404) {
    return {exists: false};
  }
  if (!res.ok) {
    throw new Error("AMO version lookup failed: HTTP " + res.status);
  }
  const data = await res.json();
  return {exists: true, status: data.file && data.file.status, url: data.file && data.file.url};
}

async function download(url, out) {
  if (!url.startsWith("https://addons.mozilla.org/")) {
    throw new Error("Refusing to download from an unexpected host");
  }
  const res = await fetch(url, {headers: {Authorization: authHeader()}});
  if (!res.ok) {
    throw new Error("AMO download failed: HTTP " + res.status);
  }
  fs.writeFileSync(out, Buffer.from(await res.arrayBuffer()));
}

(async () => {
  const [cmd, a, b] = process.argv.slice(2);
  if (cmd === "status") {
    console.log(JSON.stringify(await status(a, b)));
  } else if (cmd === "download") {
    await download(a, b);
  } else {
    throw new Error("usage: amo.js status <guid> <version> | download <url> <out>");
  }
})().catch((err) => {
  console.error(err.message);
  process.exit(1);
});
