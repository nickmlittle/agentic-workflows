// Opens agents for the `ae` command, types to them, goes to them and closes them, and
// shows in a sidebar what each one is doing.
//
// Each VS Code window listens on the laptop only, on a random port. The port and a random
// key are in a file that only the owner's account can read, in ae's data folder. The other
// side of this is `ae/terminals/vscode.py`.
'use strict';

const { spawn } = require('child_process');
const crypto = require('crypto');
const fs = require('fs');
const http = require('http');
const os = require('os');
const path = require('path');
const vscode = require('vscode');

const PROTOCOL = 1; // as in vscode.py. Change both when an old one can't work with a new one.
const TAB = 'AE_TAB'; // in an agent's environment: the id of its tab, to know it again
const LOOK_EVERY = 1000; // milliseconds
const PAUSE = 300; // before Enter, or an AI tool may take it as part of what was pasted
const PER_CHARACTER = 0.3; // milliseconds. Some versions of VS Code type this slowly.
const AT_MOST = 1e6; // characters in a request

const LOOKS = {
  starting: ['loading~spin'],
  ready: ['circle-large-outline'],
  working: ['loading~spin', 'charts.blue'],
  'needs you': ['bell-dot', 'charts.orange'],
  done: ['pass', 'charts.green'],
  stopped: ['circle-slash'],
  unknown: ['question'],
};

class Refusal extends Error {}

const sleep = (milliseconds) => new Promise((done) => setTimeout(done, milliseconds));

const dataFolder = () => {
  const chosen = process.env.AE_DATA_DIR || path.join('~', '.local', 'share', 'ae');
  return chosen.replace(/^~(?=$|[\\/])/, os.homedir());
};

/** The agents in this window. The terminal's own list is what counts, as this can restart. */
class Agents {
  constructor() {
    this.byTab = new Map();
    for (const terminal of vscode.window.terminals) this.add(terminal);
  }

  add(terminal) {
    const env = terminal.creationOptions.env || {};
    if (!env[TAB]) return undefined; // the owner's own
    if (this.byTab.has(env[TAB])) return this.byTab.get(env[TAB]);
    const agent = { tab: env[TAB], name: env.AE_AGENT || terminal.name, run: env.AE_RUN, terminal };
    this.byTab.set(agent.tab, agent);
    return agent;
  }

  remove(terminal) {
    for (const agent of this.byTab.values()) {
      if (agent.terminal === terminal) this.byTab.delete(agent.tab);
    }
  }

  get(tab) {
    const agent = this.byTab.get(tab);
    if (!agent) throw new Refusal("That agent isn't open.");
    return agent;
  }

  all() {
    return [...this.byTab.values()];
  }
}

/** What an agent is doing, from the record that `ae list` reads too. */
function lookUp(agent) {
  try {
    const file = path.join(dataFolder(), 'agents', `${agent.name}.json`);
    const record = JSON.parse(fs.readFileSync(file, 'utf8'));
    if (record.run !== agent.run) return { doing: 'unknown', held: 0 };
    const late = record.doing === 'starting' && Date.now() / 1000 > record.needs_you_after;
    return { doing: late ? 'needs you' : record.doing, held: record.held.length };
  } catch {
    return { doing: 'unknown', held: 0 };
  }
}

class Sidebar {
  constructor(agents) {
    this.agents = agents;
    this.last = new Map(); // tab -> what it was doing and how many messages wait
    this.changed = new vscode.EventEmitter();
    this.onDidChangeTreeData = this.changed.event;
    this.view = vscode.window.createTreeView('ae.agents', { treeDataProvider: this });
    this.timer = setInterval(() => this.look(), LOOK_EVERY);
  }

  look() {
    const now = new Map(this.agents.all().map((agent) => [agent.tab, lookUp(agent)]));
    const before = this.last;
    this.last = now;
    if (JSON.stringify([...now]) === JSON.stringify([...before])) return;
    const waiting = this.needingYou();
    this.view.badge = waiting.length
      ? { value: waiting.length, tooltip: `${waiting.length} need${waiting.length > 1 ? '' : 's'} you` }
      : undefined;
    this.changed.fire();
    for (const agent of waiting) {
      if (before.get(agent.tab)?.doing !== 'needs you' && !isInFront(agent)) tell(agent);
    }
  }

  needingYou() {
    return this.agents.all().filter((agent) => this.last.get(agent.tab)?.doing === 'needs you');
  }

  getChildren(agent) {
    return agent ? [] : this.agents.all();
  }

  getTreeItem(agent) {
    const { doing, held } = this.last.get(agent.tab) || lookUp(agent);
    const [icon, colour] = LOOKS[doing] || LOOKS.unknown;
    const item = new vscode.TreeItem(agent.name);
    item.id = agent.tab;
    item.description = held ? `${doing}, ${held} message${held > 1 ? 's' : ''} held` : doing;
    item.iconPath = new vscode.ThemeIcon(icon, colour && new vscode.ThemeColor(colour));
    item.tooltip = `${agent.name}: ${item.description}`;
    item.accessibilityInformation = { label: item.tooltip };
    item.command = { command: 'ae.focus', title: 'Go to agent', arguments: [agent] };
    return item;
  }

