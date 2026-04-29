// index.js
require('dotenv').config();
const express = require('express');
const axios = require('axios');
const cron = require('node-cron');
const { pool } = require('./db');
const { sendMail, buildHtml } = require('./mailer');

const app = express();
app.use(express.json());

// 工具函数
const ok = (data) => ({ success: true, data });
const err = (message) => ({ success: false, message });

// ===== Targets =====

// 列表（分页/筛选）
app.get('/api/targets', async (req, res) => {
  const page = Math.max(parseInt(req.query.page || '1', 10), 1);
  const pageSize = Math.min(Math.max(parseInt(req.query.pageSize || '10', 10), 1), 100);
  const env = req.query.env || '';
  const status = req.query.status; // 可传 '0' or '1'
  const offset = (page - 1) * pageSize;

  let where = 'WHERE 1=1';
  const params = [];
  if (env) { where += ' AND env=?'; params.push(env); }
  if (status === '0' || status === '1') { where += ' AND last_status=?'; params.push(Number(status)); }

  try {
    const [rows] = await pool.query(
      `SELECT SQL_CALC_FOUND_ROWS * FROM targets ${where} ORDER BY updated_at DESC LIMIT ? OFFSET ?`,
      [...params, pageSize, offset]
    );
    const [[{ 'FOUND_ROWS()': total }]] = await pool.query('SELECT FOUND_ROWS()');

    res.json(ok({ list: rows, page, pageSize, total }));
  } catch (e) {
    res.status(500).json(err(e.message));
  }
});

// 详情
app.get('/api/targets/:id', async (req, res) => {
  try {
    const [rows] = await pool.query('SELECT * FROM targets WHERE id=?', [req.params.id]);
    if (!rows.length) return res.status(404).json(err('Not Found'));
    res.json(ok(rows[0]));
  } catch (e) {
    res.status(500).json(err(e.message));
  }
});

// 新增
app.post('/api/targets', async (req, res) => {
  const {
    name, env, url, method = 'GET',
    expectedCode = 200, headers = null,
    intervalSeconds = 60, enabled = 1
  } = req.body;

  if (!name || !env || !url) return res.status(400).json(err('name/env/url are required'));
  try {
    const [ret] = await pool.query(
      `INSERT INTO targets (name, env, url, method, expected_code, headers, interval_seconds, enabled)
       VALUES(?,?,?,?,?,?,?,?)`,
      [name, env, url, method, expectedCode, headers ? JSON.stringify(headers) : null, intervalSeconds, enabled ? 1 : 0]
    );
    const [rows] = await pool.query('SELECT * FROM targets WHERE id=?', [ret.insertId]);
    res.json(ok(rows[0]));
  } catch (e) {
    res.status(500).json(err(e.message));
  }
});

// 更新
app.put('/api/targets/:id', async (req, res) => {
  const {
    name, env, url, method, expectedCode,
    headers, intervalSeconds, enabled
  } = req.body;
  try {
    await pool.query(
      `UPDATE targets SET
        name=COALESCE(?, name),
        env=COALESCE(?, env),
        url=COALESCE(?, url),
        method=COALESCE(?, method),
        expected_code=COALESCE(?, expected_code),
        headers=COALESCE(?, headers),
        interval_seconds=COALESCE(?, interval_seconds),
        enabled=COALESCE(?, enabled)
       WHERE id=?`,
      [
        name ?? null, env ?? null, url ?? null, method ?? null, expectedCode ?? null,
        headers ? JSON.stringify(headers) : null,
        intervalSeconds ?? null,
        typeof enabled === 'boolean' ? (enabled ? 1 : 0) : null,
        req.params.id
      ]
    );
    const [rows] = await pool.query('SELECT * FROM targets WHERE id=?', [req.params.id]);
    if (!rows.length) return res.status(404).json(err('Not Found'));
    res.json(ok(rows[0]));
  } catch (e) {
    res.status(500).json(err(e.message));
  }
});

// 删除
app.delete('/api/targets/:id', async (req, res) => {
  try {
    await pool.query('DELETE FROM targets WHERE id=?', [req.params.id]);
    res.json(ok(true));
  } catch (e) {
    res.status(500).json(err(e.message));
  }
});

// ===== Contacts & Subscriptions =====

app.get('/api/contacts', async (_req, res) => {
  try {
    const [rows] = await pool.query('SELECT * FROM contacts ORDER BY created_at DESC');
    res.json(ok(rows));
  } catch (e) {
    res.status(500).json(err(e.message));
  }
});

