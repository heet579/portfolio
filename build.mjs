import { cpSync, existsSync, mkdirSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = dirname(fileURLToPath(import.meta.url));
const dist = join(root, "dist");
const client = join(dist, "client");
const server = join(dist, "server");

rmSync(dist, { recursive: true, force: true });
mkdirSync(client, { recursive: true });
mkdirSync(server, { recursive: true });

for (const file of ["index.html", "styles.css", "script.js", "contract-graphrag.html", "contract-graphrag.css", "contract-graphrag.js", "streaming-lab.html", "streaming-lab.js", "mental-care-lab.html", "mental-care-lab.js", "analytics-labs.css", "fastintent.html", "insight-hub.html", "case-study.css"]) {
  cpSync(join(root, file), join(client, file));
}
cpSync(join(root, "assets"), join(client, "assets"), { recursive: true });
const hosting = join(root, ".openai", "hosting.json");
if (existsSync(hosting)) {
  mkdirSync(join(dist, ".openai"), { recursive: true });
  cpSync(hosting, join(dist, ".openai", "hosting.json"));
}

writeFileSync(
  join(server, "index.js"),
  `export default {
  async fetch(request, env) {
    if (env?.ASSETS?.fetch) return env.ASSETS.fetch(request);
    return new Response("Static asset binding is unavailable.", { status: 500 });
  }
};
`
);
