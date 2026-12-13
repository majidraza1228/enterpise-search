#!/usr/bin/env node
// Stop gate: Claude may not end its turn with code changes unless `make verify`
// (ruff lint + format-check + pyright + pytest + coverage) passes. Same command CI runs.
import { spawnSync } from "node:child_process";
import { copyFileSync, mkdirSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";
import { block, log, projectDir, readPayload } from "./lib.mjs";

const nvmBin = join(homedir(), ".nvm/versions/node/v22.23.2/bin");
process.env.PATH = `${nvmBin}:/usr/local/opt/python@3.11/bin:/usr/local/bin:/usr/bin:/bin:${process.env.PATH ?? ""}`;

const payload = await readPayload();

if (payload.stop_hook_active) {
  log("verify-on-stop", "skip", { reason: "stop_hook_active" });
  process.exit(0);
}

const git = (...args) => spawnSync("git", args, { cwd: projectDir, encoding: "utf8" }).stdout ?? "";
const dirty = git("status", "--porcelain", "--", "src", "tests", "pyproject.toml").trim();
const ahead = git("diff", "--name-only", "origin/main...HEAD", "--", "src", "tests").trim();
if (!dirty && !ahead) process.exit(0);

const started = Date.now();
const verify = spawnSync("make", ["verify"], {
  cwd: projectDir,
  encoding: "utf8",
  shell: process.platform === "win32",
});
const output = `${verify.stdout ?? ""}\n${verify.stderr ?? ""}`.trim();

const runsDir = join(projectDir, ".factory", "runs");
mkdirSync(runsDir, { recursive: true });
const file = join(runsDir, `${new Date().toISOString().replace(/[:.]/g, "-")}-verify.log`);
writeFileSync(file, `branch: ${git("branch", "--show-current").trim()}\nexit: ${verify.status}\n\n${output}\n`);
copyFileSync(file, join(runsDir, "latest-verify.log"));

const detail = { exit: verify.status, ms: Date.now() - started, log: file };
if (verify.status !== 0) {
  block("verify-on-stop", `make verify failed. You cannot finish until it passes.\n\n${output.split("\n").slice(-60).join("\n")}`, detail);
}
log("verify-on-stop", "pass", detail);
process.exit(0);