app.post('/api/contacts', async (req, res) => {
  const { name, email, enabled = 1 } = req.body;
  if (!name || !email) return res.status(400).json(err('name/email required'));
  try {
    const [ret] = await pool.query(
      'INSERT INTO contacts (name, email, enabled) VALUES(?,?,?)',
      [name, email, enabled ? 1 : 0]
    );
    const [rows] = await pool.query('SELECT * FROM contacts WHERE id=?', [ret.insertId]);
    res.json(ok(rows[0]));
  } catch (e) {
    res.status(500).json(err(e.message));
  }
});

app.put('/api/contacts/:id', async (req, res) => {
  const { name, email, enabled } = req.body;
  try {
    await pool.query(
      `UPDATE contacts SET
        name=COALESCE(?, name),
        email=COALESCE(?, email),
        enabled=COALESCE(?, enabled)
       WHERE id=?`,
      [name ?? null, email ?? null, typeof enabled === 'boolean' ? (enabled ? 1 : 0) : null, req.params.id]
    );
    const [rows] = await pool.query('SELECT * FROM contacts WHERE id=?', [req.params.id]);
    if (!rows.length) return res.status(404).json(err('Not Found'));
    res.json(ok(rows[0]));
  } catch (e) {
    res.status(500).json(err(e.message));
  }
});

app.delete('/api/contacts/:id', async (req, res) => {
  try {
    await pool.query('DELETE FROM contacts WHERE id=?', [req.params.id]);
    res.json(ok(true));
  } catch (e) {
    res.status(500).json(err(e.message));
  }
});

app.get('/api/subscriptions/:targetId', async (req, res) => {
  try {
    const [rows] = await pool.query(
      `SELECT s.id, c.id AS contact_id, c.name, c.email, c.enabled
       FROM subscriptions s
       JOIN contacts c ON s.contact_id=c.id
       WHERE s.target_id=?`, [req.params.targetId]
    );
    res.json(ok(rows));
  } catch (e) {
    res.status(500).json(err(e.message));
  }
});

app.post('/api/subscriptions', async (req, res) => {
  const { targetId, contactId } = req.body;
  if (!targetId || !contactId) return res.status(400).json(err('targetId/contactId required'));
  try {
    await pool.query('INSERT IGNORE INTO subscriptions (target_id, contact_id) VALUES(?,?)', [targetId, contactId]);
    res.json(ok(true));
  } catch (e) {
    res.status(500).json(err(e.message));
  }
});
// 手动触发一次检测
app.post('/api/targets/:id/check', async (req, res) => {
  try {
    const [rows] = await pool.query('SELECT * FROM targets WHERE id=?', [req.params.id]);
    if (!rows.length) return res.status(404).json({ success: false, message: 'Not Found' });

    const t = rows[0];
    // 运行一次检测（会顺带写 last_status / alerts / 发邮件，逻辑与心跳一致）
    const result = await checkOneTarget(t);

    // 返回最新状态（再查一次，拿到更新后的 last_status 等）
    const [after] = await pool.query('SELECT * FROM targets WHERE id=?', [req.params.id]);
    return res.json({ success: true, data: { result, target: after[0] } });
  } catch (e) {
    return res.status(500).json({ success: false, message: e.message });
  }
});
app.delete('/api/subscriptions/:id', async (req, res) => {
  try {
    await pool.query('DELETE FROM subscriptions WHERE id=?', [req.params.id]);
    res.json(ok(true));
  } catch (e) {
    res.status(500).json(err(e.message));
  }
});

// ===== 心跳任务（只在一个实例上跑） =====