  dispose() {
    clearInterval(this.timer);
    this.view.dispose();
  }
}

const isInFront = (agent) =>
  vscode.window.state.focused &&
  vscode.window.activeTerminal === agent.terminal &&
  !hasLeftForAFile(agent);

/**
 * The last terminal used stays the active one while the owner is in a file. When the agent's
 * tab isn't among the files, they've moved it to the panel, and there's no telling.
 */
function hasLeftForAFile(agent) {
  const { all, activeTabGroup } = vscode.window.tabGroups;
  const isTerminal = (tab) => tab.input instanceof vscode.TabInputTerminal;
  const isAgent = (tab) => isTerminal(tab) && tab.label === agent.terminal.name;
  const { activeTab } = activeTabGroup;
  return Boolean(activeTab) && !isTerminal(activeTab) && all.some(({ tabs }) => tabs.some(isAgent));
}

// VS Code doesn't say what is half-typed in a terminal. The nearest it can say is that the
// owner has used this window in the last minute or so, with this agent in front.
const isInUse = (agent) => isInFront(agent) && vscode.window.state.active !== false;

function tell(agent) {
  vscode.window.showWarningMessage(`${agent.name} needs you`, 'Go to it').then((chosen) => {
    if (chosen) agent.terminal.show(false);
  });
}

/** Comes back once the window has dealt with everything asked of it so far. */
const windowAnswers = () => vscode.commands.getCommands(true);

/** Messages that waited for the owner to stop, and the program that tries them again. */
class Retries {
  constructor() {
    this.waiting = new Map(); // agent -> program
    this.listeners = [
      vscode.window.onDidChangeWindowState(() => this.go()),
      vscode.window.onDidChangeActiveTerminal(() => this.go()),
      vscode.window.tabGroups.onDidChangeTabs(() => this.go()),
      vscode.window.tabGroups.onDidChangeTabGroups(() => this.go()),
    ];
  }

  add(agent, program) {
    this.waiting.set(agent, program);
  }

  go() {
    for (const [agent, [program, ...args]] of this.waiting) {
      if (isInUse(agent)) continue;
      this.waiting.delete(agent);
      const env = { ...process.env, AE_DATA_DIR: dataFolder() };
      spawn(program, [...args, agent.name], { env, cwd: os.homedir(), stdio: 'ignore', windowsHide: true })
        .on('error', () => {})
        .unref();
    }
  }

  dispose() {
    for (const listener of this.listeners) listener.dispose();
  }
}

/**
 * Beside the tab that the owner is in, so it never covers that one. Not in a column by its
 * number: VS Code then takes that column for the owner's, and the next agent would open on
 * top of what they're typing in. VS Code won't reuse a locked column for this, and locks those
 * with terminals, so package.json turns that off: or each agent would get a column of its own.
 */
function where() {
  const { activeTabGroup } = vscode.window.tabGroups;
  return activeTabGroup.tabs.length ? vscode.ViewColumn.Beside : activeTabGroup.viewColumn;
}

async function open(agents, { name, command, folder, env, before }) {
  const tab = crypto.randomBytes(8).toString('hex');
  const { activeTerminal } = vscode.window;
  const terminal = vscode.window.createTerminal({
    name,
    // No shell in between: nothing needs quoting, and when the tool ends so does its tab,
    // so that a message can never be run as a command.
    shellPath: command[0],
    shellArgs: command.slice(1),
    cwd: folder,
    env: { ...env, [TAB]: tab },
    iconPath: new vscode.ThemeIcon('robot'),
    // Or VS Code would start the tool again, first message and all, the next time it opens.
    isTransient: true,
    location: { viewColumn: where(), preserveFocus: true },
  });
  const agent = agents.add(terminal);
  const late = sleep(before - Date.now()).then(() => 'late');
  const pid = await Promise.race([terminal.processId, late]);
  if (!pid || pid === 'late') {
    terminal.dispose();
    agents.remove(terminal);
    throw new Refusal(`VS Code couldn't start ${path.basename(command[0])}.`);
  }
  // In an empty window VS Code now takes this agent for the one in use, though the cursor is
  // still where it was. This puts that right, and doesn't move the cursor either.
  if (activeTerminal && vscode.window.activeTerminal === terminal) activeTerminal.show(true);
  return { tab: agent.tab, pid };
}

async function send(agents, retries, { tab, text, before, retry }) {
  const agent = agents.get(tab);
  if (isInUse(agent)) {
    retries.add(agent, retry);
    throw new Refusal('The owner is using its window.');
  }
  const takes = PAUSE + text.length * PER_CHARACTER;
  await windowAnswers();
  if (Date.now() + takes > before) throw new Refusal('VS Code was too slow. Nothing was typed.');
  // As a paste, so that a new line in it isn't taken as Enter.
  agent.terminal.sendText(`\x1b[200~${text.replace(/\x1b/g, '')}\x1b[201~`, false);
  await sleep(takes);
  // Enter that arrives late could approve a question that has come up since.
  await windowAnswers();
  if (Date.now() > before) throw new Refusal('VS Code was too slow. The message was not entered.');
  agent.terminal.sendText('\r', false);
  await windowAnswers();
}

