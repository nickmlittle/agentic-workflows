// Runs the ae extension in a stand-in for one VS Code window. test_vscode.py talks to it:
// a line of JSON in, a line of JSON out.
'use strict';
const { spawn } = require('child_process');
const Module = require('module');
const readline = require('readline');

const [extension, sessionId, folder] = process.argv.slice(2);
const listeners = {};
const on = (name) => (listener) => {
  (listeners[name] ||= new Set()).add(listener);
  return { dispose: () => listeners[name].delete(listener) };
};
const fire = (name, value) => [...(listeners[name] || [])].forEach((listener) => listener(value));

const terminals = [];
const commands = new Map();
const warnings = [];
let sidebar;
let badge;

function createTerminal(options) {
  const child = spawn(process.execPath, ['-e', 'setInterval(() => {}, 1e6)'], { stdio: 'ignore' });
  const terminal = {
    name: options.name,
    creationOptions: options,
    processId: options.shellPath.includes('unstartable') ? Promise.resolve(undefined) : Promise.resolve(child.pid),
    typed: '',
    shown: 0,
    // As VS Code does: a new line becomes Enter.
    sendText(text, enter = true) {
      this.typed += text.replace(/\r?\n/g, '\r') + (enter ? '\r' : '');
    },
    show(preserveFocus) {
      this.shown += 1;
      if (!preserveFocus) window.activeTerminal = terminal;
    },
    dispose: () => child.kill('SIGKILL'),
  };
  child.on('exit', () => {
    terminals.splice(terminals.indexOf(terminal), 1);
    if (window.activeTerminal === terminal) window.activeTerminal = undefined;
    fire('closed', terminal);
  });
  terminals.push(terminal);
  fire('opened', terminal);
  return terminal;
}

const group = { viewColumn: 1, isActive: true, tabs: [] };
const window = {
  state: { focused: false, active: false },
  activeTerminal: undefined,
  tabGroups: { all: [group], activeTabGroup: group },
  get terminals() {
    return [...terminals];
  },
  createTerminal,
  createTreeView: (_, { treeDataProvider }) => {
    sidebar = treeDataProvider;
    return {
      dispose() {},
      set badge(value) {
        badge = value;
      },
    };
  },
  onDidOpenTerminal: on('opened'),
  onDidCloseTerminal: on('closed'),
  onDidChangeWindowState: on('state'),
  onDidChangeActiveTerminal: on('active'),
  showWarningMessage: async (text) => void warnings.push(text),
  setStatusBarMessage: () => {},
};
const vscode = {
  EventEmitter: class {
    event = () => {};
    fire() {}
  },
  ThemeColor: class {
    constructor(id) {
      this.id = id;
    }
  },
  ThemeIcon: class {
    constructor(id, color) {
      Object.assign(this, { id, color });
    }
  },
  TreeItem: class {
    constructor(label) {
      this.label = label;
    }
  },
  ViewColumn: { Beside: -2, One: 1 },
  commands: {
    getCommands: async () => [],
    registerCommand: (name, run) => {
      commands.set(name, run);
      return { dispose: () => commands.delete(name) };
    },
  },
  env: { sessionId },
  window,
  workspace: {
    workspaceFolders: [{ uri: { fsPath: folder } }],
    onDidChangeWorkspaceFolders: () => ({ dispose() {} }),
  },
};
const load = Module._load;
Module._load = (name, ...rest) => (name === 'vscode' ? vscode : load(name, ...rest));

let context;
async function start() {
  context = { subscriptions: [] };
  await require(extension).activate(context);
}
function stop() {
  for (const part of context.subscriptions) part.dispose();
}

const find = (name) => terminals.find((terminal) => terminal.name === name);
const asked = {
  terminals: () =>
    terminals.map(({ name, typed, shown, creationOptions }) => ({ name, typed, shown, ...creationOptions })),
  // The owner's own terminal, or the owner in front of one.
  own: ({ name }) => void createTerminal({ name, shellPath: 'zsh', location: 1 }),
  owner: ({ at, focused = true, active = true }) => {
    window.activeTerminal = find(at);
    window.state = { focused, active };
    fire('state', window.state);
  },
  // Everything in the window stands still, and catches up afterwards.
  freeze: ({ seconds }) => void Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, seconds * 1000),
  slow: ({ seconds }) => {
    vscode.commands.getCommands = () => new Promise((done) => setTimeout(done, seconds * 1000, []));
  },
  crash: ({ name }) => find(name).dispose(),
  stop,
  start,
  sidebar: () => {
    sidebar.look();
    const items = sidebar.getChildren().map((agent) => sidebar.getTreeItem(agent));
    return {
      items: items.map(({ label, description, iconPath }) => ({ label, description, icon: iconPath.id })),
      badge: badge?.value || 0,
      warnings,
    };
  },
  tabs: ({ count }) => void (group.tabs = Array(count).fill({})),
  command: ({ name }) => commands.get(name)(),
  active: () => window.activeTerminal?.name ?? null,
};

process.on('exit', () => terminals.forEach((terminal) => terminal.dispose()));
readline.createInterface({ input: process.stdin }).on('line', async (line) => {
  const { do: what, ...details } = JSON.parse(line);
  const said = await asked[what](details);
  process.stdout.write(`${JSON.stringify(said ?? null)}\n`);
}).on('close', () => process.exit());
start().then(() => process.stdout.write('"ready"\n'));
