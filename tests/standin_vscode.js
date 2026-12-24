// Runs the ae extension in a stand-in for one VS Code window. test_vscode.py talks to it:
// a line of JSON in, a line of JSON out.
'use strict';
const { spawn } = require('child_process');
const Module = require('module');
const net = require('net');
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
let lingers = 0; // seconds that a program takes to end after its tab has gone
let started = false;
let server;
const listen = net.Server.prototype.listen;
net.Server.prototype.listen = function (...args) {
  server = this;
  return listen.apply(this, args);
};

// A window that stands still while the extension carries on: what it's asked waits.
let stall = 0;
let stalledUntil = 0;
const inWindow = (run) => {
  const wait = stalledUntil - Date.now();
  return wait > 0 ? new Promise((done) => setTimeout(() => done(run()), wait)) : run();
};

function createTerminal(options) {
  const child = spawn(process.execPath, ['-e', 'setInterval(() => {}, 1e6)'], { stdio: 'ignore' });
  const terminal = {
    name: options.name,
    creationOptions: options,
    processId: options.shellPath.includes('unstartable') ? Promise.resolve(undefined) : Promise.resolve(child.pid),
    typed: '',
    times: [],
    shown: 0,
    // As VS Code does: a new line becomes Enter.
    sendText(text, enter = true) {
      if (stall) stalledUntil = Date.now() + stall * 1000;
      stall = 0;
      inWindow(() => {
        this.typed += text.replace(/\r?\n/g, '\r') + (enter ? '\r' : '');
        this.times.push(Date.now());
      });
    },
    show(preserveFocus) {
      this.shown += 1;
      // With the cursor left where it is, VS Code doesn't say that the active one has changed.
      if (preserveFocus) return;
      window.activeTerminal = terminal;
      window.cursor = terminal.name;
    },
    dispose: () => {
      if (!lingers) return void child.kill('SIGKILL');
      setTimeout(() => child.kill('SIGKILL'), lingers * 1000);
      gone();
    },
  };
  const gone = () => {
    if (!terminals.includes(terminal)) return;
    terminals.splice(terminals.indexOf(terminal), 1);
    if (window.activeTerminal === terminal) window.activeTerminal = undefined;
    fire('closed', terminal);
  };
  child.on('exit', gone);
  process.on('exit', () => child.kill('SIGKILL'));
  terminals.push(terminal);
  // Opening in the owner's column makes it the active one, though the cursor stays.
  if (options.location.viewColumn > 0) window.activeTerminal = terminal;
  fire('opened', terminal);
  return terminal;
}

const group = { viewColumn: 1, isActive: true, tabs: [] };
const window = {
  state: { focused: false, active: false },
  activeTerminal: undefined,
  tabGroups: {
    all: [group],
    activeTabGroup: group,
    onDidChangeTabGroups: on('groups'),
    onDidChangeTabs: on('tabs'),
  },
  get terminals() {
    return started ? [...terminals] : [];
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
  TabInputTerminal: class {},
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
    getCommands: async () => inWindow(() => []),
    registerCommand: (name, run) => {
      commands.set(name, run);
      return { dispose: () => commands.delete(name) };
    },
  },
  env: { sessionId },
  window,
  workspace: {
    workspaceFolders: [{ uri: { fsPath: folder } }],
    onDidChangeWorkspaceFolders: on('folders'),
  },
};
const load = Module._load;
Module._load = (name, ...rest) => (name === 'vscode' ? vscode : load(name, ...rest));

let context;
async function start() {
  context = { subscriptions: [] };
  await require(extension).activate(context);
  // An extension that restarts may hear of the window's terminals only now.
  started = true;
  terminals.forEach((terminal) => fire('opened', terminal));
}
function stop() {
  started = false;
  for (const part of context.subscriptions) part.dispose();
}

const find = (name) => terminals.find((terminal) => terminal.name === name);
const asked = {
  terminals: () =>
    terminals.map(({ name, typed, times, shown, creationOptions }) => ({
      name,
      typed,
      times,
      shown,
      ...creationOptions,
    })),
  // The owner's own terminal, or the owner in front of one.
  own: ({ name }) => void createTerminal({ name, shellPath: 'zsh', location: 1 }),
  owner: ({ at, focused = true, active = true }) => {
    window.activeTerminal = find(at);
    window.cursor = at;
    window.state = { focused, active };
    fire('state', window.state);
  },
  // Everything in the window stands still, and catches up afterwards.
  freeze: ({ seconds }) => void Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, seconds * 1000),
  slow: ({ seconds }) => {
    vscode.commands.getCommands = () => new Promise((done) => setTimeout(done, seconds * 1000, []));
  },
  stall: ({ seconds }) => void (stall = seconds),
  linger: ({ seconds }) => void (lingers = seconds),
  listening: () => server.address().address,
  folders: ({ folders }) => {
    vscode.workspace.workspaceFolders = folders.map((fsPath) => ({ uri: { fsPath } }));
    fire('folders');
  },
  // The owner clicks into a file. VS Code still says the last terminal is the active one.
  file: ({ agent }) => {
    group.activeTab = { label: 'notes.txt', input: {} };
    group.tabs = [group.activeTab];
    if (agent) group.tabs.push({ label: agent, input: new vscode.TabInputTerminal() });
    fire('tabs');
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
  command: ({ name }) => commands.get(name)(),
  active: () => window.activeTerminal?.name ?? null,
  cursor: () => window.cursor ?? null,
};

readline.createInterface({ input: process.stdin }).on('line', async (line) => {
  const { do: what, ...details } = JSON.parse(line);
  const said = await asked[what](details);
  process.stdout.write(`${JSON.stringify(said ?? null)}\n`);
}).on('close', () => process.exit());
start().then(() => process.stdout.write('"ready"\n'));
