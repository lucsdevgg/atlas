#!/usr/bin/env node
'use strict';

require('./run-python').runPython('agent-pack/bin/atlas.py', process.argv.slice(2));
