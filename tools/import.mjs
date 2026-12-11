// One-time import from the Framer site: page content to content/*.json, media to assets/media/.
// Runs in GitHub Actions (see .github/workflows/import.yml). Node 20+, no dependencies.
import { mkdir, writeFile, access } from "node:fs/promises";
import { extract, projectBlocks } from "./extract.mjs";

const BASE = "https://jsolaresc.framer.ai";
const SLUGS = ["banking-platform", "jarvis", "artume", "up", "workflow-app-features", "yeti", "cui-cronos", "lineartec", "goicoechea", "tatuajes-neuron"];
const ARROWS = /6tTbkXggWgQCAJ4DO2QEdXXmgM|11KSGbIZoRSg4pjdnUoif6MKHI/;

await mkdir("content", { recursive: true });
await mkdir("assets/media", { recursive: true });

const media = new Set();
const local = (src) => {
  if (!src || !/^https:\/\/framerusercontent\.com\//.test(src)) return src;
  media.add(src);
  return "/assets/media/" + src.split("/").pop();
};
const relink = (blocks) =>
  blocks
    .filter((b) => !(b.t === "img" && ARROWS.test(b.src || "")))
    .map((b) => {
      if (b.src) b = { ...b, src: local(b.src) };
      if (b.images) b = { ...b, images: b.images.filter((i) => !ARROWS.test(i.src)).map((i) => ({ ...i, src: local(i.src) })) };
      return b;
    });

async function get(url) {
  for (let i = 0; i < 3; i++) {
    const r = await fetch(url);
    if (r.ok) return r;
    await new Promise((s) => setTimeout(s, 1500));
  }
  throw new Error("fetch failed " + url);
}

// Home page: keep the raw block stream (the build script lays it out)
const homeHtml = await (await get(BASE + "/")).text();
const home = relink(extract(homeHtml));
await writeFile("content/home.json", JSON.stringify(home, null, 2));

// Background images on the home (hero portrait) are not in <img>
for (const m of homeHtml.matchAll(/https:\/\/framerusercontent\.com\/(?:images|assets)\/[A-Za-z0-9_-]+\.(?:png|jpe?g|webp|gif|svg)/g)) local(m[0]);

for (const slug of SLUGS) {
  const html = await (await get(`${BASE}/project/${slug}`)).text();
  const title = (html.match(/<title>([^<]*)<\/title>/) || [])[1] || slug;
  const description = (html.match(/<meta name="description" content="([^"]*)"/) || [])[1] || "";
  const ogImage = (html.match(/<meta property="og:image" content="([^"]*)"/) || [])[1] || "";
  const blocks = relink(projectBlocks(html));
  await writeFile(
    `content/${slug}.json`,
    JSON.stringify({ slug, title, description, ogImage: ogImage ? local(ogImage.split("?")[0]) : "", blocks }, null, 2)
  );
  console.log(slug, blocks.length, "blocks");
}

// Site-wide metadata
const meta = {
  title: (homeHtml.match(/<title>([^<]*)<\/title>/) || [])[1],
  description: (homeHtml.match(/<meta name="description" content="([^"]*)"/) || [])[1],
  ogImage: local(((homeHtml.match(/<meta property="og:image" content="([^"]*)"/) || [])[1] || "").split("?")[0]),
  favicon: local(((homeHtml.match(/<link rel="icon" href="([^"]*)"/) || [])[1] || "").split("?")[0]),
};
await writeFile("content/site.json", JSON.stringify(meta, null, 2));

// Download every referenced file once
let n = 0;
for (const src of media) {
  const file = "assets/media/" + src.split("/").pop();
  try {
    await access(file);
    continue;
  } catch {}
  const r = await get(src);
  await writeFile(file, Buffer.from(await r.arrayBuffer()));
  n++;
}
console.log("downloaded", n, "files of", media.size);