async function close(agents, { tab, before }) {
  if (!agents.byTab.has(tab)) return;
  const { terminal } = agents.get(tab);
  terminal.dispose();
  while (vscode.window.terminals.includes(terminal)) {
    if (Date.now() > before) throw new Refusal("VS Code didn't close it.");
    await sleep(20);
  }
  agents.remove(terminal);
}

function answers(agents, retries) {
  return {
    hello: async () => ({}),
    open: (asked) => open(agents, asked),
    send: (asked) => send(agents, retries, asked),
    focus: async ({ tab }) => agents.get(tab).terminal.show(false),
    close: (asked) => close(agents, asked),
    has: async ({ tab }) => ({ open: agents.byTab.has(tab) }),
  };
}

function listen(answer, key) {
  const expected = Buffer.from(`Bearer ${key}`);
  const isAllowed = (request) => {
    const given = Buffer.from(request.headers.authorization || '');
    return given.length === expected.length && crypto.timingSafeEqual(given, expected);
  };
  const server = http.createServer(async (request, response) => {
    const reply = (code, body) => {
      response.writeHead(code, { 'Content-Type': 'application/json' });
      response.end(JSON.stringify(body));
    };
    if (!isAllowed(request)) return reply(401, { refused: 'Wrong key.' });
    try {
      let body = '';
      request.setEncoding('utf8');
      for await (const part of request) {
        body += part;
        if (body.length > AT_MOST) return reply(413, { refused: 'Too long.' });
      }
      const asked = JSON.parse(body);
      if (!Object.hasOwn(answer, asked.do)) return reply(404, { refused: 'Unknown request.' });
      if (asked.before && Date.now() > asked.before) throw new Refusal('VS Code was too slow.');
      reply(200, (await answer[asked.do](asked)) || {});
    } catch (error) {
      reply(error instanceof Refusal ? 409 : 500, { refused: error.message });
    }
  });
  return new Promise((done, failed) => {
    server.once('error', failed);
    server.listen(0, '127.0.0.1', () => done(server));
  });
}

const folders = () => (vscode.workspace.workspaceFolders || []).map((folder) => folder.uri.fsPath);

/** What to open to come back to this window. */
function opens() {
  const { workspaceFile } = vscode.workspace;
  return workspaceFile?.scheme === 'file' ? workspaceFile.fsPath : folders()[0] || '';
}

/** The file that tells `ae` how to reach this window. */
class Address {
  constructor(port, key) {
    this.port = port;
    this.key = key;
    // The same after this extension restarts, as agents are known by it.
    const { sessionId } = vscode.env;
    // Every window has this one when VS Code was started without telemetry.
    const id = sessionId === 'someValue.sessionId' ? `${sessionId} ${opens()}` : sessionId;
    const window = crypto.createHash('sha256').update(id).digest('hex');
    this.folder = path.join(dataFolder(), 'vscode');
    this.file = path.join(this.folder, `${window.slice(0, 16)}.json`);
  }

  write() {
    const { port, key } = this;
    const { pid } = process;
    fs.mkdirSync(this.folder, { recursive: true, mode: 0o700 });
    const temporary = `${this.file}.${pid}.tmp`;
    fs.rmSync(temporary, { force: true });
    const address = { protocol: PROTOCOL, port, key, pid, folders: folders(), opens: opens() };
    fs.writeFileSync(temporary, JSON.stringify(address), { mode: 0o600, flag: 'wx' });
    fs.renameSync(temporary, this.file);
  }

  dispose() {
    try {
      const { key } = JSON.parse(fs.readFileSync(this.file, 'utf8'));
      if (key === this.key) fs.rmSync(this.file);
    } catch {
      // Gone already.
    }
  }
}

exports.activate = async (context) => {
  const agents = new Agents();
  const sidebar = new Sidebar(agents);
  const retries = new Retries();
  const key = crypto.randomBytes(32).toString('hex');
  const server = await listen(answers(agents, retries), key);
  const address = new Address(server.address().port, key);
  address.write();

  context.subscriptions.push(
    sidebar,
    retries,
    address,
    { dispose: () => server.close() },
    vscode.workspace.onDidChangeWorkspaceFolders(() => address.write()),
    vscode.window.onDidOpenTerminal((terminal) => agents.add(terminal)),
    vscode.window.onDidCloseTerminal((terminal) => {
      agents.remove(terminal);
      sidebar.look();
    }),
    vscode.commands.registerCommand('ae.focus', (agent) => agent?.terminal?.show(false)),
    vscode.commands.registerCommand('ae.next', () => {
      const waiting = sidebar.needingYou();
      if (!waiting.length) {
        vscode.window.setStatusBarMessage('No agent needs you.', 3000);
        return;
      }
      const current = waiting.findIndex(isInFront);
      waiting[(current + 1) % waiting.length].terminal.show(false);
    }),
  );
};
