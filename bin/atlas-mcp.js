#!/usr/bin/env node
'use strict';

require('./run-python').runPython('agent-pack/bin/atlas-mcp.py', process.argv.slice(2));
