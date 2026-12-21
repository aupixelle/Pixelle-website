// Pixelle website worker.
// Serves the static site from public/ and handles one endpoint:
//   POST /api/lead  -> saves a contact form enquiry in Pipedrive as a lead,
//                      with the enquiry as a note and a "reply" task for Sid.
// Needs the secret PIPEDRIVE_API_TOKEN (Cloudflare dashboard > Workers >
// pixelle-website > Settings > Variables and Secrets). Without it the endpoint
// answers 503 and the form still emails the enquiry through Web3Forms.

const API = 'https://api.pipedrive.com/v1';
const TZ = 'Australia/Brisbane';
const ALLOWED_ORIGINS = ['https://pixelle.au', 'https://www.pixelle.au'];

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/api/lead') return handleLead(request, env, url);
    return env.ASSETS.fetch(request);
  },
};

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
  });

async function handleLead(request, env, url) {
  if (request.method !== 'POST') return json({ ok: false, error: 'Method not allowed' }, 405);

  // Only accept posts from the site itself (and preview builds on the same host).
  const origin = request.headers.get('Origin');
  if (origin && !ALLOWED_ORIGINS.includes(origin) && origin !== url.origin) {
    return json({ ok: false, error: 'Forbidden' }, 403);
  }
  if (!env.PIPEDRIVE_API_TOKEN) return json({ ok: false, error: 'CRM not configured' }, 503);

  let d;
  try {
    const text = await request.text();
    if (text.length > 20000) return json({ ok: false, error: 'Too large' }, 413);
    d = JSON.parse(text);
  } catch {
    return json({ ok: false, error: 'Bad request' }, 400);
  }

  const s = (v, max = 200) => String(v ?? '').trim().slice(0, max);
  const lead = {
    name: s(d.name, 120),
    business: s(d.business, 160),
    email: s(d.email, 200).toLowerCase(),
    phone: s(d.phone, 40),
    help: s(d.help, 200) || 'Not sure yet',
    budget: s(d.budget, 60) || 'Not sure yet',
    message: s(d.message, 5000),
    page: s(d.page, 300),
  };
  // Honeypot ticked: pretend it worked.
  if (d.botcheck) return json({ ok: true });
  if (!lead.name || !lead.message || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(lead.email)) {
    return json({ ok: false, error: 'Missing name, email or message' }, 400);
  }

  try {
    const pd = pipedrive(env.PIPEDRIVE_API_TOKEN);
    const orgId = lead.business ? await findOrCreateOrg(pd, lead.business) : null;
    const personId = await findOrCreatePerson(pd, lead, orgId);

    const title = `${lead.business || lead.name}: ${lead.help}`.slice(0, 250);
    const created = await pd('POST', '/leads', {
      title,
      person_id: personId,
      ...(orgId ? { organization_id: orgId } : {}),
      ...(budgetValue(lead.budget) ? { value: { amount: budgetValue(lead.budget), currency: 'AUD' } } : {}),
    });
    const leadId = created.id;

    const esc = (t) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    await pd('POST', '/notes', {
      lead_id: leadId,
      content:
        `<b>Website enquiry</b><br>` +
        `Help with: ${esc(lead.help)}<br>Budget: ${esc(lead.budget)}<br>` +
        `Phone: ${esc(lead.phone || '-')}<br>` +
        (lead.page ? `Page: ${esc(lead.page)}<br>` : '') +
        `<br>${esc(lead.message).replace(/\n/g, '<br>')}`,
    });

    await pd('POST', '/activities', {
      subject: `Reply to website enquiry from ${lead.name}`,
      type: lead.phone ? 'call' : 'email',
      due_date: replyDueDate(),
      lead_id: leadId,
      person_id: personId,
      note: 'The website promises a reply within one business day.',
    });

    return json({ ok: true });
  } catch (e) {
    console.error('Pipedrive error', e && e.message);
    return json({ ok: false, error: 'CRM error' }, 502);
  }
}

function pipedrive(token) {
  return async (method, path, body) => {
    const r = await fetch(API + path, {
      method,
      headers: { 'x-api-token': token, 'Content-Type': 'application/json', Accept: 'application/json' },
      body: body ? JSON.stringify(body) : undefined,
    });
    const j = await r.json().catch(() => ({}));
    if (!r.ok || j.success === false) throw new Error(`${method} ${path}: ${r.status} ${j.error || ''}`);
    return j.data;
  };
}

async function findOrCreatePerson(pd, lead, orgId) {
  const found = await pd('GET', `/persons/search?fields=email&exact_match=true&limit=1&term=${encodeURIComponent(lead.email)}`);
  const hit = found && found.items && found.items[0] && found.items[0].item;
  if (hit) return hit.id;
  const p = await pd('POST', '/persons', {
    name: lead.name,
    email: [{ value: lead.email, primary: true, label: 'work' }],
    ...(lead.phone ? { phone: [{ value: lead.phone, primary: true, label: 'mobile' }] } : {}),
    ...(orgId ? { org_id: orgId } : {}),
  });
  return p.id;
}

async function findOrCreateOrg(pd, name) {
  const found = await pd('GET', `/organizations/search?fields=name&exact_match=true&limit=1&term=${encodeURIComponent(name)}`);
  const hit = found && found.items && found.items[0] && found.items[0].item;
  if (hit) return hit.id;
  return (await pd('POST', '/organizations', { name })).id;
}

// Lower end of the budget the visitor picked, as the lead's rough value.
function budgetValue(b) {
  return { 'Under $1,500': 1000, '$1,500 to $3,000': 1500, '$3,000 to $5,000': 3000, '$5,000 plus': 5000 }[b] || 0;
}

// Today if it's a weekday before 3 pm in Brisbane, otherwise the next weekday.
function replyDueDate(now = new Date()) {
  const part = (d, o) => new Intl.DateTimeFormat('en-CA', { timeZone: TZ, ...o }).format(d);
  let d = new Date(now);
  const hour = Number(part(d, { hour: 'numeric', hourCycle: 'h23' }));
  const dow = (x) => part(x, { weekday: 'short' });
  if (hour >= 15 || ['Sat', 'Sun'].includes(dow(d))) {
    do d = new Date(d.getTime() + 86400000); while (['Sat', 'Sun'].includes(dow(d)));
  }
  return part(d, { year: 'numeric', month: '2-digit', day: '2-digit' });
}
