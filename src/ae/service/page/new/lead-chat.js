// The way to a project's lead from a screen that isn't a chat, with the ticket that's being talked about, if one is.

import * as api from '../api.js';
import { draft, drafts } from '../kit.js';
import { leadChat } from './chat-rules.js';
import { talk as chatOf } from './now-rules.js';

/** Goes to the lead's chat. `ticket` is put over the box, to go with what the owner writes: nothing is sent. */
export async function talk(project, ctx, ticket = null) {
  let chat = leadChat(project, [...ctx.kept.conversations.values()]);
  // One `once` per project, so there's one first chat however it was asked for.
  if (!chat && !await ctx.tell(async () => { chat = await api.post('new_chat', { project, once: `first-${project}` }); ctx.merge({ conversations: [chat] }); })) return;
  draft(`about:${chat.id}`, ticket ? JSON.stringify({ project, ticket: ticket.id, title: ticket.title }) : '');
  location.hash = chatOf(chat.id);
}

/** The ticket that the message being written in a chat is about, if it's about one. */
export function about(conversation) {
  try { return JSON.parse(drafts[`about:${conversation}`] || 'null'); } catch { return null; }
}
