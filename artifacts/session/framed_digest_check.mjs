import { createHash } from "node:crypto";

const DOMAIN = "planet-artifact-v1";
const SCHEMA = 1;

export function framedDigest(domain, schema, payload) {
  const domainBytes = Buffer.from(domain, "utf8");
  const header = Buffer.alloc(domainBytes.length + 2 + 8);
  domainBytes.copy(header, 0);
  header.writeUInt16LE(schema, domainBytes.length);
  header.writeBigUInt64LE(BigInt(payload.length), domainBytes.length + 2);
  return createHash("sha256").update(Buffer.concat([header, payload])).digest("hex");
}

const artifact = process.argv[2] ?? "";
const domain = process.argv[3] ?? DOMAIN;
const schema = Number(process.argv[4] ?? SCHEMA);
console.log(JSON.stringify({
  artifact,
  domain,
  schema,
  digest: "sha256:" + framedDigest(domain, schema, Buffer.from(artifact, "utf8")),
}, null, 1));
