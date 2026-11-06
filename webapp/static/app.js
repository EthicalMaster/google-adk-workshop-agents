"use strict";

const modes = {
  assistant: {
    title: 'Think beyond <em>chat.</em>',
    description: 'A useful, tool-powered AI assistant that searches the web, handles calculations, and makes sense of text. All in one conversation.',
    model: 'GROQ · QWEN', crumb: 'PERSONAL ASSISTANT', panel: 'Conversation',
    welcome: 'What can I help you explore?',
    subtitle: 'Ask something below, or choose a prompt to get started.',
    suggestions: [
      'What is Google ADK and how is it used?',
      'Calculate 18% GST on ₹12,500',
      'Analyze this text: Building useful agents is exciting.'
    ]
  },
  smartstudy: {
    title: 'Study with <em>intention.</em>',
    description: 'A coordinated system of AI agents that turns your syllabus, available time and goals into a realistic study plan.',
    model: 'GEMINI · MULTI-AGENT', crumb: 'SMARTSTUDY PLANNER', panel: 'Study planning',
    welcome: 'Your study plan starts here.',
    subtitle: 'Use the planning form on the right, or describe your exam directly.',
    suggestions: [
      'Plan 5 days of Python revision, 2 hours daily, beginner level.',
      'Make a 3-day study plan for matrices and calculus, intermediate level.'
    ]
  }
};

let active = 'assistant';
let sending = false;
let accessCode = '';
const sessions = { assistant: null, smartstudy: null };
const history = { assistant: [], smartstudy: [] };
const $ = id => document.getElementById(id);
const navItems = [...document.querySelectorAll('[data-agent]')];

function render() {
  const m = modes[active];
  $('hero-title').innerHTML = m.title; // local hardcoded values only
  $('hero-description').textContent = m.description;
  $('hero-model').textContent = m.model;
  $('crumb').textContent = m.crumb;
  $('panel-title').textContent = m.panel;
  $('welcome-heading').textContent = m.welcome;
  $('welcome-subtitle').textContent = m.subtitle;
  $('context-title').textContent = active === 'assistant' ? 'Toolset' : 'Plan builder';
  $('context-badge').textContent = active === 'assistant' ? '03 ACTIVE TOOLS' : 'MULTI-AGENT';
  $('assistant-context').classList.toggle('hidden', active !== 'assistant');
  $('study-context').classList.toggle('hidden', active !== 'smartstudy');
  $('message-input').placeholder = active === 'assistant' ? 'Ask the agent anything…' : 'Describe your exam or study goals…';
  navItems.forEach(button => {
    const isSelected = button.dataset.agent === active;
    button.classList.toggle('active', isSelected);
    button.setAttribute('aria-pressed', String(isSelected));
  });
  const suggestions = $('suggestions');
  suggestions.replaceChildren();
  m.suggestions.forEach(prompt => {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = prompt;
    button.addEventListener('click', () => {
      $('message-input').value = prompt;
      $('message-input').focus();
    });
    suggestions.appendChild(button);
  });
  renderMessages();
}


