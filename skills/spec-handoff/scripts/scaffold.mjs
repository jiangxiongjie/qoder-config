#!/usr/bin/env node
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const assetDir = path.resolve(here, '..', 'assets');

function fail(msg) {
  console.error(`ERROR: ${msg}`);
  process.exit(1);
}

function usage() {
  console.log(`Usage:
  node scaffold.mjs <task-slug> [--root <repo>] [--prototype <file>] [--with-rules]

Creates <repo>/docs/spec/<task-slug>/spec.md from the template.
Never overwrites existing files.

Options:
  --root <repo>         Target repository root (default: current directory)
  --prototype <file>    Copy an HTML prototype to docs/spec/<slug>/prototype.html
  --with-rules          Create <repo>/QODER.md from the template if missing
  -h, --help            Show this help`);
  process.exit(0);
}

function takeValue(argv, index, flag) {
  const value = argv[index];
  if (!value || value.startsWith('--')) fail(`${flag} requires a value`);
  return value;
}

function copyIfMissing(src, dest, label) {
  if (fs.existsSync(dest)) {
    console.log(`skip   ${label} (exists): ${dest}`);
    return;
  }
  fs.copyFileSync(src, dest);
  console.log(`create ${label}: ${dest}`);
}

const argv = process.argv.slice(2);
if (!argv.length || argv[0] === '-h' || argv[0] === '--help') usage();

const slug = argv[0];
if (!/^[a-z0-9][a-z0-9-]*$/.test(slug)) {
  fail('task-slug must use lowercase letters, digits and hyphens');
}

let root = process.cwd();
let prototype = null;
let withRules = false;

for (let i = 1; i < argv.length; i += 1) {
  const arg = argv[i];
  if (arg === '--root') {
    root = path.resolve(takeValue(argv, (i += 1), '--root'));
  } else if (arg === '--prototype') {
    prototype = path.resolve(takeValue(argv, (i += 1), '--prototype'));
  } else if (arg === '--with-rules') {
    withRules = true;
  } else {
    fail(`unknown option: ${arg}`);
  }
}

if (!fs.existsSync(root) || !fs.statSync(root).isDirectory()) {
  fail(`root directory does not exist: ${root}`);
}
if (prototype && !fs.existsSync(prototype)) {
  fail(`prototype file does not exist: ${prototype}`);
}

const specDir = path.join(root, 'docs', 'spec', slug);
fs.mkdirSync(specDir, { recursive: true });
console.log(`dir    ${specDir}`);

copyIfMissing(path.join(assetDir, 'SPEC_TEMPLATE.md'), path.join(specDir, 'spec.md'), 'spec');
if (prototype) {
  copyIfMissing(prototype, path.join(specDir, 'prototype.html'), 'prototype');
}
if (withRules) {
  copyIfMissing(path.join(assetDir, 'QODER_TEMPLATE.md'), path.join(root, 'QODER.md'), 'QODER.md');
}

console.log('done');
