import { copyFile, mkdir } from "node:fs/promises";
import { dirname } from "node:path";

const targets = [
  ["app/static/src/app.js", "app/static/dist/app.js"],
  ["node_modules/flowbite/dist/flowbite.min.js", "app/static/dist/flowbite.min.js"]
];

for (const [source, target] of targets) {
  await mkdir(dirname(target), { recursive: true });
  await copyFile(source, target);
}
