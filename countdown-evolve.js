#!/usr/bin/env node
/**
 * countdown-evolve.js
 * CountDown × Evolver 集成启动器
 */
'use strict';

const path = require('path');
const { spawn } = require('child_process');
const fs = require('fs');

const envPath = path.join(__dirname, '.env');
if (fs.existsSync(envPath)) {
  const envContent = fs.readFileSync(envPath, 'utf8');
  envContent.split('\n').forEach(line => {
    const trimmed = line.trim();
    if (!trimmed || trimmed.startsWith('#')) return;
    const eqIdx = trimmed.indexOf('=');
    if (eqIdx === -1) return;
    const key = trimmed.slice(0, eqIdx).trim();
    const val = trimmed.slice(eqIdx + 1).trim();
    if (key && val) process.env[key] = val;
  });
}

const args = process.argv.slice(2);
const mode = args.includes('--loop') ? '--loop'
             : args.includes('--review') ? '--review'
             : args.includes('--dry') ? 'DRY_RUN=true'
             : '';

const isWindows = process.platform === 'win32';
const evolverMain = path.join(process.env.EVOLVER_HOME || 'C:/Users/yang6/evolver', 'index.js');

if (!fs.existsSync(evolverMain)) {
  console.error('[countdown-evolve] 错误：找不到 evolver/index.js，请确认 EVOLVER_HOME 配置正确');
  process.exit(1);
}

const cmd = isWindows ? 'node' : 'node';
const cmdArgs = mode ? [evolverMain, ...(mode.startsWith('DRY') ? [] : [mode])] : [evolverMain];

if (mode === 'DRY_RUN=true') {
  process.env.DRY_RUN = 'true';
}

console.log('[countdown-evolve] 启动 CountDown 进化引擎...');
console.log('[countdown-evolve] 目标仓库:', process.env.EVOLVER_REPO_ROOT);
console.log('[countdown-evolve] 进化记忆:', process.env.EVOLUTION_DIR);
console.log('[countdown-evolve] 模式:', mode || '单次执行');
console.log('---');

const child = spawn(cmd, cmdArgs, {
  cwd: process.env.EVOLVER_HOME || 'C:/Users/yang6/evolver',
  stdio: 'inherit',
  shell: isWindows,
  env: { ...process.env }
});

child.on('exit', code => {
  console.log('---');
  console.log('[countdown-evolve] 进化引擎退出，代码:', code);
  process.exit(code || 0);
});
