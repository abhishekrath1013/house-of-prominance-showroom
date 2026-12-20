// Vercel serverless function: receives the "Request a visit" form and emails it via Resend.
// Required env vars (Vercel -> Project -> Settings -> Environment Variables):
//   RESEND_API_KEY   your Resend API key (https://resend.com)
//   VISIT_TO         where enquiries go (default: hop@prominance.com)
//   VISIT_FROM       verified sender, e.g. "House of Prominance <noreply@yourdomain.com>"
const hits = new Map(); // tiny in-memory rate limit (per warm instance)

// Indian mobile -> "+91XXXXXXXXXX" (accepts 10 digits, leading 0, 91 or +91 prefix), or '' if invalid.
const normPhone = (raw) => {
  const t = String(raw || '').trim().replace(/[\s\-().]/g, '');
  if (!/^\+?\d+$/.test(t)) return '';
  let d = t.replace(/\D/g, '');
  if (t[0] === '+') return d.length === 12 && d.startsWith('91') ? '+' + d : '';
  if (d.startsWith('00')) d = d.slice(2);
  if (d.length === 10) return '+91' + d;
  if (d.length === 11 && d[0] === '0') return '+91' + d.slice(1);
  if (d.length === 12 && d.startsWith('91')) return '+' + d;
  return '';
};

module.exports = async (req, res) => {
  if (req.method !== 'POST') return res.status(405).json({ success: false });
  const b = req.body || {};
  if (b.website) return res.status(200).json({ success: true }); // honeypot

  const ip = (req.headers['x-forwarded-for'] || '').split(',')[0].trim();
  const now = Date.now();
  if (hits.get(ip) && now - hits.get(ip) < 30000) return res.status(429).json({ success: false });

  const clean = (v, n = 200) => String(v || '').replace(/[\r\n]+/g, ' ').trim().slice(0, n);
  const name = clean(b.name), phone = normPhone(clean(b.phone, 30)), email = clean(b.email), coll = clean(b.collection);
  if (name.length < 2 || !phone || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email))
    return res.status(400).json({ success: false });

  const key = process.env.RESEND_API_KEY;
  if (!key) return res.status(500).json({ success: false, error: 'Mail is not configured' });

  const esc = (t) => t.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const r = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: `Bearer ${key}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      from: process.env.VISIT_FROM || 'House of Prominance <onboarding@resend.dev>',
      to: [process.env.VISIT_TO || 'hop@prominance.com'],
      reply_to: email,
      subject: `Visit request: ${name}`,
      html: `<p><b>New visit request - House of Prominance Delhi</b></p>
<p>Name: ${esc(name)}<br>Phone: ${esc(phone)}<br>Email: ${esc(email)}<br>Collection: ${esc(coll || 'Not specified')}</p>`,
    }),
  });
  if (!r.ok) return res.status(502).json({ success: false });
  hits.set(ip, now);
  return res.status(200).json({ success: true });
};