// Convert a small, useful subset of Markdown to real DOM elements. We never
// interpret model-supplied HTML: all user/model text is inserted as text nodes.
function appendInline(parent, value) {
  const token = /\[([^\]\n]+)\]\((https?:\/\/[^\s)]+)\)|\*\*(.+?)\*\*|__(.+?)__|`([^`\n]+)`|\*([^*\n]+)\*|_([^_\n]+)_/g;
  let previous = 0;
  for (const match of value.matchAll(token)) {
    const offset = match.index;
    if (offset > previous) parent.append(document.createTextNode(value.slice(previous, offset)));
    if (match[1] && match[2]) {
      const link = document.createElement('a');
      link.textContent = match[1];
      link.href = match[2]; // regex only accepts http(s) URLs
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      parent.append(link);
    } else {
      const element = document.createElement(match[5] ? 'code' : (match[6] || match[7]) ? 'em' : 'strong');
      element.textContent = match[3] || match[4] || match[5] || match[6] || match[7];
      parent.append(element);
    }
    previous = offset + match[0].length;
  }
  if (previous < value.length) parent.append(document.createTextNode(value.slice(previous)));
}

function markdownContent(raw) {
  const fragment = document.createDocumentFragment();
  const lines = String(raw).replace(/\r\n?/g, '\n').split('\n');
  let paragraph = [];
  function flushParagraph() {
    if (!paragraph.length) return;
    const element = document.createElement('p');
    paragraph.forEach((line, index) => {
      if (index) element.append(document.createElement('br'));
      appendInline(element, line);
    });
    fragment.append(element);
    paragraph = [];
  }
  function tableCells(line) {
    return line.replace(/^\s*\|/, '').replace(/\|\s*$/, '').split('|').map(cell => cell.trim());
  }
  function tableDivider(line) {
    const columns = tableCells(line);
    return columns.length > 1 && columns.every(cell => /^:?-{3,}:?$/.test(cell));
  }
  let index = 0;
  while (index < lines.length) {
    const line = lines[index];
    const trimmed = line.trim();
    if (!trimmed) { flushParagraph(); index++; continue; }
    const fence = trimmed.match(/^```\s*([A-Za-z0-9_+.-]*)\s*$/);
    if (fence) {
      flushParagraph(); index++;
      const codeLines = [];
      while (index < lines.length && !/^\s*```/.test(lines[index])) codeLines.push(lines[index++]);
      if (index < lines.length) index++;
      const pre = document.createElement('pre');
      const code = document.createElement('code');
      code.textContent = codeLines.join('\n');
      pre.append(code);
      fragment.append(pre);
      continue;
    }
    if (index + 1 < lines.length && line.includes('|') && tableDivider(lines[index + 1])) {
      flushParagraph();
      const headings = tableCells(line);
      const table = document.createElement('table');
      const thead = document.createElement('thead');
      const headerRow = document.createElement('tr');
      headings.forEach(value => {
        const th = document.createElement('th'); appendInline(th, value); headerRow.append(th);
      });
      thead.append(headerRow); table.append(thead);
      const tbody = document.createElement('tbody');
      index += 2;
      while (index < lines.length && lines[index].includes('|') && lines[index].trim()) {
        const tr = document.createElement('tr');
        tableCells(lines[index]).slice(0, headings.length).forEach(value => {
          const td = document.createElement('td'); appendInline(td, value); tr.append(td);
        });
        tbody.append(tr); index++;
      }
      table.append(tbody); fragment.append(table);
      continue;
    }
    const heading = trimmed.match(/^(#{1,6})\s+(.+)$/);
    if (heading) {
      flushParagraph();
      const el = document.createElement('h' + Math.min(4, heading[1].length + 1));
      appendInline(el, heading[2]); fragment.append(el); index++; continue;
    }
    if (/^([-*_]\s*){3,}$/.test(trimmed)) {
      flushParagraph(); fragment.append(document.createElement('hr')); index++; continue;
    }
    const list = line.match(/^\s*(?:([-*+])\s+|(\d+)[.)]\s+)(.*)$/);
    if (list) {
      flushParagraph();
      const ordered = Boolean(list[2]);
      const container = document.createElement(ordered ? 'ol' : 'ul');
      if (ordered) container.start = Math.max(1, Number(list[2]));
      while (index < lines.length) {
        const item = lines[index].match(/^\s*(?:([-*+])\s+|(\d+)[.)]\s+)(.*)$/);
        if (!item || Boolean(item[2]) !== ordered) break;
        const li = document.createElement('li'); appendInline(li, item[3]);
        container.append(li); index++;
      }
      fragment.append(container);
      continue;
    }
    const quote = trimmed.match(/^>\s?(.*)$/);
    if (quote) {
      flushParagraph();
      const blockquote = document.createElement('blockquote');
      const quoteLines = [];
      while (index < lines.length && /^\s*>/.test(lines[index])) {
        quoteLines.push(lines[index].replace(/^\s*>\s?/, ''));
        index++;
      }
      appendInline(blockquote, quoteLines.join(' ')); fragment.append(blockquote);
      continue;
    }
    paragraph.push(line);
    index++;
  }
  flushParagraph();
  return fragment;
}

function renderMessages() {
  const log = $('messages');
  const welcome = $('welcome');
  log.replaceChildren();
  welcome.classList.toggle('hidden', history[active].length > 0);
  log.appendChild(welcome);
  for (const item of history[active]) {
    const message = document.createElement('div');
    message.className = `message ${item.role}`;
    const label = document.createElement('div');
    label.className = 'role';
    label.textContent = item.role === 'user' ? 'YOU' : item.role === 'loading' ? 'THINKING' : active === 'assistant' ? 'PERSONAL ASSISTANT' : 'SMARTSTUDY';
    const bubble = document.createElement('div');
    bubble.className = 'bubble';
    if (item.role === 'agent') {
      bubble.classList.add('markdown');
      bubble.append(markdownContent(item.text));
    } else {
      bubble.textContent = item.text;
    }
    message.append(label, bubble);
    log.appendChild(message);
  }
  log.scrollTop = log.scrollHeight;
}

function setBusy(value) {
  sending = value;
  $('send-button').disabled = value;
  $('send-button').innerHTML = value ? 'WORKING <span>···</span>' : 'SEND <span>↗</span>';
  $('reset-chat').disabled = value;
  $('study-form').querySelector('button[type=submit]').disabled = value;
}

async function send(message) {
  const text = message.trim();
  if (!text || sending) return;
  const target = active;
  history[target].push({ role: 'user', text });
  history[target].push({ role: 'loading', text: target === 'smartstudy' ? 'Coordinating specialist agents…' : 'Working on your request…' });
  renderMessages();
  setBusy(true);
  try {
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...(accessCode ? { 'X-App-Access-Code': accessCode } : {}) },
      credentials: 'same-origin',
      body: JSON.stringify({ agent: target, message: text, session_id: sessions[target] }),
    });
    const data = await res.json();
    if (!res.ok) {
      if (res.status === 401) $('access-dialog').showModal();
      throw new Error(typeof data.detail === 'string' ? data.detail : `Request failed (${res.status})`);
    }
    sessions[target] = data.session_id;
    history[target][history[target].length - 1] = { role: 'agent', text: data.reply };
  } catch (error) {
    history[target][history[target].length - 1] = {
      role: 'agent', text: `Request could not complete. ${error.message || 'Please try again.'}`
    };
  } finally {
    setBusy(false);
    renderMessages();
  }
}

navItems.forEach(button => button.addEventListener('click', () => {
  if (sending || button.dataset.agent === active) return;
  active = button.dataset.agent;
  render();
}));

$('reset-chat').addEventListener('click', () => {
  history[active] = [];
  sessions[active] = null;
  render();
});

$('chat-form').addEventListener('submit', event => {
  event.preventDefault();
  const text = $('message-input').value;
  if (!text.trim()) return;
  $('message-input').value = '';
  send(text);
});
$('message-input').addEventListener('keydown', event => {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault();
    if (!sending && $('message-input').value.trim()) $('chat-form').requestSubmit();
  }
});

$('study-form').addEventListener('submit', event => {
  event.preventDefault();
  const subject = $('subject').value.trim(), topics = $('topics').value.trim();
  if (!subject || !topics) return;
  const days = Number($('days').value), hours = Number($('hours').value);
  if (!Number.isFinite(days) || days < 1 || days > 60 || !Number.isFinite(hours) || hours < .5 || hours > 16) return;
  const message = `Create a complete personalized study plan for the following:\nSubject: ${subject}\nDays until exam: ${days}\nAvailable hours per day: ${hours}\nCurrent level: ${$('level').value}\nTopics: ${topics}\nUse precisely ${days} days, with daily time allocations, practice and final revision.`;
  send(message);
});

$('access-button').addEventListener('click', () => $('access-dialog').showModal());
$('cancel-access').addEventListener('click', () => $('access-dialog').close());
$('access-form').addEventListener('submit', event => {
  event.preventDefault();
  accessCode = $('access-code').value;
  $('access-code').value = '';
  $('access-dialog').close();
});

(async () => {
  try {
    const response = await fetch('/api/status');
    if (!response.ok) throw new Error('Status unavailable');
    const data = await response.json();
    for (const [mode, ready] of [['assistant', data.assistant_ready], ['smartstudy', data.smartstudy_ready]]) {
      $(`${mode}-dot`).classList.add(ready ? 'ready' : 'missing');
      $(`${mode}-status`).textContent = ready ? 'Ready' : 'Not set';
    }
    if (data.access_code_required) $('access-dialog').showModal();
  } catch (e) {
    $('assistant-status').textContent = 'Offline';
    $('smartstudy-status').textContent = 'Offline';
  }
})();

render();
