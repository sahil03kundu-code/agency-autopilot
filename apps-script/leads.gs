/**
 * Lead agent (free, runs inside Google). Attach to the Google Sheet that collects your Google Form answers:
 * Sheet > Extensions > Apps Script > paste this > set the 5 values below > Triggers > add "onFormSubmit",
 * event source "From spreadsheet", event type "On form submit".
 *
 * On every enquiry it: scores the lead, emails the person a reply (booking link if they fit),
 * emails you, and opens a GitHub issue in your repo (your free CRM). Zero AI tokens, zero cost.
 * Gmail free quota: about 100 emails a day, plenty to start.
 *
 * Form questions (titles must match, see README):
 *   Name | Business name | Type of business | What do you need? | Budget | When do you want it live? |
 *   WhatsApp number | Email | Anything else?
 */
var CONFIG = {
  COMPANY: 'BuildBharat Studio',                    // CHANGE-ME same as config/business.yaml
  OWNER_EMAIL: 'hello@example.com',                 // CHANGE-ME where lead alerts go
  BOOKING_URL: 'https://cal.com/your-name/20min',   // CHANGE-ME
  WHATSAPP: '919999999999',                         // CHANGE-ME
  GITHUB_REPO: 'sahil03kundu-code/agency-autopilot' // GitHub token goes in Project Settings > Script properties as GITHUB_TOKEN
};

function v(e, q) { return ((e.namedValues[q] || [''])[0] || '').toString().trim(); }

// Answer options must match the form exactly (see README).
var BUDGET_POINTS = { 'Under ₹15k': 0, '₹15k–40k': 30, '₹40k–1.2L': 40, '₹1.2L+': 40, 'Not sure': 10 };
var WHEN_POINTS = { 'This month': 30, 'In 1–3 months': 15, 'Just exploring': 0 };

function score(e) {
  var b = v(e, 'Budget'), w = v(e, 'When do you want it live?');
  var s = (BUDGET_POINTS[b] || 0) + (WHEN_POINTS[w] || 0), why = ['budget ' + (b || '?'), 'timing ' + (w || '?')];
  if (v(e, 'WhatsApp number')) { s += 15; why.push('gave WhatsApp'); }
  if (v(e, 'Anything else?').length > 20) { s += 15; why.push('wrote details'); }
  return { score: s, hot: s >= 55, why: why.join(', ') };
}

function onFormSubmit(e) {
  var name = v(e, 'Name') || 'there', biz = v(e, 'Business name'), email = v(e, 'Email');
  var sc = score(e);
  var fields = ['Name','Business name','Type of business','What do you need?','Budget',
                'When do you want it live?','WhatsApp number','Email','Anything else?'];
  var body = fields.map(function (f) { return '**' + f + ':** ' + (v(e, f) || '-'); }).join('\n');
  body += '\n\n**Score:** ' + sc.score + '/100 (' + sc.why + ')';

  if (email) {
    var reply = sc.hot
      ? 'Hi ' + name + ',\n\nThanks for contacting ' + CONFIG.COMPANY + '! From what you shared, we can help. ' +
        'Pick a time for a free 20 minute call: ' + CONFIG.BOOKING_URL + '\n\nOr WhatsApp us: https://wa.me/' + CONFIG.WHATSAPP
      : 'Hi ' + name + ',\n\nThanks for contacting ' + CONFIG.COMPANY + '! We\'ll get back to you within one working day. ' +
        'If it\'s urgent, WhatsApp us: https://wa.me/' + CONFIG.WHATSAPP;
    MailApp.sendEmail(email, 'Thanks for contacting ' + CONFIG.COMPANY, reply + '\n\n' + CONFIG.COMPANY);
  }
  MailApp.sendEmail(CONFIG.OWNER_EMAIL, (sc.hot ? '🔥 HOT lead: ' : 'New lead: ') + biz + ' (' + sc.score + ')',
                    body.replace(/\*\*/g, ''));

  var token = PropertiesService.getScriptProperties().getProperty('GITHUB_TOKEN');
  if (token) {
    UrlFetchApp.fetch('https://api.github.com/repos/' + CONFIG.GITHUB_REPO + '/issues', {
      method: 'post', contentType: 'application/json', muteHttpExceptions: true,
      headers: { Authorization: 'Bearer ' + token, Accept: 'application/vnd.github+json' },
      payload: JSON.stringify({ title: biz + ' (' + name + ')', body: body,
        labels: ['lead', 'stage:new', sc.hot ? 'hot' : 'warm'] })
    });
  }
}
