// mailer.js
require('dotenv').config();
const nodemailer = require('nodemailer');
const axios = require('axios');

const MODE = process.env.MAILER_MODE || 'smtp';

let transporter = null;
if (MODE === 'smtp') {
  transporter = nodemailer.createTransport({
    host: process.env.SMTP_HOST,
    port: Number(process.env.SMTP_PORT || 465),
    secure: String(process.env.SMTP_SECURE) === 'true',
    auth: {
      user: process.env.SMTP_USER,
      pass: process.env.SMTP_PASS
    },
    tls: {
      // 某些内网自签证书环境可放开，但建议按需配置
      rejectUnauthorized: true
    }
  });
}

const MAIL_FROM = process.env.MAIL_FROM || 'Monitor <no-reply@example.com>';
const PREFIX = process.env.MAIL_SUBJECT_PREFIX || '[Monitor]';

function buildHtml({ title, subtitle, lines }) {
  // 极简模板（可按你的品牌色改）
  const rows = lines.map(l => `<tr><td style="padding:6px 0;color:#2f3b56;">${l}</td></tr>`).join('');
  return `
  <div style="font-family:Helvetica,Arial,'PingFang SC','Microsoft YaHei',sans-serif;padding:20px;background:#f6f8fb;">
    <table width="640" align="center" style="background:#fff;border-radius:12px;padding:24px;border:1px solid #eef2f7;">
      <tr>
        <td style="text-align:center;">
          <img src="https://isofile-ch.oss-cn-shanghai.aliyuncs.com/logo.png" width="120" style="margin:6px 0 12px 0;" />
          <div style="font-size:18px;font-weight:700;color:#1b388f;">${title}</div>
          <div style="font-size:13px;color:#6a7c99;margin-top:4px;">${subtitle || ''}</div>
          <div style="height:1px;background:#eef0f3;margin:16px 0;"></div>
        </td>
      </tr>
      ${rows}
      <tr><td style="height:12px;"></td></tr>
      <tr>
        <td style="font-size:12px;color:#a1a9b6;text-align:center;">
          本邮件由系统自动发送，请勿直接回复。
        </td>
      </tr>
    </table>
  </div>`;
}

async function sendMail({ to, subject, html, text }) {
  const recipients = Array.isArray(to) ? to.join(',') : String(to);
  const finalSubject = `${PREFIX} ${subject}`;

  if (MODE === 'api') {
    // 你的公司邮件网关：约定 POST json
    await axios.post(process.env.MAIL_API_URL, {
      to: recipients,
      from: MAIL_FROM,
      subject: finalSubject,
      html,
      text
    }, {
      headers: { 'x-api-key': process.env.MAIL_API_KEY }
    });
    return;
  }

  // SMTP
  await transporter.sendMail({
    from: MAIL_FROM,
    to: recipients,
    subject: finalSubject,
    html,
    text
  });
}

module.exports = { sendMail, buildHtml };