async function checkOneTarget(t) {
  const started = Date.now();
  let status = 0, message = '', respMs = null;

  try {
    const ctrl = new AbortController();
    const timeout = setTimeout(() => ctrl.abort(), Number(process.env.DEFAULT_TIMEOUT_MS || 6000));

    const resp = await axios({
      url: t.url,
      method: t.method || 'GET',
      headers: t.headers ? JSON.parse(t.headers) : undefined,
      signal: ctrl.signal,
      validateStatus: () => true
    });

    clearTimeout(timeout);
    respMs = Date.now() - started;

    if (resp.status === t.expected_code) {
      status = 1;
      message = `OK (${resp.status})`;
    } else {
      message = `Unexpected status ${resp.status}, expect ${t.expected_code}`;
    }
  } catch (e) {
    respMs = Date.now() - started;
    const reason = e?.message || e?.code || String(e);
    message = `ERR: ${reason}`;
  }

  // 更新 target 最新状态
  await pool.query(
    `UPDATE targets SET last_status=?, last_checked_at=NOW(), last_message=? WHERE id=?`,
    [status, message.slice(0, 1000), t.id]
  );

  // 记一条历史
  await pool.query(
    `INSERT INTO alerts (target_id, status, response_ms, message) VALUES(?,?,?,?)`,
    [t.id, status, respMs, message.slice(0, 1000)]
  );

  // 触发告警（状态从 1 -> 0 时，或首次检查为 0 时）—— 简化逻辑，可自行增强
  if (status === 0 && (t.last_status === 1 || t.last_status === null)) {
    const [subs] = await pool.query(
      `SELECT c.email FROM subscriptions s JOIN contacts c ON s.contact_id=c.id
       WHERE s.target_id=? AND c.enabled=1`, [t.id]
    );
    const emails = subs.map(s => s.email);
    if (emails.length) {
      const html = buildHtml({
        title: '监控告警：目标不可用',
        subtitle: `${t.name} (${t.env})`,
        lines: [
          `<b>目标地址：</b> ${t.url}`,
          `<b>期望状态码：</b> ${t.expected_code}`,
          `<b>当前状态：</b> 异常`,
          `<b>耗时(ms)：</b> ${respMs ?? '-'}`,
          `<b>详情：</b> ${message}`
        ]
      });
      try {
        await sendMail({
          to: emails,
          subject: `目标异常 - ${t.name} [${t.env}]`,
          html
        });
        console.log(`[MAIL] DOWN sent -> ${emails.join(', ')}`);
      } catch (e) {
        console.error('[MAIL] send failed:', e.message);
      }
    }
  }

  // 恢复提醒
  if (String(process.env.RECOVERY_EMAIL) === 'true' && status === 1 && t.last_status === 0) {
    const [subs] = await pool.query(
      `SELECT c.email FROM subscriptions s JOIN contacts c ON s.contact_id=c.id
       WHERE s.target_id=? AND c.enabled=1`, [t.id]
    );
    const emails = subs.map(s => s.email);
    if (emails.length) {
      const html = buildHtml({
        title: '监控恢复：目标可用',
        subtitle: `${t.name} (${t.env})`,
        lines: [
          `<b>目标地址：</b> ${t.url}`,
          `<b>当前状态：</b> 正常`,
          `<b>耗时(ms)：</b> ${respMs ?? '-'}`,
          `<b>说明：</b> 服务恢复正常`
        ]
      });
      try {
        await sendMail({
          to: emails,
          subject: `目标恢复 - ${t.name} [${t.env}]`,
          html
        });
        console.log(`[MAIL] RECOVERY sent -> ${emails.join(', ')}`);
      } catch (e) {
        console.error('[MAIL] send failed:', e.message);
      }
    }
  }

  return { status, message, respMs };
}

async function runHeartbeat() {
  try {
    const [rows] = await pool.query(
      `SELECT * FROM targets WHERE enabled=1`
    );
    // 简单串行执行（目标较多可改并发 + 限流）
    for (const t of rows) {
      // 按每个目标自己的间隔节流：只在超过 interval_seconds 才检查
      if (!t.last_checked_at || (Date.now() - new Date(t.last_checked_at).getTime()) / 1000 >= t.interval_seconds) {
        await checkOneTarget(t);
      }
    }
  } catch (e) {
    console.error('Heartbeat error:', e.message);
  }
}

if (String(process.env.HEARTBEAT_WORKER) === '1') {
  // 每 30 秒扫描一次需要检查的目标
  cron.schedule('*/30 * * * * *', runHeartbeat);
  console.log('[Heartbeat] worker enabled.');
}

app.post('/api/dev/send-test-email', async (req, res) => {
  try {
    const to = req.body.to || process.env.SMTP_USER; // 默认发给自己
    await sendMail({
      to,
      subject: '邮件通道自测',
      html: buildHtml({
        title: '邮件通道自测',
        subtitle: 'monitor-svc',
        lines: ['如果你能看到这封邮件，说明 SMTP 配置 OK 🎉']
      })
    });
    res.json({ ok: true });
  } catch (e) {
    res.status(500).json({ ok: false, message: e.message });
  }
});
// 最近 N 条
app.get('/api/alerts', async (req, res) => {
  const targetId = req.query.targetId;
  const page = Math.max(parseInt(req.query.page || '1', 10), 1);
  const pageSize = Math.min(Math.max(parseInt(req.query.pageSize || '20', 10), 1), 200);
  const offset = (page - 1) * pageSize;

  let where = 'WHERE 1=1';
  const params = [];
  if (targetId) { where += ' AND target_id=?'; params.push(targetId); }

  try {
    const [rows] = await pool.query(
      `SELECT SQL_CALC_FOUND_ROWS * FROM alerts
       ${where}
       ORDER BY checked_at DESC
       LIMIT ? OFFSET ?`,
      [...params, pageSize, offset]
    );
    const [[{ 'FOUND_ROWS()': total }]] = await pool.query('SELECT FOUND_ROWS()');
    res.json({ success: true, data: { list: rows, page, pageSize, total }});
  } catch (e) {
    res.status(500).json({ success: false, message: e.message });
  }
});
// 启动
const port = Number(process.env.PORT || 8080);
app.listen(port, () => console.log(`monitor-svc listening on :${port}`));
