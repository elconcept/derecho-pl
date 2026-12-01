// Check the actual Agent Plugins and Codex manifests. No runtime dependencies.
import assert from "node:assert/strict";
import { readFileSync, readdirSync, statSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { join, resolve } from "node:path";

const root = fileURLToPath(new URL("../", import.meta.url));
const json = p => JSON.parse(readFileSync(p, "utf8"));
const market = json(join(root, ".agents/plugins/marketplace.json"));
assert.equal(market.name, "derecho-pl");
assert(Array.isArray(market.plugins) && market.plugins.length, "Empty marketplace");
const names = new Set();
const slug = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const semver = /^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$/;
for (const item of market.plugins) {
  assert(slug.test(item.name), "Invalid plugin name: " + item.name);
  assert(!names.has(item.name), "Duplicate plugin: " + item.name);
  names.add(item.name);
  assert.equal(item.source.source, "local");
  assert.equal(item.source.path, "./plugins/" + item.name);
  const dir = join(root, "plugins", item.name);
  const p = json(join(dir, "plugin.json"));
  const c = json(join(dir, ".codex-plugin/plugin.json"));
  assert.equal(p.$schema, "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json");
  assert.equal(p.name, item.name);
  assert(semver.test(p.version), "Invalid version: " + item.name);
  assert(typeof p.description === "string" && p.description.trim());
  for (const key of ["name", "version", "description", "author"]) {
    assert.deepEqual(c[key], p[key], item.name + ": incompatible " + key);
  }
  const extension = p.extensions["com.openai"];
  assert.deepEqual(c.interface, extension.interface, item.name + ": incompatible interface");
  assert.equal(item.category, extension.interface.category);
  assert.equal(c.apps, extension.apps);
  assert(["./skills", "./skills/"].includes(c.skills), item.name + ": incorrect skills path");
  assert(statSync(join(dir, "skills")).isDirectory());
  for (const asset of [extension.interface.logo, extension.interface.composerIcon, extension.apps].filter(Boolean)) {
    assert(asset.startsWith("./") && !asset.split("/").includes(".."), "Unsafe relative asset");
    assert(statSync(resolve(dir, asset)).isFile(), "Missing asset: " + asset);
  }
  console.log("PASS " + item.name + " " + p.version);
}
const actual = readdirSync(join(root, "plugins"), {withFileTypes: true})
  .filter(x => x.isDirectory()).map(x => x.name).sort();
assert.deepEqual([...names].sort(), actual, "Plugin directory is missing from marketplace");
console.log("PASS marketplace: " + names.size + " plugins");
