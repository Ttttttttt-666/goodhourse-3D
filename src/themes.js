/* ============================================================
   themes.js  —  安全 / 舒适 / 绿色 / 智慧 四大系统
   ============================================================ */
(function () {
  const T = THREE;
  const HV = (window.HV = window.HV || {});
  const M = HV.mat;
  const TH = (HV.themes = {});
  const A = function () { return HV.app; };

  TH.active = 'overview';

  /* ============================================================
     舒适：日照 / 通风
     ============================================================ */
  const SKY_KEYS = [
    { h: 0, top: 0x080f1d, mid: 0x0f1826, bot: 0x18212f, fog: 0x121a26, sun: 0x7a8fc0, pw: 0.15, star: 1, amb: 0.10, hemi: 0.20 },
    { h: 5, top: 0x203354, mid: 0x5b5a72, bot: 0xc08a6a, fog: 0x8a7f7a, sun: 0xffb07a, pw: 0.8, star: 0.5, amb: 0.14, hemi: 0.34 },
    { h: 7.5, top: 0x5488bb, mid: 0xa3bfd4, bot: 0xeeddc2, fog: 0xd6cfc0, sun: 0xffd7a8, pw: 1.0, star: 0, amb: 0.06, hemi: 0.32 },
    { h: 12, top: 0x3f83c6, mid: 0x8fbcdd, bot: 0xd3e2ec, fog: 0xc3d5e0, sun: 0xfff8ea, pw: 1.0, star: 0, amb: 0.05, hemi: 0.30 },
    { h: 16.5, top: 0x3f74a4, mid: 0x9db8cb, bot: 0xd9dbd2, fog: 0xc6cfd2, sun: 0xffe2c0, pw: 1.0, star: 0, amb: 0.05, hemi: 0.30 },
    { h: 18.5, top: 0x2c3956, mid: 0x6a5a6c, bot: 0xc07a5e, fog: 0x7a6a6a, sun: 0xff9c6a, pw: 0.8, star: 0.4, amb: 0.13, hemi: 0.32 },
    { h: 20.5, top: 0x0a1120, mid: 0x121b2a, bot: 0x1b2434, fog: 0x141c28, sun: 0x7a8fc0, pw: 0.15, star: 1, amb: 0.10, hemi: 0.20 },
    { h: 24, top: 0x080f1d, mid: 0x0f1826, bot: 0x18212f, fog: 0x121a26, sun: 0x7a8fc0, pw: 0.15, star: 1, amb: 0.10, hemi: 0.20 }
  ];
  const cA = new T.Color(), cB = new T.Color(), cOut = new T.Color();

  function skyAt(h) {
    let i = 0;
    while (i < SKY_KEYS.length - 2 && SKY_KEYS[i + 1].h < h) i++;
    const a = SKY_KEYS[i], b = SKY_KEYS[i + 1];
    const k = Math.max(0, Math.min(1, (h - a.h) / (b.h - a.h)));
    const mix = function (ka, kb) {
      cA.setHex(ka); cB.setHex(kb);
      return cOut.copy(cA).lerp(cB, k).clone();
    };
    return {
      top: mix(a.top, b.top), mid: mix(a.mid, b.mid), bot: mix(a.bot, b.bot),
      fog: mix(a.fog, b.fog), sun: mix(a.sun, b.sun),
      pw: a.pw + (b.pw - a.pw) * k, star: a.star + (b.star - a.star) * k,
      amb: a.amb + (b.amb - a.amb) * k, hemi: a.hemi + (b.hemi - a.hemi) * k
    };
  }

  const C = {
    hour: 15.2,
    winOpen: false,
    shade: false,
    flowOn: false,
    temp: 24.6,
    hum: 52,
    lux: 860,
    tempSeries: [],
    outSeries: [],
    sunDir: new T.Vector3(0, 1, 0),
    dayFactor: 1,
    blinds: [],
    setHour: function (h) {
      C.hour = h;
      applySun(h);
      const st = document.getElementById('sunText');
      if (st) st.textContent = fmt(h) + ' · ' + dirName(h);
      UIsetVals();
      if (TH.active === 'comfort') TH.renderCharts();
    },
    setTempSeries: function () { }
  };
  TH.comfort = C;

  function fmt(h) {
    const hh = Math.floor(h), mm = Math.round((h - hh) * 60);
    return ('0' + hh).slice(-2) + ':' + ('0' + mm).slice(-2);
  }
  function dirName(h) {
    if (h < 8) return '东南';
    if (h < 11) return '东南偏南';
    if (h < 13.5) return '正南';
    if (h < 16) return '西南偏南';
    return '西南';
  }

  function applySun(h) {
    const app = A();
    const t = (h - 6) / 12 * Math.PI;
    const alt = Math.max(0.02, Math.sin(Math.max(0, Math.min(Math.PI, t)))) * 1.08;
    const az = Math.PI / 2 - t;
    const dir = new T.Vector3(
      Math.sin(az) * Math.cos(alt),
      Math.sin(alt),
      Math.cos(az) * Math.cos(alt)
    ).normalize();
    C.sunDir.copy(dir);

    const day = Math.max(0, Math.min(1, (dir.y - 0.02) / 0.45));
    C.dayFactor = day;

    app.sun.position.copy(dir).multiplyScalar(46);
    app.sun.position.y = Math.max(2, app.sun.position.y);
    app.sun.target.position.set(0, 0, 0);
    app.sun.intensity = 0.15 + day * 2.75;
    const sk = skyAt(h);
    app.sun.color.copy(sk.sun);

    app.skyUniforms.topColor.value.copy(sk.top);
    app.skyUniforms.midColor.value.copy(sk.mid);
    app.skyUniforms.botColor.value.copy(sk.bot);
    app.skyUniforms.sunDir.value.copy(dir);
    app.skyUniforms.sunColor.value.copy(sk.sun);
    app.skyUniforms.sunPower.value = sk.pw;

    app.scene.fog.color.copy(sk.fog);
    app.hemi.intensity = sk.hemi;
    app.ambient.intensity = sk.amb;
    app.stars.material.opacity = sk.star * 0.9;
    app.renderer.setClearColor(sk.fog, 1);

    // 环境反射随昼夜衰减（夜间室内不再被环境光"照亮"）
    const envK = 0.22 + day * 0.78;
    if (Math.abs(envK - (TH._envK || -1)) > 0.02) {
      TH._envK = envK;
      const M2 = HV.mat;
      for (const k in M2) {
        const m = M2[k];
        if (m && m.isMaterial && m.userData && m.userData.baseEnv !== undefined) {
          m.envMapIntensity = m.userData.baseEnv * envK;
        }
      }
    }

    // 室内灯随日照强度自动开关
    const need = 1 - day;
    if (TH.active !== 'smart' || !TH.smartManual) {
      TH.setInterior(need);
    }
  }
  TH.applySun = applySun;

  TH.setInterior = function (k) {
    const hs = HV.house;
    for (let i = 0; i < hs.lamps.length; i++) {
      const L = hs.lamps[i];
      const target = Math.max(0, Math.min(1, k * 1.15)) * (L.room === 'bath1' || L.room === 'bath2' ? 0.8 : 1);
      L.level = target;
      L.light.intensity = L.base * target;
      L.disc.material.emissiveIntensity = 0.15 + target * 1.4;
    }
  };

  /* 遮阳帘 */
  function buildBlinds() {
    const mk = function (w, h, x, y, z) {
      const g = new T.Group();
      g.position.set(x, y, z);
      const mesh = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshStandardMaterial({
        color: 0xd9cdb6, roughness: 0.95, transparent: true, opacity: 0.92, side: T.DoubleSide
      }));
      mesh.position.y = -h / 2;
      g.add(mesh);
      const bar = new T.Mesh(new T.BoxGeometry(w, 0.05, 0.05), M.metal);
      bar.position.y = -h;
      g.add(bar);
      g.scale.y = 0.001;
      g.visible = false;
      A().scene.add(g);
      return { g: g, k: 0 };
    };
    C.blinds.push(mk(3.42, 2.72, 3.9, 3.28, 4.42));
    C.blinds.push(mk(3.3, 3.1, 3.9, 6.9, 2.88));
    C.blinds.push(mk(0.9, 2.9, 0.71, 6.84, 4.30));
    C.blinds.push(mk(2.5, 2.15, -4.28, 6.70, 4.83));
  }

  /* 通风曲线 */
  const AIR = [
    [[4.9, 1.6, 5.6], [4.4, 1.55, 3.4], [2.6, 1.6, 1.2], [0.6, 1.5, -1.0], [-1.4, 1.4, -3.0], [-2.6, 1.35, -4.6]],
    [[0.2, 4.3, 5.4], [0.4, 4.2, 3.4], [0.2, 4.4, 1.2], [0.4, 4.2, -1.6], [0.6, 4.3, -4.6]],
    [[5.4, 1.4, -1.6], [4.0, 1.4, -2.6], [2.0, 1.4, -3.6], [-1.0, 1.4, -4.2]]
  ];

  function applyComfort() {
    // 窗扇：推拉门滑移 / 平开窗绕铰链内开
    const hs = HV.house;
    for (let i = 0; i < hs.windows.length; i++) {
      const w = hs.windows[i];
      if (w.kind === 'slide') w.target = C.winOpen ? w.base + w.delta : w.base;
      else w.target = C.winOpen ? w.sign * 0.88 : 0;
    }
    // 遮阳
    C.blinds.forEach(function (b) {
      b.g.visible = C.shade || b.k > 0.01;
    });
    A().airflow.set(C.flowOn && C.winOpen ? AIR : null);
  }

  /* ============================================================
     绿色
     ============================================================ */
  const G = {
    pvOn: true,
    rainOn: false,
    eco: true,
    gen: 18.6,
    water: 0.42,
    co2: 12.4,
    tankK: 0.62
  };
  TH.green = G;

  function buildGreen() {
    const app = A();
    // 逆变器 & 储能
    const inv = new T.Group();
    inv.position.set(5.92, 1.9, 2.4);
    app.scene.add(inv);
    U_box(inv, 0.1, 0.62, 0.44, M.metalLight, 0, 0, 0);
    U_box(inv, 0.02, 0.16, 0.2, M.emissive(0x2fd6a0, 1.2), 0.06, 0.12, 0);
    G.inverter = inv;

    // 雨水箱（地面）
    const tank = new T.Group();
    tank.position.set(7.9, HV.house.size.GY, 3.4);
    app.scene.add(tank);
    const body = new T.Mesh(new T.CylinderGeometry(0.62, 0.62, 1.5, 18), new T.MeshStandardMaterial({ color: 0x8d8f8a, roughness: 0.55, metalness: 0.35 }));
    body.position.y = 0.75;
    body.castShadow = true;
    tank.add(body);
    const water = new T.Mesh(new T.CylinderGeometry(0.56, 0.56, 1.4, 18), new T.MeshStandardMaterial({ color: 0x4aa8c8, roughness: 0.25, transparent: true, opacity: 0.75 }));
    water.position.y = 0.78;
    tank.add(water);
    G.tankMesh = water;
    G.tank = tank;

    // 灌溉喷头（花园）
    G.sprinkler = new T.Group();
    G.sprinkler.position.set(7.2, HV.house.size.GY + 0.1, 5.6);
    app.scene.add(G.sprinkler);

    // 能量流
    G.flows = [
      { color: 0xffcc4d, points: [[4.2, 7.72, -1.2], [5.55, 7.66, 0.2], [6.16, 7.3, 1.2], [6.2, 4.4, 1.9], [6.18, 2.4, 2.4]] },
      { color: 0x39e6b4, points: [[6.18, 2.2, 2.4], [6.9, 2.0, 2.8], [7.5, 1.1, 3.1], [7.85, 0.55, 3.4]] }
    ];
    // 雨水管流
    G.rainFlow = { color: 0x6cc8ff, points: [[5.85, 7.0, 4.2], [5.85, 0.2, 4.2], [6.6, -0.2, 4.0], [7.4, -0.3, 3.8], [7.9, -0.1, 3.4]] };
  }
  function U_box(parent, w, h, d, mat, x, y, z) {
    return HV.util.box({ w: w, h: h, d: d, mat: mat, x: x, y: y, z: z, parent: parent });
  }

  function applyGreen() {
    const app = A();
    HV.house.devices.pv.visible = G.pvOn && TH.active === 'green';
    app.rain.set(G.rainOn);
    if (G.pvOn && TH.active === 'green') app.flows.set(G.flows);
    else app.flows.hide();
    G.tank.visible = G.rainOn || (TH.active === 'green' && G.tankK > 0.02);
    G.inverter.visible = G.pvOn;
    G.sprinkler.visible = G.rainOn;
    UIsetVals();
  }

  /* ============================================================
     智慧
     ============================================================ */
  const S = {
    cur: 'home',
    sceneName: '回家',
    sceneNamesRaw: { home: '回家', away: '离家', movie: '影音', sleep: '睡眠', guest: '会客' },
    light: true,
    ac: true,
    curtain: true,
    arm: false,
    manual: false,
    lightLevel: {},
    set: function (k, v) { S[k] = v; applySmart(); }
  };
  TH.smart = S;

  function applySmart() {
    const hs = HV.house;
    // 灯光
    const map = {
      home: { living: 0.85, dining: 0.7, kitchen: 0.6, bed1: 0.3, bath1: 0.4, hall: 0.6, study: 0.4, bed2: 0.3, bed3: 0.3, bath2: 0.3, void: 0.6, corridor: 0.5 },
      away: {},
      movie: { living: 0.18, void: 0.12, hall: 0.2 },
      sleep: { bed2: 0.1, bed3: 0.12, corridor: 0.15 },
      guest: { living: 1.0, dining: 0.9, kitchen: 0.7, hall: 0.8, void: 0.9, bed3: 0.2 }
    };
    S.lightLevel = map[S.cur] || map.home;
    if (!S.light) S.lightLevel = {};
    hs.lamps.forEach(function (L) {
      const k = S.lightLevel[L.room] || 0;
      L.target = k;
    });
    // 窗帘 / 遮阳
    C.shade = S.cur === 'movie' || S.cur === 'sleep' || S.cur === 'away';
    if (S.cur === 'home' || S.cur === 'guest') C.shade = false;
    C.blinds.forEach(function (b) { b.g.visible = C.shade || b.k > 0.01; });
    // 入户门
    const open = S.enter === true;
    hs.doors.forEach(function (d) {
      d.target = open ? d.sign * 1.05 : 0;
    });
    UIsetVals();
  }

  /* ============================================================
     安全
     ============================================================ */
  const SAFE = {
    scene: null,
    sceneName: '未启动',
    log: [],
    timers: [],
    t: 0,
    evacPerson: null,
    setStatus: function (data, st) {
      // GLB 精修模式没有构件语义表，find() 会返回空 → 直接跳过，不中断演练
      if (!data) return;
      data.status = st;
      if (data.dot && data.dot.material && data.dot.material.emissive) {
        data.dot.material.emissive.setHex(st === 'bad' ? 0xff3b30 : st === 'warn' ? 0xffb020 : 0x36ff9a);
      }
    },
    reset: function () {
      HV.house.comps.forEach(function (c) { SAFE.setStatus(c.data, 'ok'); });
      A().fire.stop();
      A().evac.hide();
      if (SAFE.evacPerson) {
        SAFE.evacPerson.root.visible = false;
        SAFE.evacPerson.stop();
      }
      SAFE.timers = [];
      SAFE.scene = null;
      SAFE.sceneName = '未启动';
    },
    addLog: function (m, k) {
      const sec = Math.floor(SAFE.t);
      const ts = ('0' + Math.floor(sec / 60)).slice(-2) + ':' + ('0' + (sec % 60)).slice(-2);
      SAFE.log.unshift({ t: ts, m: m, k: k || '' });
      if (SAFE.log.length > 40) SAFE.log.pop();
      const box = document.getElementById('logBox');
      if (box) {
        box.innerHTML = SAFE.log.map(function (l) {
          return '<div class="log-item ' + l.k + '"><span class="t">' + l.t + '</span><span class="m">' + l.m + '</span></div>';
        }).join('');
      }
    },
    run: function (kind) {
      SAFE.reset();
      SAFE.t = 0;
      if (!kind) {
        HV.ui.renderPanel();
        HV.ui.buildDock();
        HV.ui.toast('演练已结束，系统复位');
        return;
      }
      SAFE.scene = kind;
      const comps = HV.house.comps;
      const find = function (kw) {
        for (let i = 0; i < comps.length; i++) if (comps[i].data.name.indexOf(kw) >= 0) return comps[i].data;
        return null;
      };
      if (kind === 'fire') {
        SAFE.sceneName = '火灾疏散演练';
        const smoke = find('烟感');
        const gas = find('可燃气体');
        SAFE.setStatus(smoke, 'bad');
        SAFE.setStatus(gas, 'warn');
        A().fire.start(4.6, 0.9, -3.1, [6.35, 2.05, -3.0]);
        HV.layers.cut = true; HV.layers.roof = true; HV.layers.f2 = true;
        HV.applyLayers();
        HV.house.doors.forEach(function (d) { d.target = d.sign * 1.05; });
        HV.goCam('drill');
        SAFE.evacPerson = SAFE.evacPerson || makeEvacPerson();
        SAFE.evacPerson.root.visible = true;
        SAFE.evacPerson.stop();
        SAFE.evacPerson.place(4.4, 3.6, 1.0, -Math.PI / 2);
        SAFE.timers = [
          { t: 0.2, f: function () { SAFE.addLog('厨房烟感触发，烟雾浓度 3.2%obs/m', 'warn'); } },
          { t: 1.2, f: function () { SAFE.addLog('联动：燃气电磁阀关闭，排风开启', 'ok'); } },
          { t: 2.2, f: function () {
            SAFE.addLog('声光报警启动，应急照明点亮', 'bad');
            A().evac.show(EVAC_PATH);
            HV.layers.labels = true;
          } },
          { t: 3.2, f: function () {
            SAFE.addLog('疏散路径生成：二层主卧 → 楼梯 → 入户门 → 集合点', 'ok');
            SAFE.evacPerson.walkTo(EVAC_PATH, 1.35, function () {
              SAFE.addLog('人员已撤离至安全集合点，用时 ' + Math.round(SAFE.t) + 's', 'ok');
            });
          } },
          { t: 8, f: function () { SAFE.addLog('消防联动：非消防电源切断，电梯迫降', 'warn'); } },
          { t: 14, f: function () { SAFE.addLog('喷淋分区 1 动作，火势得到控制', 'ok'); } }
        ];
        HV.ui.toast('火灾疏散演练已启动');
      } else if (kind === 'gas') {
        SAFE.sceneName = '燃气泄漏处置';
        const gas = find('可燃气体');
        const valve = find('燃气紧急');
        SAFE.setStatus(gas, 'bad');
        A().fire.stop();
        A().evac.hide();
        if (SAFE.evacPerson) SAFE.evacPerson.root.visible = false;
        HV.goCam('living');
        if (valve && valve.extra) valve.extra.rotation.z = Math.PI / 2;
        SAFE.timers = [
          { t: 0.2, f: function () { SAFE.addLog('厨房可燃气体浓度 0.42%VOL，超过报警阈值', 'bad'); } },
          { t: 1.0, f: function () { SAFE.addLog('联动关闭燃气紧急切断阀（1.0s 内完成）', 'ok'); } },
          { t: 1.8, f: function () {
            SAFE.addLog('开启厨房外窗与排风扇，形成机械排风', 'ok');
            TH.comfort.winOpen = true; applyComfort();
          } },
          { t: 3.0, f: function () { SAFE.addLog('推送告警至住户手机与物业平台', 'warn'); } },
          { t: 9.0, f: function () { SAFE.addLog('浓度降至 0.02%VOL，风险解除，阀门保持关闭待检修', 'ok'); SAFE.setStatus(gas, 'warn'); } }
        ];
        HV.ui.toast('燃气泄漏演练已启动');
      } else if (kind === 'fault') {
        SAFE.sceneName = '设备故障处置';
        const guard = find('阳台玻璃栏板');
        const light = find('应急照明');
        const power = find('配电箱');
        SAFE.setStatus(guard, 'bad');
        SAFE.setStatus(light, 'warn');
        SAFE.timers = [
          { t: 0.2, f: function () { SAFE.addLog('阳台栏板驳接爪松动，倾角传感器报警', 'bad'); } },
          { t: 2.2, f: function () { SAFE.addLog('生成维修工单 #W-2317，推送物业', 'warn'); } },
          { t: 5.0, f: function () { SAFE.setStatus(light, 'bad'); SAFE.addLog('应急照明蓄电池内阻异常，需更换', 'bad'); } },
          { t: 7.0, f: function () { SAFE.setStatus(power, 'warn'); SAFE.addLog('配电箱 A 相温升偏高（62℃），建议检查端子', 'warn'); } }
        ];
        HV.ui.toast('设备故障演练已启动');
      } else if (kind === 'call') {
        SAFE.sceneName = '一键紧急呼叫';
        SAFE.timers = [
          { t: 0.2, f: function () { SAFE.addLog('住户按下玄关一键呼叫按钮', 'warn'); } },
          { t: 1.0, f: function () { SAFE.addLog('已接通社区服务中心，位置：A 区 12 号', 'ok'); } },
          { t: 2.0, f: function () { SAFE.addLog('同步推送至家属手机，开启双向语音', 'ok'); } }
        ];
        HV.ui.toast('已发起一键呼叫（模拟）');
      }
      HV.ui.renderPanel();
      HV.ui.buildDock();
    }
  };
  TH.safety = SAFE;

  const EVAC_PATH = [
    [4.4, 3.6, 1.0], [2.2, 3.6, 1.3], [0.4, 3.6, 1.35], [-0.2, 3.6, 1.15],
    [-0.64, 3.55, 0.8], [-0.64, 1.85, -1.3], [-0.64, 1.80, -1.9],
    [0.3, 1.80, -1.85], [0.64, 1.75, -1.1], [0.64, 0.05, 0.85],
    [0.45, 0.0, 2.4], [0.05, 0.0, 3.9], [-0.2, -0.1, 4.9], [-0.2, -0.45, 6.2], [-0.2, -0.45, 9.6]
  ];

  function makeEvacPerson() {
    const p = HV.createPerson({ h: 1.7, shirt: 0xcfd3d6, pants: 0x37414d, female: false });
    p.root.visible = false;
    A().scene.add(p.root);
    A().people.push(p);
    return p;
  }

  /* ============================================================
     通用
     ============================================================ */
  function UIsetVals() {
    const vals = {};
    if (TH.active === 'comfort' || TH.active === 'smart') {
      vals.temp = C.temp.toFixed(1) + '<i>°C</i>';
      vals.hum = Math.round(C.hum) + '<i>%</i>';
      vals.lux = Math.round(C.lux) + '<i>lx</i>';
      vals.sunText = fmt(C.hour) + ' · ' + dirName(C.hour);
      vals.temp2 = C.temp.toFixed(1);
      vals.hum2 = Math.round(C.hum);
      vals.co2v = Math.round(620 + (C.winOpen ? -160 : 40) * (1 - C.dayFactor * 0.1));
    }
    if (TH.active === 'green') {
      vals.pv = (G.pvOn ? G.gen : 0).toFixed(1) + '<i>kWh</i>';
      vals.pv2 = (G.pvOn ? G.gen : 0).toFixed(1);
      vals.water = (G.rainOn ? G.water : 0).toFixed(2) + '<i>t</i>';
      vals.co2 = (G.pvOn ? G.co2 : 0).toFixed(1) + '<i>kg</i>';
    }
    if (TH.active === 'safety') {
      const bad = HV.house.comps.filter(function (c) { return c.data.status !== 'ok'; }).length;
      vals.risk = bad;
      vals.onl = HV.house.comps.length;
      vals.evac = Math.round(17 + (SAFE.scene === 'fire' ? 6 : 0)) + '<i>s</i>';
    }
    HV.ui.setVals(vals);
  }
  TH.UIsetVals = UIsetVals;

  TH.renderCharts = function () {
    if (TH.active !== 'comfort') return;
    const cs = document.getElementById('cSun');
    if (cs) {
      const arr = [];
      for (let i = 0; i < 25; i++) {
        const h = 6 + i * 0.5;
        const t = (h - 6) / 12 * Math.PI;
        arr.push(Math.max(0, Math.sin(t)) * 100);
      }
      HV.ui.lineChart(cs, [{ data: arr, color: '#e8b46a' }]);
    }
  };

  TH.toggle = function (key) {
    if (key === 'win') {
      C.winOpen = !C.winOpen;
      applyComfort();
      HV.ui.renderPanel(true); HV.ui.buildDock();
      HV.ui.toast(C.winOpen ? '窗扇已开启，观察穿堂气流' : '窗扇已关闭');
    } else if (key === 'shade') {
      C.shade = !C.shade;
      applyComfort();
      HV.ui.renderPanel(true); HV.ui.buildDock();
      HV.ui.toast(C.shade ? '电动遮阳帘已放下' : '电动遮阳帘已收起');
    } else if (key === 'flow') {
      C.flowOn = !C.flowOn;
      if (C.flowOn && !C.winOpen) { C.winOpen = true; HV.ui.toast('已自动开窗以显示气流'); }
      applyComfort();
      HV.ui.renderPanel(true); HV.ui.buildDock();
    } else if (key === 'pv') {
      G.pvOn = !G.pvOn; applyGreen();
      HV.ui.renderPanel(true); HV.ui.buildDock();
      HV.ui.toast(G.pvOn ? '光伏系统并网运行' : '光伏系统已停用');
    } else if (key === 'rain') {
      G.rainOn = !G.rainOn; applyGreen();
      HV.ui.renderPanel(true); HV.ui.buildDock();
      HV.ui.toast(G.rainOn ? '降雨开始，屋面雨水正在收集' : '雨水回收已停止');
    } else if (key === 'eco') {
      G.eco = !G.eco; applyGreen();
      HV.ui.renderPanel(true); HV.ui.buildDock();
    } else if (key === 'light') {
      S.light = !S.light; applySmart(); HV.ui.renderPanel(true); HV.ui.buildDock();
    } else if (key === 'ac') {
      S.ac = !S.ac; HV.ui.renderPanel(true); HV.ui.buildDock();
      HV.ui.toast(S.ac ? '空调已开启 26℃' : '空调已关闭');
    } else if (key === 'curtain') {
      S.curtain = !S.curtain; C.shade = !S.curtain; applyComfort();
      HV.ui.renderPanel(true); HV.ui.buildDock();
    } else if (key === 'arm') {
      S.arm = !S.arm; HV.ui.renderPanel(true); HV.ui.buildDock();
      HV.ui.toast(S.arm ? '安防已布防' : '安防已撤防');
    }
  };

  TH.smart.scene = function (name) {
    S.cur = name;
    S.enter = (name === 'home' || name === 'guest');
    // 场景时段：影音 / 睡眠 切换至傍晚，增强氛围
    const hh = (name === 'movie' || name === 'sleep') ? 19.3 : 15.2;
    if (Math.abs(C.hour - hh) > 0.01) C.setHour(hh);
    S.sceneName = S.sceneNamesRaw[name] || '日常';
    TH.smartManual = true;
    applySmart();
    HV.ui.renderPanel(true);
    HV.ui.buildDock();
    HV.ui.toast('场景已切换：' + S.sceneName);
    if (name === 'movie') { HV.goCam('living'); HV.layers.f2 = true; HV.applyLayers(); }
    if (name === 'away') { HV.goCam('front'); }
  };

  TH.resetVisuals = function () {
    const app = A();
    SAFE.reset();
    SAFE.scene = null;
    SAFE.log = [];
    G.rainOn = false;
    app.rain.set(false);
    app.flows.hide();
    app.evac.hide();
    C.winOpen = false;
    C.shade = false;
    C.flowOn = false;
    app.airflow.hide();
    HV.house.doors.forEach(function (d) { d.target = 0; });
    HV.layers.cut = false;
    HV.layers.roof = true;
    HV.layers.f2 = true;
    HV.applyLayers();
    applyComfort();
    applyGreen();
  };

  TH.activate = function (name) {
    TH.active = name;
    const app = A();
    if (HV.select) HV.select(null);
    if (SAFE.scene || G.rainOn || C.winOpen || HV.layers.cut) {
      TH.resetVisuals();
      if (HV.ui && HV.ui.buildDock) HV.ui.buildDock();
    }
    // 标签
    if (TH._compLabels) {
      TH._compLabels.forEach(function (l) { l.on = (name === 'safety'); });
    }
    if (TH._roomLabels) {
      TH._roomLabels.forEach(function (l) { l.on = true; });
    }
    if (name === 'comfort') {
      applySun(C.hour);
      applyComfort();
      if (TH._sunPath) TH._sunPath.visible = true;
      if (TH._sunBall) TH._sunBall.visible = true;
    } else {
      if (TH._sunPath) TH._sunPath.visible = false;
      if (TH._sunBall) TH._sunBall.visible = false;
      if (name !== 'smart') {
        C.flowOn = false;
        app.airflow.hide();
      }
    }
    if (name === 'green') {
      applyGreen();
      if (G.pvOn) app.flows.set(G.flows); else app.flows.hide();
    } else {
      if (name !== 'smart') app.flows.hide();
    }
    if (name === 'smart') {
      TH.smartManual = true;
      applySmart();
    } else {
      TH.smartManual = false;
      HV.house.lamps.forEach(function (L) { L.target = undefined; });
      HV.house.doors.forEach(function (d) { d.target = 0; });
      if (name === 'overview' || name === 'safety' || name === 'green') {
        // 恢复窗和门
        C.winOpen = false; applyComfort();
        HV.house.doors.forEach(function (d) { d.target = 0; });
      }
      applySun(C.hour);
    }
    if (name === 'safety' && SAFE.scene === 'fire') {
      app.evac.show(EVAC_PATH);
      if (SAFE.evacPerson) SAFE.evacPerson.root.visible = true;
    } else if (name !== 'safety') {
      app.evac.hide();
      if (SAFE.evacPerson && SAFE.scene !== 'fire') SAFE.evacPerson.root.visible = false;
    }
    UIsetVals();
  };

  /* ============================================================
     每帧
     ============================================================ */
  let t = 0, uiAcc = 0;
  TH.update = function (dt) {
    t += dt;
    uiAcc += dt;
    HV.ui.pulse(t);

    // 窗扇 / 门 / 遮阳 平滑
    const hs = HV.house;
    for (let i = 0; i < hs.windows.length; i++) {
      const w = hs.windows[i];
      if (w.target === undefined) continue;
      if (w.kind === 'slide') {
        w.panel.position.x += (w.target - w.panel.position.x) * Math.min(1, dt * 4.5);
      } else {
        w.hinge.rotation.y += (w.target - w.hinge.rotation.y) * Math.min(1, dt * 4.5);
      }
    }
    for (let i = 0; i < hs.doors.length; i++) {
      const d = hs.doors[i];
      if (d.target === undefined) continue;
      d.hinge.rotation.y += (d.target - d.hinge.rotation.y) * Math.min(1, dt * 4);
    }
    C.blinds.forEach(function (b) {
      const tg = C.shade ? 1 : 0;
      b.k += (tg - b.k) * Math.min(1, dt * 2.6);
      if (b.k > 0.005) { b.g.visible = true; b.g.scale.y = Math.max(0.001, b.k); }
      else b.g.visible = false;
    });
    // 室内灯平滑
    hs.lamps.forEach(function (L) {
      if (L.target === undefined) return;
      L.level = L.level === undefined ? L.target : L.level + (L.target - L.level) * Math.min(1, dt * 3.4);
      L.light.intensity = L.base * L.level;
      L.disc.material.emissiveIntensity = 0.1 + L.level * 1.5;
    });

    // 安全：计时与脉冲
    if (SAFE.scene) {
      SAFE.t += dt;
      for (let i = SAFE.timers.length - 1; i >= 0; i--) {
        if (SAFE.t >= SAFE.timers[i].t) { SAFE.timers[i].f(); SAFE.timers.splice(i, 1); }
      }
      hs.comps.forEach(function (c) {
        if (c.data.status !== 'ok' && c.data.dot) {
          c.data.dot.material.emissiveIntensity = 1.2 + Math.sin(t * 6) * 1.0;
        }
      });
    }

    // 绿色
    if (G.rainOn) {
      G.tankK = Math.min(1, G.tankK + dt * 0.05);
      G.tankMesh.scale.y = 0.15 + G.tankK * 0.85;
      G.tankMesh.position.y = 0.08 + 0.7 * (0.15 + G.tankK * 0.85);
      G.gen = Math.min(24, G.gen + dt * 0.12);
      if (t % 1 < dt) G.water = Math.min(1.2, G.water + 0.01);
    }
    if (G.sprinkler && G.sprinkler.visible) {
      G.sprinkler.rotation.y += dt * 1.6;
    }

    // UI 数值节流刷新
    if (uiAcc > 0.7) {
      uiAcc = 0;
      if (TH.active === 'comfort') {
        const need = 1 - C.dayFactor;
        C.temp = 22.8 + (1 - need) * 3.2 + (C.winOpen ? -0.6 : 0.8);
        C.hum = 46 + (C.winOpen ? 6 : -3) + Math.sin(t * 0.3) * 2;
        const sunLux = Math.max(0, C.dayFactor) * (C.shade ? 380 : 900);
        C.lux = 60 + sunLux + (1 - C.dayFactor) * 120;
        UIsetVals();
      } else if (TH.active === 'smart') {
        C.temp = 24.6 + Math.sin(t * 0.18) * 0.5;
        C.hum = 52 + Math.sin(t * 0.24) * 3;
        UIsetVals();
      } else if (TH.active === 'green') {
        UIsetVals();
      } else if (TH.active === 'safety') {
        UIsetVals();
      }
      // 太阳球位置
      if (TH._sunBall) {
        TH._sunBall.position.copy(C.sunDir).multiplyScalar(46);
        TH._sunBall.position.y = Math.max(-4, TH._sunBall.position.y);
        TH._sunBall.material.opacity = C.dayFactor > 0.02 ? 1 : 0;
      }
    }
  };

  /* ============================================================
     初始化
     ============================================================ */
  TH.init = function () {
    const app = A();

    // 温度曲线（示例数据）
    for (let i = 0; i < 24; i++) {
      const th = i;
      const out = 18 + Math.sin((th - 9) / 24 * Math.PI * 2) * 6 + 3;
      const inn = 23.6 + Math.sin((th - 10) / 24 * Math.PI * 2) * 1.8;
      C.outSeries.push(out);
      C.tempSeries.push(inn);
    }
    buildBlinds();
    buildGreen();
    applySun(C.hour);
    applyComfort();
    applyGreen();
    applySmart();

    // 太阳轨迹
    const pts = [];
    for (let i = 0; i <= 40; i++) {
      const h = 5.4 + i / 40 * 13.2;
      const tt = (h - 6) / 12 * Math.PI;
      const alt = Math.sin(tt) * 1.08;
      const az = Math.PI / 2 - tt;
      pts.push(new T.Vector3(Math.sin(az) * Math.cos(alt), Math.sin(alt), Math.cos(az) * Math.cos(alt)).multiplyScalar(46));
    }
    const sg = new T.BufferGeometry().setFromPoints(pts);
    TH._sunPath = new T.Line(sg, new T.LineDashedMaterial({ color: 0xffffff, dashSize: 1.2, gapSize: 1.2, transparent: true, opacity: 0.18 }));
    TH._sunPath.computeLineDistances();
    TH._sunPath.visible = false;
    app.scene.add(TH._sunPath);
    TH._sunBall = new T.Mesh(new T.SphereGeometry(0.9, 16, 12), new T.MeshBasicMaterial({ color: 0xffe9b0, transparent: true, opacity: 0.95 }));
    TH._sunBall.visible = false;
    app.scene.add(TH._sunBall);

    // 标签：房间
    TH._roomLabels = [];
    const rooms = [
      ['客厅', -4.2, 1.2, 3.0], ['餐厅', -4.2, 1.2, -2.6], ['厨房', 3.9, 1.2, -3.2],
      ['卫生间', 4.3, 1.2, -0.5], ['卧室', 4.2, 1.2, 2.4], ['玄关', 0.2, 1.2, 4.0],
      ['书房', -3.9, 4.8, -2.0], ['次卧', -4.2, 4.8, 2.4], ['主卧', 4.2, 4.8, 1.6],
      ['主卫', 3.8, 4.8, -2.0], ['客厅上空', 0.4, 5.6, 3.2], ['阳台', 3.6, 4.9, 4.0]
    ];
    rooms.forEach(function (r) {
      const l = app.addLabel(r[0], new T.Vector3(r[1], r[2], r[3]), 'room');
      l.floor = (r[2] > 3.6) ? 2 : 1;
      TH._roomLabels.push(l);
    });
    const KEYLBL = ['SD-01', '可燃气体', '应急照明', '玻璃栏板', '智能门锁', '室外消火栓'];
    TH._compLabels = HV.house.comps.map(function (c) {
      const p = new T.Vector3();
      c.obj.getWorldPosition(p);
      p.y += 0.32;
      const l = app.addLabel(c.data.name.replace(/（.*?）/g, ''), p, 'ok');
      l.data = c.data;
      l.key = KEYLBL.some(function (k) { return c.data.name.indexOf(k) >= 0; });
      l.check = function () {
        return HV.themes.active === 'safety' && (l.key || c.data.status !== 'ok');
      };
      l.on = false;
      return l;
    });
    // 火警标记
    TH._fireLabel = app.addLabel('厨房火警 · 已联动报警', new T.Vector3(4.6, 7.9, -3.1), 'bad');
    TH._fireLabel.check = function () { return SAFE.scene === 'fire'; };
    TH._fireLabel.on = true;
    TH._roomLabels.forEach(function (l) {
      l.check = function () {
        if (!HV.layers.labels) return false;
        if (!(HV.layers.cut || !HV.layers.f2)) return false;
        return l.floor === 1 || HV.layers.f2;
      };
    });
  };
})();
