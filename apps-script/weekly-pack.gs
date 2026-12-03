/**
 * Weekly posting pack email (free, runs inside Google).
 * Paste into the same Apps Script project as leads.gs (File > New > Script), then
 * Triggers > Add trigger > function "sendWeeklyPack" > Time-driven > Week timer > Every Saturday > 2pm to 3pm.
 * Run it once by hand first to allow the permissions.
 */
var PACK = {
  SITE: 'https://buildnest-studio.netlify.app',   // same as site_url in config/business.yaml
  TO: 'buildnest.stu@gmail.com'
};

function sendWeeklyPack() {
  var res = UrlFetchApp.fetch(PACK.SITE + '/posts/latest.json', { muteHttpExceptions: true });
  if (res.getResponseCode() !== 200) {
    MailApp.sendEmail(PACK.TO, 'Posting pack: could not load', 'Open ' + PACK.SITE + '/posts/ to check.');
    return;
  }
  var data = JSON.parse(res.getContentText());
  var esc = function (s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); };
  var rows = data.posts.map(function (p) {
    var d = new Date(p.date + 'T00:00:00');
    return '<div style="border:1px solid #ddd;border-radius:10px;padding:12px;margin:0 0 14px">' +
      '<b>' + Utilities.formatDate(d, 'Asia/Kolkata', 'EEE d MMM') + ' · ' + esc(p.time) + ' IST</b><br>' +
      '<img src="' + esc(p.image_url) + '" width="280" style="border-radius:8px;margin:8px 0"><br>' +
      '<div style="white-space:pre-wrap;background:#f5f5f5;padding:8px;border-radius:6px">' + esc(p.caption) + '</div></div>';
  }).join('');
  var html = '<p>Your posts for the coming week (' + data.posts.length + '). Open the <a href="' + data.pack_url +
    '">posting pack</a> on your phone for copy buttons and image downloads, then schedule each in Meta Business Suite ' +
    '(Facebook + Instagram together).</p>' + rows;
  MailApp.sendEmail({ to: PACK.TO, subject: 'Posting pack: ' + data.posts.length + ' posts to schedule', htmlBody: html });
}
