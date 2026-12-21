#!/usr/bin/env node
'use strict';

const path = require('node:path');
const { spawn } = require('node:child_process');

function runPython(relativeScript, argv) {
  const script = path.join(__dirname, '..', relativeScript);
  const python =
    process.env.ATLAS_PYTHON || (process.platform === 'win32' ? 'python' : 'python3');
  const child = spawn(python, [script, ...argv], { stdio: 'inherit' });

  child.on('error', (error) => {
    if (error.code === 'ENOENT') {
      console.error(
        `atlas: could not find Python interpreter "${python}". ` +
          'ATLAS needs Python 3.8+; install it or set ATLAS_PYTHON to its path.'
      );
      process.exit(127);
    }
    console.error(`atlas: failed to run Python: ${error.message}`);
    process.exit(1);
  });

  child.on('exit', (code, signal) => {
    if (signal) {
      process.kill(process.pid, signal);
      return;
    }
    process.exit(code === null ? 1 : code);
  });
}

module.exports = { runPython };
