/* Two phones find each other by a link. The game sees the same "room" it always used.
   Way 1: straight from phone to phone. Way 2, the backup: through free public relays, encrypted with a key made from the link. */
(() => {
  const Q = window.LINKTEST || {},
    RELAYS = Q.relays || ['wss://broker.emqx.io:8084/mqtt', 'wss://broker.hivemq.com:8884/mqtt'],
    ICE = Q.ice || [{ urls: 'stun:stun.l.google.com:19302' }, { urls: 'stun:stun.cloudflare.com:3478' }],
    NORTC = !!Q.nortc || typeof RTCPeerConnection === 'undefined';
  const te = new TextEncoder(),
    td = new TextDecoder(),
    AB = 'abcdefghjkmnpqrstuvwxyz23456789',
    rid = (n) => [...crypto.getRandomValues(new Uint8Array(n))].map((b) => AB[b % AB.length]).join(''),
    ME = rid(14),
    now = () => performance.now(),
    clean = (s) => (/^[a-z0-9]{10,24}$/.test(s || '') ? s : '');
  /* one code for good: whoever opened the same link once always meets the others in the same place */
  let code = clean(location.hash.slice(1)),
    byLink = !!code;
  try {
    if (!code) code = clean(localStorage.idm_code);
  } catch (e) {}
  if (!code) code = rid(12);
  const keep = () => {
    try {
      localStorage.idm_code = code;
    } catch (e) {}
    try {
      history.replaceState(null, '', location.pathname + location.search + '#' + code);
    } catch (e) {}
  };
  keep();
  const st = (window.LINK = {
    code,
    byLink,
    /* the short tag makes chats show today's picture: they remember one picture for each address */
    url: () => location.origin + location.pathname + '?{{PIC}}#' + code,
    relays: 0,
    direct: 0,
    sent: 0,
    bytes: 0,
    up: false,
  });
  let key = null,
    TOP = '';
  const setup = (async () => {
    const h = new Uint8Array(await crypto.subtle.digest('SHA-256', te.encode('dream-mayhem/key/' + code))),
      t = new Uint8Array(await crypto.subtle.digest('SHA-256', te.encode('dream-mayhem/place/' + code)));
    key = await crypto.subtle.importKey('raw', h, 'AES-GCM', false, ['encrypt', 'decrypt']);
    TOP = 'dmayhem1/' + [...t.slice(0, 12)].map((b) => b.toString(16).padStart(2, '0')).join('');
  })();
  const seal = async (s) => {
      const iv = crypto.getRandomValues(new Uint8Array(12)),
        c = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, key, te.encode(s))),
        o = new Uint8Array(12 + c.length);
      o.set(iv);
      o.set(c, 12);
      return o;
    },
    unseal = async (b) => td.decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: b.slice(0, 12) }, key, b.slice(12)));
  /* ---- relay: the few bits of MQTT 3.1.1 that are needed */
  const str = (s) => {
      const b = te.encode(s);
      return [b.length >> 8, b.length & 255, ...b];
    },
    pack = (h, body) => {
      const L = [];
      let n = body.length;
      do {
        let d = n % 128;
        n = n >> 7;
        if (n) d |= 128;
        L.push(d);
      } while (n);
      const o = new Uint8Array(1 + L.length + body.length);
      o[0] = h;
      o.set(L, 1);
      o.set(body, 1 + L.length);
      return o;
    };
  function relay(url) {
    const r = { ok: false, ws: null, wait: 800, heard: new Map() };
    let buf = new Uint8Array(0),
      pg = 0,
      dead = 0;
    const pkt = (h, b) => {
      const k = h >> 4;
      if (k === 2) {
        if (b[1] !== 0) return r.ws.close();
        r.ws.send(pack(0x82, [0, 1, ...str(TOP + '/+'), 0]));
      } else if (k === 9) {
        r.ok = true;
        r.wait = 800;
        count();
        hello();
      } else if (k === 3) {
        const n = (b[0] << 8) | b[1],
          from = td
            .decode(b.slice(2, 2 + n))
            .split('/')
            .pop();
        if (from !== ME && b.length < 16000)
          unseal(b.slice(2 + n + (h & 6 ? 2 : 0)))
            .then((s) => {
              r.heard.set(from, now());
              got(from, JSON.parse(s), false);
            })
            .catch(() => {});
      }
    };
    r.open = () => {
      if ((r.ws && r.ws.readyState < 2) || document.hidden) return;
      let w;
      try {
        w = new WebSocket(url, 'mqtt');
      } catch (e) {
        return;
      }
      r.ws = w;
      w.binaryType = 'arraybuffer';
      buf = new Uint8Array(0);
      const t0 = setTimeout(() => {
        if (!r.ok) w.close();
      }, 9000);
      w.onopen = () => w.send(pack(0x10, [...str('MQTT'), 4, 2, 0, 40, ...str('dm' + rid(18))]));
      w.onmessage = (e) => {
        r.last = now();
        const a = new Uint8Array(e.data),
          j = new Uint8Array(buf.length + a.length);
        j.set(buf);
        j.set(a, buf.length);
        buf = j;
        for (;;) {
          if (buf.length < 2) return;
          let n = 0,
            m = 1,
            i = 1,
            d;
          do {
            if (i >= buf.length) return;
            d = buf[i++];
            n += (d & 127) * m;
            m *= 128;
          } while (d & 128 && i < 5);
          if (buf.length < i + n) return;
          const h = buf[0],
            b = buf.slice(i, i + n);
          buf = buf.slice(i + n);
          pkt(h, b);
        }
      };
      w.onclose = () => {
        clearTimeout(t0);
        if (r.ws !== w) return;
        r.ok = false;
        r.ws = null;
        count();
        if (!document.hidden) {
          clearTimeout(dead);
          dead = setTimeout(r.open, r.wait);
          r.wait = Math.min(15000, r.wait * 1.8);
        }
      };
      w.onerror = () => {};
    };
    r.pub = (u) => {
      if (r.ok && r.ws.readyState === 1 && r.ws.bufferedAmount < 60000) {
        const h = str(TOP + '/' + ME),
          b = new Uint8Array(h.length + u.length);
        b.set(h);
        b.set(u, h.length);
        r.ws.send(pack(0x30, b));
        st.sent++;
        st.bytes += b.length;
      }
    };
    r.tick = () => {
      if (r.ok && now() - (pg || 0) > 18000) {
        pg = now();
        r.ws.send(new Uint8Array([0xc0, 0]));
        if (now() - (r.last || 0) > 45000) r.ws.close();
      }
    };
    r.drop = () => {
      const w = r.ws;
      r.ws = null;
      r.ok = false;
      if (w)
        try {
          w.close();
        } catch (e) {}
      r.wait = 800;
    };
    return r;
  }
  const RS = RELAYS.map(relay),
    count = () => {
      st.relays = RS.filter((r) => r.ok).length;
      st.up = st.relays > 0;
      for (const f of CS) f(st.up);
    },
    CS = new Set();
  const say = async (o, all) => {
    if (!key || !st.up) return;
    const u = await seal(JSON.stringify(o));
    let L = RS.filter((r) => r.ok);
    if (!all && L.length > 1) {
      /* one relay is enough once we heard the others on it */ const P = [...LIVE.keys()],
        one = L.find((r) => P.length && P.every((p) => now() - (r.heard.get(p) || -1e9) < 6000));
      if (one) L = [one];
    }
    for (const r of L) r.pub(u);
  };
  /* ---- phone to phone */
  const LIVE = new Map(),
    PC = new Map(),
    good = (p) => {
      const c = PC.get(p);
      return !!c && c.dc && c.dc.readyState === 'open' && now() - c.at < 1500;
    };
  function pc(peer, ep) {
    let c = PC.get(peer);
    if (c && c.ep === ep) return c;
    if (c) shut(peer);
    const k = new RTCPeerConnection({ iceServers: ICE });
    c = { k, ep, dc: null, at: -1e9, t: now(), ice: [] };
    PC.set(peer, c);
    k.onicecandidate = (e) => {
      if (e.candidate) say({ k: 'rt', to: peer, ep, ice: e.candidate.toJSON() }, true);
    };
    k.onconnectionstatechange = () => {
      if (k.connectionState === 'failed' && PC.get(peer) === c) shut(peer);
    };
    const use = (d) => {
      c.dc = d;
      d.onmessage = (e) => {
        c.at = now();
        if (typeof e.data === 'string' && e.data.length < 16000 && e.data !== '.')
          try {
            got(peer, JSON.parse(e.data), true);
          } catch (x) {}
      };
      d.onopen = () => {
        d.send('.');
        for (const r of ROOMS.values()) r.push();
      };
    };
    k.ondatachannel = (e) => use(e.channel);
    c.use = use;
    return c;
  }
  function shut(peer) {
    const c = PC.get(peer);
    if (!c) return;
    PC.delete(peer);
    try {
      c.k.close();
    } catch (e) {}
  }
  async function call(peer) {
    const c = pc(peer, rid(6));
    c.use(c.k.createDataChannel('g', { ordered: false, maxRetransmits: 0 }));
    try {
      await c.k.setLocalDescription(await c.k.createOffer());
      say({ k: 'rt', to: peer, ep: c.ep, sdp: c.k.localDescription.toJSON() }, true);
    } catch (e) {
      shut(peer);
    }
  }
  async function rt(peer, m) {
    if (NORTC || m.to !== ME || typeof m.ep !== 'string') return;
    let c = PC.get(peer);
    try {
      if (m.sdp && m.sdp.type === 'offer') {
        if (c && c.ep === m.ep) return;
        c = pc(peer, m.ep);
        await c.k.setRemoteDescription(m.sdp);
        await c.k.setLocalDescription(await c.k.createAnswer());
        say({ k: 'rt', to: peer, ep: c.ep, sdp: c.k.localDescription.toJSON() }, true);
      } else if (!c || c.ep !== m.ep) return;
      else if (m.sdp) {
        if (c.k.signalingState === 'have-local-offer') await c.k.setRemoteDescription(m.sdp);
      } else if (m.ice) {
        if (c.k.remoteDescription) await c.k.addIceCandidate(m.ice);
        else c.ice.push(m.ice);
        return;
      }
      for (const i of c.ice.splice(0)) await c.k.addIceCandidate(i);
    } catch (e) {}
  }
  /* ---- rooms */
  const ROOMS = new Map(),
    fr = Object.freeze;
  function got(from, m, direct) {
    if (!m || typeof m !== 'object') return;
    const fresh = !LIVE.has(from);
    if (m.k !== 'bye') LIVE.set(from, now());
    if (m.k === 'rt') return void rt(from, m);
    const r = ROOMS.get(m.r);
    if (m.k === 'hi') {
      for (const q of ROOMS.values()) if (!m.r || q.name === m.r) q.push(true);
      return;
    }
    if (r) r.rx(from, m);
  }
  function hello() {
    for (const r of ROOMS.values()) {
      say({ r: r.name, k: 'hi' }, true);
      r.push(true);
    }
  }
  function mk(name) {
    const peers = new Map(),
      H = new Set(),
      seen = new Map(),
      last = new Map();
    let mine = {},
      dirty = false,
      lastD = 0,
      lastR = 0,
      q = 0,
      ch = { j: [], l: [], u: [] },
      raf = 0,
      dead = false,
      snap = fr([]);
    const P = (peer, pr) =>
      fr({
        peer,
        by: null,
        isMe: peer === ME,
        sameTab: peer === ME,
        kind: 'viewer',
        guest: false,
        presence: fr(pr),
        updatedAt: Date.now(),
      });
    peers.set(ME, P(ME, {}));
    ch.j.push(ME);
    const flush = () => {
        raf = 0;
        if (dead) return;
        snap = fr([...peers.values()]);
        const c = {
          peers: snap,
          joined: ch.j.map((k) => peers.get(k)).filter(Boolean),
          left: ch.l,
          updated: ch.u.filter((k) => peers.has(k) && !ch.j.includes(k)).map((k) => peers.get(k)),
        };
        ch = { j: [], l: [], u: [] };
        for (const h of H) h(c);
      },
      kick = () => {
        if (!raf) raf = requestAnimationFrame(flush);
      };
    const R = {
      name,
      dead: () => dead,
      gone(p) {
        const o = peers.get(p);
        if (o && p !== ME) {
          peers.delete(p);
          ch.l.push(o);
          kick();
        }
      },
      rx(from, m) {
        if (dead) return;
        if (m.k === 'bye') {
          seen.set(from, Math.max(seen.get(from) || 0, m.q | 0));
          R.gone(from);
        } else if (m.k === 'pr' && m.pr && typeof m.pr === 'object' && !Array.isArray(m.pr)) {
          if ((seen.get(from) || 0) >= m.q) return;
          seen.set(from, m.q);
          const nw = !peers.has(from);
          if (nw && peers.size > 11) return;
          const js = JSON.stringify(m.pr);
          if (!nw && last.get(from) === js) return;
          last.set(from, js);
          peers.set(from, P(from, m.pr));
          (nw ? ch.j : ch.u).push(from);
          kick();
        }
      },
      push(all) {
        dirty = true;
        if (all) lastR = 0;
      },
      tick() {
        if (dead) return;
        const t = now(),
          oth = [...peers.keys()].filter((p) => p !== ME),
          far = oth.some((p) => !good(p));
        if (oth.length && ((dirty && t - lastD >= 32) || t - lastD > 400)) {
          const near = oth.filter(good);
          if (near.length) {
            lastD = t;
            const s = JSON.stringify({ r: name, k: 'pr', q: ++q, pr: mine });
            for (const p of near) {
              const d = PC.get(p).dc;
              if (d.bufferedAmount < 40000)
                try {
                  d.send(s);
                } catch (e) {}
            }
            if (!far) dirty = false;
          }
        }
        if (st.up && ((dirty && (far || !oth.length) && t - lastR >= 62) || t - lastR > 1800)) {
          const whole = t - R.lk > 1700;
          if (whole) R.lk = t;
          lastR = t;
          dirty = false;
          say({ r: name, k: 'pr', q: ++q, pr: mine }, whole);
        }
      },
      lk: -1e9,
      api: {
        name,
        peers: () => snap,
        connected: () => st.up,
        async presence(p) {
          if (dead) throw { code: 'invalid_argument' };
          const n = { ...mine };
          for (const k in p)
            if (p[k] === null) delete n[k];
            else n[k] = p[k];
          mine = JSON.parse(JSON.stringify(n));
          peers.set(ME, P(ME, mine));
          ch.u.push(ME);
          dirty = true;
          kick();
        },
        onPeers(h) {
          H.add(h);
          queueMicrotask(() => {
            if (H.has(h)) h({ peers: [...peers.values()], joined: [...peers.values()], left: [], updated: [] });
          });
          return () => H.delete(h);
        },
        onConnection(h) {
          CS.add(h);
          queueMicrotask(() => h(st.up));
          return () => CS.delete(h);
        },
        async leave() {
          if (dead) return;
          R.bye();
          dead = true;
          ROOMS.delete(name);
        },
      },
      bye() {
        const o = { r: name, k: 'bye', q: ++q };
        say(o, true);
        for (const p of peers.keys())
          if (p !== ME && good(p))
            try {
              PC.get(p).dc.send(JSON.stringify(o));
            } catch (e) {}
      },
    };
    /* a number that only grows, also when the same room is entered again */ q = Math.floor((Date.now() - 1.7e12) / 10) % 2e9;
    ROOMS.set(name, R);
    say({ r: name, k: 'hi' }, true);
    R.push(true);
    return R;
  }
  let pend = 0;
  setInterval(() => {
    if (document.hidden) return;
    const t = now();
    for (const r of ROOMS.values()) r.tick();
    if (t - pend < 500) return;
    pend = t;
    for (const r of RS) r.tick();
    st.direct = 0;
    for (const [p, at] of LIVE) {
      const c = PC.get(p);
      if (good(p)) st.direct++;
      if (c && c.dc && c.dc.readyState === 'open')
        try {
          c.dc.send('.');
        } catch (e) {}
      if (t - at > 8000 && !(c && t - c.at < 8000)) {
        LIVE.delete(p);
        shut(p);
        for (const r of ROOMS.values()) r.gone(p);
        continue;
      }
      if (!NORTC && ME < p && st.up) {
        if (!c) call(p);
        else if (!good(p) && t - c.t > 9000 && t - c.at > 4000) shut(p);
      }
    }
  }, 8);
  let hid = 0;
  const back = () => {
    if (document.hidden) {
      hid = now();
      return;
    }
    if (now() - hid > 2500) for (const r of RS) r.drop();
    for (const p of LIVE.keys()) LIVE.set(p, now());
    for (const r of RS) r.open();
  };
  document.addEventListener('visibilitychange', back);
  addEventListener('online', back);
  addEventListener('pageshow', (e) => {
    if (e.persisted) back();
  });
  addEventListener('pagehide', () => {
    for (const r of ROOMS.values()) r.bye();
  });
  addEventListener('hashchange', () => {
    const c = clean(location.hash.slice(1));
    if (c && c !== code) location.reload();
  });
  const lobby = mk('lobby');
  window.claude = {
    use: async (n) => {
      if (n !== 'room' || !crypto.subtle) return null;
      await setup;
      for (const r of RS) r.open();
      const a = lobby.api;
      return {
        ...a,
        join: async (n) => {
          const o = ROOMS.get(n);
          if (o) return o.api;
          if (!st.up && !st.direct) throw { code: 'upstream_error' };
          return mk(n).api;
        },
      };
    },
  };
  /* ---- the button that sends the link */
  st.share = async () => {
    const url = st.url(),
      d = { title: 'Dream Mayhem', text: 'Get in here, we need you. Dream Mayhem', url };
    try {
      if (navigator.share) {
        await navigator.share(d);
        return 'sent';
      }
    } catch (e) {
      if (e && e.name === 'AbortError') return '';
    }
    try {
      await navigator.clipboard.writeText(url);
      return 'copied';
    } catch (e) {
      return 'show';
    }
  };
})();
