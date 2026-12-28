/* seat/dock.js -- the seat's screen over the 3D view (tools/seat_play.py serves it at /play3d; docs/view/SEAT_UI_PLAN.md,
   stage S1, ruling V21). The city stays in view: a bar at the foot with four tabs (PERSONA, CASA, GREMIO, CABILDO), and
   over it one panel with the chosen tab's sub-tabs. The page's picture gives up the room the bar and the panel take; it
   is never covered. The cards, the letters, the scribe's check and the seal are those of the desk (static/seat.js, which
   the isometric /play keeps as it is); the routes are the same three. The turn passes only through the seal.
   Stage S3: the places on the map are seat/places.js (window.SeatPlaces). A works' sub-tab turns the eye to its building;
   a click on a building of the seat's opens its sub-tab, on another house's that house's sheet. */
(function () {
  'use strict';
  const vista = () => new Promise(res => {         // the 3D page's module runs after this script: wait for it
    const t0 = Date.now(), look = () => window.Vista3D ? res(window.Vista3D) : Date.now() - t0 > 60000 ? res(null) : setTimeout(look, 200);
    look();
  });
  const turn = async () => { const v = await vista(); if (v) await v.step(); };
  let followed = false;
  const PL = () => window.SeatPlaces || null;
  const seeHouse = (house, name, n) => { const P = PL(); return P ? P.go(house, name, n) : null; };   // the eye to a house's works (or to the house), and its mark chosen

  const css = `
  :root { --dockBar: 54px; --dockPanel: 0px; }
  #app { height: calc(100vh - var(--dockBar) - var(--dockPanel)) !important; }
  #dock { position: fixed; left: 0; right: 0; bottom: 0; z-index: 60; font: 15px Georgia, serif; color: #2a1c12; font-variant-numeric: lining-nums; }   /* Georgia's own figures hang below the line and its zero reads as an o */
  #dkPanel { height: var(--dockPanel); background: #f1e3c4; border-top: 3px solid #6b4a24; display: none; flex-direction: column; min-height: 0; position: relative; }
  #dkPanel::after { content: ''; position: absolute; left: 0; right: 14px; bottom: 0; height: 18px; background: linear-gradient(rgba(241,227,196,0), #f1e3c4); pointer-events: none; }   /* the sheet goes on under the bar: it fades, it is not cut */
  #dock.open #dkPanel { display: flex; }
  #dkSubs { display: flex; align-items: stretch; gap: 2px; padding: 6px 12px 0; background: #e2d0a8; border-bottom: 2px solid #6b4a24; flex: none; overflow-x: auto; white-space: nowrap; }
  .dk-sub { border: 1px solid #b89e6c; border-bottom: 0; border-radius: 7px 7px 0 0; background: #d6c193; color: #4a3520; padding: 6px 13px; cursor: pointer; font: 14px Georgia, serif; }
  .dk-sub:hover { background: #ecdcb6; }
  .dk-sub.on { background: #f1e3c4; color: #2a1c12; font-weight: 700; border-color: #6b4a24; margin-bottom: -2px; padding-bottom: 8px; }
  .dk-sub.own { font-style: italic; }
  .dk-dot { display: inline-block; min-width: 18px; text-align: center; margin-left: 6px; padding: 0 5px; border-radius: 9px; background: #1f6b3a; color: #fff; font: 700 11px/18px Georgia, serif; font-style: normal; }
  .dk-dot.red { background: #a12a2a; }
  #dkFold { margin-left: auto; align-self: center; cursor: pointer; color: #6b4a24; font-size: 13px; padding: 0 6px 6px; border: 0; background: none; }
  #dkPicked { flex: none; padding: 5px 14px 0; font-size: 13px; color: #6b4a24; }
  #dkSheet { flex: 1; min-height: 0; overflow: auto; padding: 10px 16px 22px; }
  #dkSheet h3 { margin: 12px 0 6px; font-size: 12px; letter-spacing: 1.5px; color: #6b4a24; } #dkSheet h3:first-child { margin-top: 0; }
  .dk-two { display: grid; grid-template-columns: minmax(250px, 1fr) minmax(0, 2fr); gap: 18px; align-items: start; }
  .dk-two.wide { grid-template-columns: minmax(0, 1fr); }
  .dk-mandos { background: #fbf3df; border: 2px solid #c9b48a; border-radius: 8px; padding: 6px 12px 8px; }
  .dk-m { display: grid; grid-template-columns: 150px minmax(200px, 1.3fr) minmax(170px, 1fr); gap: 2px 14px; align-items: center; padding: 7px 0; border-bottom: 1px solid #e3d3ad; font-size: 14px; }
  .dk-m-l { font-weight: 700; color: #4a3a22; } .dk-m-r small, .dk-m-c small { color: #6b5a40; font-size: 12px; } .dk-m-n { grid-column: 2 / 4; font-size: 12px; color: #6b5a40; line-height: 1.35; }
  .dk-track { position: relative; height: 22px; } .dk-track input[type=range] { width: 100%; margin: 0; height: 22px; accent-color: #b8860b; cursor: pointer; }
  .dk-mk { position: absolute; top: -1px; width: 3px; height: 24px; margin-left: -1px; border-radius: 2px; pointer-events: none; z-index: 1; } .dk-mk.pz { background: #d4a017; box-shadow: 0 0 0 1px #7a5a00; } .dk-mk.fl { background: #8a1f1f; }
  .dk-ends { display: flex; justify-content: space-between; font-size: 11px; color: #8a7a5c; }
  .dk-step { width: 26px; height: 26px; border: 1px solid #b59a5e; background: #f3e3b8; border-radius: 5px; font-size: 16px; line-height: 1; cursor: pointer; color: #3a2a12; } .dk-step:disabled { opacity: .35; cursor: default; }
  .dk-num { display: inline-block; min-width: 34px; text-align: center; font-size: 17px; } .dk-in { width: 62px; padding: 3px 5px; border: 1px solid #b59a5e; border-radius: 5px; background: #fffaf0; font: inherit; }
  .dk-chg, input.dk-chg { color: #2f6b2f; } input.dk-chg { border-color: #2f6b2f; background: #eef6e6; }
  .dk-m-b { padding: 8px 0 4px; display: flex; gap: 8px; flex-wrap: wrap; } .dk-mbtn { padding: 5px 12px; border: 1px solid #b59a5e; background: #f3e3b8; border-radius: 6px; font: inherit; font-size: 13.5px; cursor: pointer; color: #3a2a12; }
  .dk-mbtn.on { background: #dcecc8; border-color: #2f6b2f; color: #2f6b2f; font-weight: 700; } .dk-mbtn:disabled { opacity: .45; cursor: default; } .dk-mbtn small { color: #6b5a40; }
  .dk-m-f { font-size: 12px; color: #6b5a40; padding-top: 6px; } .dk-m-f.bad { color: #a12a2a; font-weight: 700; } .dk-rest { margin-top: 10px; }
  @media (max-width: 1500px) { .dk-m { grid-template-columns: 118px minmax(170px, 1.2fr) minmax(150px, 1fr); padding: 5px 0; } .dk-stand .dk-kv { grid-template-columns: auto 1fr auto 1fr; } .dk-flow { padding: 6px 9px; } }
  @media (max-width: 1200px) { .dk-m { grid-template-columns: 110px minmax(0, 1fr); } .dk-m-r { grid-column: 2; } .dk-m-n { grid-column: 1 / 3; } }
  .dk-two.obra { grid-template-columns: minmax(430px, 1.25fr) minmax(0, 1.6fr); }
  .dk-stand { display: grid; grid-template-columns: minmax(0, 1.55fr) minmax(190px, 1fr); gap: 10px; align-items: start; }
  .dk-flow { display: flex; align-items: stretch; gap: 6px; background: #fbf3df; border: 2px solid #c9b48a; border-radius: 8px; padding: 8px 10px; }
  .dk-fl { flex: 1 1 0; min-width: 0; display: flex; flex-direction: column; gap: 1px; } .dk-fl b { font-size: 15px; } .dk-fl i { font-style: normal; font-size: 12px; color: #6b5a40; line-height: 1.35; }
  .dk-fl-h { font-size: 11px; letter-spacing: 1.2px; text-transform: uppercase; color: #8a6d2f; font-weight: 700; }
  .dk-arrow { align-self: center; color: #b08d3c; font-size: 20px; }
  .dk-idle { margin: 6px 0 0; padding: 5px 9px; background: #f6dcd3; border: 1px solid #c98a7a; border-radius: 6px; color: #8a1f1f; font-size: 13px; font-weight: 700; }
  .dk-note { margin: 4px 0 0; font-size: 12.5px; color: #7a4a12; } .dk-good { color: #2f6b2f; } .dk-bad { color: #a12a2a; } .dk-kv small { font-weight: 400; color: #6b5a40; font-size: 11.5px; }
  @media (max-width: 1500px) { .dk-two.obra { grid-template-columns: minmax(330px, 1fr) minmax(0, 1.2fr); } .dk-stand { grid-template-columns: minmax(0, 1fr); } }
  .dk-facts-box { background: #fbf3df; border: 2px solid #c9b48a; border-radius: 8px; padding: 9px 12px; }
  .dk-kv { display: grid; grid-template-columns: auto 1fr; gap: 2px 12px; font-size: 14px; } .dk-kv span { color: #6b5a40; } .dk-kv b { font-weight: 700; }
  .dk-row { display: grid; grid-template-columns: repeat(auto-fill, minmax(238px, 1fr)); gap: 10px; }
  .dk-card { background: #fbf3df; border: 2px solid #c9b48a; border-radius: 8px; padding: 10px 12px; }
  .dk-card.on { border-color: #1f6b3a; background: #e3f1dc; } .dk-card.no { border-color: #a12a2a; background: #f6dcd6; }
  .dk-card b { display: block; font-size: 15px; } .dk-card small { display: block; color: #5b4a33; font-size: 12px; margin-top: 4px; line-height: 1.35; }
  #dock input, #dock select { font: 14px Georgia, serif; padding: 3px 5px; border: 1px solid #a58c5f; border-radius: 4px; background: #fffaf0; color: #2a1c12; }
  .dk-ord input[type=number] { width: 78px; }
  .dk-ords { display: grid; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); gap: 10px; }
  .dk-ord { background: #fbf3df; border: 2px solid #c9b48a; border-radius: 8px; padding: 9px 12px 10px; cursor: pointer; display: flex; flex-direction: column; gap: 5px; }
  .dk-ord:hover { border-color: #6b4a24; }
  .dk-ord.on { border-color: #1f6b3a; background: #e3f1dc; box-shadow: inset 0 0 0 1px #1f6b3a; }
  .dk-ord-h { display: flex; align-items: baseline; gap: 8px; } .dk-ord-h b { font-size: 15px; flex: 1; }
  .dk-tick { font-size: 12px; color: #8a6a3a; white-space: nowrap; } .dk-ord.on .dk-tick { color: #1f6b3a; font-weight: 700; }
  .dk-what { font-size: 13px; color: #3a2a1a; line-height: 1.35; }
  .dk-set { font-size: 14px; display: flex; flex-wrap: wrap; align-items: center; gap: 6px; } .dk-set select { max-width: 100%; }
  .dk-prev { color: #1f6b3a; font-size: 13px; }
  .dk-facts { font-size: 12px; color: #6b5a40; line-height: 1.4; } .dk-risk { font-size: 12px; color: #a12a2a; line-height: 1.4; }
  .dk-btn { background: #6b4a24; color: #fbf3df; border: 0; border-radius: 6px; padding: 6px 12px; font: 700 13px Georgia, serif; cursor: pointer; margin: 6px 6px 0 0; }
  .dk-btn.alt { background: #fbf3df; color: #6b4a24; border: 1px solid #6b4a24; } .dk-btn.on { background: #1f6b3a; color: #fff; border-color: #1f6b3a; }
  .dk-btn.bad.on { background: #a12a2a; border-color: #a12a2a; } .dk-btn:disabled { opacity: .5; cursor: default; }
  .dk-link { color: #6b4a24; cursor: pointer; text-decoration: underline; font-size: 13px; background: none; border: 0; padding: 0; font-family: Georgia, serif; }
  .dk-line { margin: 2px 0; font-size: 14px; } .dk-dim { color: #6b5a40; font-size: 13px; }
  .dk-chip { display: inline-block; background: #e3f1dc; border: 1px solid #1f6b3a; border-radius: 12px; padding: 1px 10px; margin: 0 6px 3px 0; font-size: 13px; color: #2a1c12; }
  .dk-chip span { cursor: pointer; margin-left: 6px; color: #a12a2a; }
  #dkSheet table { border-collapse: collapse; width: 100%; font-size: 13px; } #dkSheet td, #dkSheet th { text-align: left; padding: 3px 8px; border-bottom: 1px solid #d9c7a0; vertical-align: top; }
  #dkSheet tr.me td { font-weight: 700; } #dkSheet tr.rival td { color: #a12a2a; }
  #dkSheet pre { font: 12px Consolas, monospace; background: #fbf3df; border: 1px solid #c9b48a; padding: 8px; overflow: auto; margin: 0; }
  .dk-rec { cursor: default; } .dk-rec table { margin: 4px 0; } .dk-rec th { font-weight: 400; color: #6b5a40; }
  #dkSheet table.dk-proj td:not(:first-child), #dkSheet table.dk-proj th:not(:first-child) { text-align: right; } #dkSheet table.dk-proj td.no { text-align: left; color: #6b5a40; }
  #dkSheet table.dk-proj tr.ans td:first-child { padding-left: 22px; color: #5b4a33; } #dkSheet table.dk-proj td.up { color: #1f6b3a; font-weight: 700; } #dkSheet table.dk-proj td.down { color: #a12a2a; font-weight: 700; }
  .dk-hint { background: #fbeec2; border: 1px solid #b8860b; border-radius: 6px; padding: 5px 30px 5px 10px; margin: 0 0 6px; font-size: 14px; position: relative; } .dk-hint b { letter-spacing: 1px; color: #6b4a24; margin-right: 8px; text-transform: uppercase; font-size: 12px; }
  .dk-hint span { position: absolute; right: 8px; top: 4px; cursor: pointer; color: #a12a2a; }
  #dkRoom { position: absolute; inset: 0; z-index: 30; background: #1c1420; } #dkRoom iframe { width: 100%; height: 100%; border: 0; display: block; }
  #dkRoomX { position: absolute; right: 12px; top: 12px; background: #f2c14e; color: #2a1c12; border: 0; border-radius: 6px; padding: 7px 14px; font: 700 14px Georgia, serif; cursor: pointer; }
  #dkRoomT { display: none; position: absolute; left: 200px; top: 18px; color: #f1e3c4; font: 14px Georgia, serif; text-shadow: 0 1px 2px #000; pointer-events: none; }
  .dk-led { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin: 0 0 6px; }
  .dk-led > div { background: #fbf3df; border: 2px solid #c9b48a; border-radius: 8px; padding: 8px 12px; }
  .dk-led > div.first { border-color: #b8860b; background: #fbeec2; }
  .dk-led b { font-size: 13px; letter-spacing: 1.5px; color: #6b4a24; display: block; } .dk-led .v { font-size: 22px; font-weight: 700; }
  .dk-led small { display: block; color: #5b4a33; font-size: 12px; }
  .dk-end { text-align: center; padding: 6px 0 2px; } .dk-end h1 { font-size: 30px; margin: 6px 0; } .dk-end p { font-size: 16px; margin: 4px 0; }
  #dkBar { height: var(--dockBar); display: flex; align-items: center; gap: 12px; padding: 0 12px; background: #2a1c12; color: #f1e3c4; border-top: 2px solid #f2c14e; white-space: nowrap; overflow: hidden; }
  .dk-tab { background: #3b2a1a; color: #e9d9b4; border: 1px solid #6b4a24; border-radius: 6px; padding: 8px 15px; font: 700 14px Georgia, serif; letter-spacing: 1.5px; cursor: pointer; flex: none; }
  .dk-tab:hover { border-color: #f2c14e; } .dk-tab.on { background: #f2c14e; color: #2a1c12; border-color: #f2c14e; }
  #dkWho { font-size: 14px; min-width: 0; overflow: hidden; text-overflow: ellipsis; flex-shrink: 1; } #dkWho b { color: #f2c14e; }
  #dkLed { font-size: 12px; color: #c9b48a; flex-shrink: 2; min-width: 0; overflow: hidden; text-overflow: ellipsis; } #dkLed b { color: #f1e3c4; }
  #dkRight { margin-left: auto; display: flex; align-items: center; gap: 10px; flex: none; }
  #dkCount { font-size: 13px; color: #c9b48a; } #dkCount.bad { color: #ff8f7a; font-weight: 700; }
  #dkSeal { background: #f2c14e; color: #2a1c12; border: 0; border-radius: 6px; padding: 9px 18px; font: 700 15px Georgia, serif; cursor: pointer; }
  #dkSeal:disabled { opacity: .55; cursor: default; }
  #dkMore { background: none; color: #c9b48a; border: 1px solid #6b4a24; border-radius: 6px; padding: 8px 9px; cursor: pointer; font: 13px Georgia, serif; }
  @media (max-width: 1800px) { #dkLed { display: none; } }      /* the cash is never cut to make room for the four books */
  .dk-strip { display: flex; flex-wrap: wrap; gap: 3px 16px; align-items: baseline; margin: 0 0 9px; padding: 5px 10px; background: #efe0b8; border-left: 4px solid #b08d3c; border-radius: 4px; font-size: 13px; }
  .dk-strip .h { letter-spacing: 1.2px; font-size: 11px; font-weight: 700; color: #6b4a24; } .dk-ok { color: #1f6b3a; font-weight: 700; } .dk-no { color: #a12a2a; font-weight: 700; }
  .dk-seg { display: inline-flex; margin: 0 12px 8px 0; } .dk-seg button { border: 1px solid #b59a5e; background: #f3e3b8; padding: 4px 11px; font: 13px Georgia, serif; cursor: pointer; color: #3a2a12; margin-left: -1px; }
  .dk-seg button:first-child { border-radius: 6px 0 0 6px; margin-left: 0; } .dk-seg button:last-child { border-radius: 0 6px 6px 0; } .dk-seg button.on { background: #6b4a24; color: #fbf3df; border-color: #6b4a24; }
  #dkSheet table.dk-pz td, #dkSheet table.dk-pz th { white-space: nowrap; vertical-align: middle; padding: 3px 9px; } #dkSheet table.dk-pz th { font-weight: 400; color: #6b5a40; font-size: 12px; position: sticky; top: -10px; background: #f1e3c4; z-index: 2; }
  #dkSheet table.dk-pz .n { text-align: right; } #dkSheet table.dk-pz td.w { white-space: normal; min-width: 190px; color: #4a3a22; font-size: 12.5px; }
  tr.dk-pzr { cursor: pointer; } tr.dk-pzr:hover td { background: #fbf3df; } tr.dk-pzr.mine td:first-child { font-weight: 700; } tr.dk-pzr.open td { background: #fbeec2; border-bottom-color: transparent !important; }
  tr.dk-pzd td { background: #fbf3df; white-space: normal !important; padding: 8px 12px 12px !important; } .dk-pzg { display: grid; grid-template-columns: auto minmax(200px, 1fr) minmax(220px, 1fr); gap: 18px; align-items: start; }
  .dk-spark { vertical-align: middle; } .dk-star { color: #b8860b; } .dk-pzh { font-size: 13px; color: #4a3a22; margin: 0 0 8px; }
  .dk-mk.ts { background: #2f4f8a; }
  @media (max-width: 1500px) { .dk-pzg { grid-template-columns: auto minmax(0, 1fr); } #dkSheet table.dk-pz .x { display: none; } }
  .dk-rel { display: grid; grid-template-columns: minmax(250px, 320px) minmax(0, 1fr); gap: 14px; align-items: start; }
  .dk-rl { background: #fbf3df; border: 2px solid #c9b48a; border-radius: 8px; max-height: 330px; overflow: auto; position: sticky; top: 0; }
  .dk-rr { display: grid; grid-template-columns: 26px 1fr auto; gap: 0 6px; align-items: center; padding: 5px 9px; border-bottom: 1px solid #e3d3ad; cursor: pointer; font-size: 13.5px; }
  .dk-rr:hover { background: #f5e8c6; } .dk-rr.on { background: #f2c14e; } .dk-rr i { font-style: normal; color: #8a7a5c; font-size: 12px; text-align: right; } .dk-rr small { grid-column: 2 / 4; color: #6b5a40; font-size: 11.5px; }
  .dk-bdg { display: inline-block; padding: 0 6px; margin-left: 4px; border-radius: 8px; font-size: 11px; line-height: 16px; background: #e2d0a8; color: #4a3520; white-space: nowrap; } .dk-bdg.r { background: #a12a2a; color: #fff; } .dk-bdg.g { background: #1f6b3a; color: #fff; } .dk-bdg.b { background: #2f4f8a; color: #fff; }
  .dk-rh { display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; margin: 0 0 6px; } .dk-rh b { font-size: 19px; } .dk-rh span { color: #5b4a33; font-size: 13.5px; }
  .dk-rg { display: grid; grid-template-columns: minmax(0, 1fr) minmax(380px, 1.1fr); gap: 16px; align-items: start; }
  .dk-acts { display: grid; grid-template-columns: 1fr; gap: 5px; }
  .dk-act { display: grid; grid-template-columns: minmax(150px, auto) 1fr auto; gap: 2px 8px; align-items: center; background: #fbf3df; border: 1px solid #c9b48a; border-radius: 7px; padding: 4px 9px; font-size: 13.5px; min-height: 30px; }
  .dk-act.on { border-color: #1f6b3a; background: #e3f1dc; } .dk-act.off { opacity: .6; } .dk-act b { font-size: 13.5px; } .dk-act small { grid-column: 1 / 4; color: #6b5a40; font-size: 12px; line-height: 1.3; }
  .dk-act input[type=number] { width: 78px; } .dk-act input[type=text] { width: 100%; min-width: 120px; box-sizing: border-box; } .dk-act .dk-btn { margin: 0; padding: 4px 10px; }
  .dk-kind { font-size: 10.5px; letter-spacing: .8px; text-transform: uppercase; color: #8a6d2f; margin-left: 6px; }
  .dk-holds { margin: 6px 0 0; padding: 6px 10px; background: #fbeec2; border: 1px solid #b8860b; border-radius: 6px; font-size: 13px; line-height: 1.4; } .dk-holds b { letter-spacing: 1.2px; font-size: 11px; color: #6b4a24; display: block; }
  .dk-oh { display: flex; gap: 10px; align-items: baseline; flex-wrap: wrap; margin: 0 0 7px; font-size: 13px; color: #5b4a33; } .dk-oh b { font-size: 12px; letter-spacing: 1.5px; color: #6b4a24; }
  .dk-pill { padding: 1px 10px; border-radius: 10px; font-size: 12px; font-weight: 700; background: #dcecc8; color: #1f6b3a; white-space: nowrap; } .dk-pill.bad { background: #f6dcd3; color: #8a1f1f; }
  .dk-tiles { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px; margin: 0 0 8px; }
  .dk-tile { background: #fbf3df; border: 2px solid #c9b48a; border-radius: 8px; padding: 6px 10px 7px; display: flex; flex-direction: column; min-width: 0; }
  .dk-tile b { font-size: 21px; white-space: nowrap; line-height: 1.25; } .dk-tile b small { font-size: 13px; } .dk-tile i { font-style: normal; font-size: 12px; color: #6b5a40; line-height: 1.3; } .dk-tile.bad b { color: #a12a2a; } .dk-tile.good b { color: #1f6b3a; }
  .dk-under { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 10px; align-items: start; margin-top: 8px; } .dk-under.one { grid-template-columns: minmax(0, 1fr); } .dk-under .dk-holds:first-child, .dk-under .dk-idle:first-child { margin-top: 0; }
  .dk-store { margin-top: 8px; background: #fbf3df; border: 2px solid #c9b48a; border-radius: 8px; padding: 6px 10px; font-size: 13px; line-height: 1.55; } .dk-store > div > b { display: inline-block; min-width: 52px; } .dk-store i { font-style: normal; color: #b08d3c; }
  .dk-store small { display: block; color: #6b5a40; font-size: 12px; line-height: 1.35; margin-top: 2px; }
  .dk-accb { background: #fbf3df; border: 2px solid #c9b48a; border-radius: 8px; padding: 6px 8px; } .dk-accb > b { letter-spacing: 1.2px; font-size: 11px; color: #6b4a24; display: block; padding: 0 4px 2px; }
  #dkSheet table.dk-acc td { padding: 2px 5px; font-size: 13px; border-bottom: 0; vertical-align: baseline; } #dkSheet table.dk-acc td.n { text-align: right; white-space: nowrap; font-weight: 700; } #dkSheet table.dk-acc td.h { color: #6b5a40; font-size: 12px; }
  #dkSheet table.dk-acc tr.sum td { border-top: 1px solid #c9b48a; }
  @media (max-width: 1500px) { .dk-tiles { grid-template-columns: repeat(2, minmax(0, 1fr)); } .dk-under { grid-template-columns: minmax(0, 1fr); } }
  @media (max-width: 1300px) { .dk-rg { grid-template-columns: minmax(0, 1fr); } }
  @media (max-width: 1150px) { .dk-tab { padding: 8px 9px; letter-spacing: .5px; } .dk-two, .dk-two.obra { grid-template-columns: minmax(0, 1fr); } }`;
  document.head.appendChild(Object.assign(document.createElement('style'), { textContent: css }));

  const dock = Object.assign(document.createElement('div'), { id: 'dock' });
  dock.innerHTML = '<div id="dkPanel"><div id="dkSubs"></div><div id="dkPicked"></div><div id="dkSheet"></div></div><div id="dkBar"></div>';
  document.body.appendChild(dock);
  const $ = id => dock.querySelector('#' + id);
  const subsEl = $('dkSubs'), pickedEl = $('dkPicked'), sheet = $('dkSheet'), bar = $('dkBar');
  for (const ev of ['keydown', 'keyup', 'wheel', 'mousedown', 'mousemove', 'dblclick']) dock.addEventListener(ev, e => e.stopPropagation());   // the city's keys and mouse stay off the dock

  let st = null;
  let ui = { tab: 'casa', sub: {}, open: true, mode: '', rel: '', rv: {} };   // mode: '' the sheets, 'sello' the scribe and the seal, 'plaza', 'parte'; rel: the house open on Relaciones
  const Q = new URLSearchParams(location.search);            // a link to one place on the screen: /play3d?tab=cabildo&sub=justicia, ?tab=plaza
  let linked = Q.get('tab');
  const picked = new Set();        // ids of the cards chosen
  let answers = {};                // offer id -> 'accept' | 'reject'
  let written = [];                // plain-word letters
  let edits = {};                  // card id -> {num, house}: what the person set on a card
  let scribe = null, busy = '', report = false;

  const plain = t => String(t || '').replace(/(\d)\.(\d)/g, '$1,$2').replace(/ PoE\b/g, ' pesos');
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const post = (url, body) => fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).then(r => r.json());
  const neg = t => t.replace(/^-/, '−');                             // the minus sign, never a hyphen
  const fmt = n => neg(Math.round(Number(n) || 0).toLocaleString('es'));
  const p2 = n => neg((Number(n) || 0).toLocaleString('es', { minimumFractionDigits: 2, maximumFractionDigits: 2 }));
  const dec = n => neg((Number(n) || 0).toLocaleString('es', { maximumFractionDigits: 1 }));
  const cap = s => { s = String(s || ''); return s ? s[0].toUpperCase() + s.slice(1) : s; };
  const artG = n => { n = String(n || '').toLowerCase(); const a = st && st.articles && st.articles[n], w = n.split(' ')[0];      // the name's article, from the host's table (seat_cards.ARTICLES); a name it does not hold is guessed
    return a || (w.endsWith('s') ? (w.endsWith('as') ? 'las' : 'los') : w.endsWith('a') && w !== 'agua' ? 'la' : 'el'); };
  const elG = n => artG(n) + ' ' + String(n || '').toLowerCase();                                    // 'cal' -> 'la cal'
  const deG = n => artG(n) === 'el' ? 'del ' + String(n || '').toLowerCase() : 'de ' + elG(n);       // 'ropa' -> 'de la ropa', 'cal' -> 'de la cal'
  const nES = v => String(v).replace('.', ',');
  const one = (v, word) => { const w = String(word).split(' '); if (Number(v) === 1 && /s$/.test(w[0])) w[0] = w[0].slice(0, -1); return nES(v) + ' ' + w.join(' '); };   // (1, 'piezas') -> '1 pieza'
  const LOAN = { rate: 5, turns: 8 };      // a loan by letter: the per cent charged each turn on what was lent, and its term
  const gname = g => (st.good_names && st.good_names[g]) || String(g || '').replace(/_/g, ' ');
  const goods = l => (l || []).map(x => dec(x.qty) + ' de ' + x.name).join(', ') || '—';
  const lettersOut = () => Object.entries(answers).map(([id, a]) => a + ' ' + id).concat(written);
  const cardOf = id => st.cards.find(c => c.id === id);
  const LK = /^(say|spy|gremio|marry|borrow|loan)\s+/;
  function letterParts(line) {         // 'borrow Minas del Chocó 200 5 8' -> {kind, to, val}
    const k = (line.match(LK) || [])[1]; if (!k) return null;
    let rest = line.replace(LK, ''), to = rest, val = '';
    if (k === 'say') { const i = rest.indexOf(':'); to = rest.slice(0, i).trim(); val = rest.slice(i + 1).trim(); }
    else if (k !== 'spy') { const w = rest.split(' '), mine = w[w.length - 1] === 'mine', drop = k === 'gremio' ? 1 : k === 'marry' ? (mine ? 2 : 1) : 3;
      to = w.slice(0, w.length - drop).join(' '); val = w[w.length - drop]; return { kind: k === 'marry' ? (mine ? 'marry' : 'marrytheirs') : k, to, val }; }
    return { kind: k, to, val };
  }
  const lw = {};                       // a letter's line -> its words.  The host writes them (/api/seat/words, seat_cards.letter_words): one source, so the chip reads as the book of orders will
  function letterWords(line) { const p = letterParts(line); const to = String((p || {}).to || 'otra casa'), a = /^El /.test(to) ? 'l ' + to.slice(3) : ' ' + to; return lw[line] || (p && p.kind === 'say' ? 'A' + a + ': «' + p.val + '»' : 'Carta a' + a); }
  async function wordLetters() {
    const need = written.filter(w => !lw[w]); if (!need.length) return;
    const d = await post('/api/seat/words', { letters: need }).catch(() => null);
    if (d && d.words) { need.forEach((w, i) => { if (d.words[i]) lw[w] = d.words[i]; }); render(); }
  }
  const OBRA = 'obra:';
  const ONLY = { casa: ['fundar', 'sombra'], cabildo: ['abastos', 'justicia'] };

  function orderOf(c) {               // the engine's own example, with the person's number and choice put in it
    const o = JSON.parse(JSON.stringify(c.order)), e = edits[c.id] || {};
    const put = (path, v) => { let t = o; for (const k of path.slice(0, -1)) t = t[k]; t[path[path.length - 1]] = v; };
    if (c.field && e.num != null && e.num !== '') put(c.field.path, Number(e.num));
    if (c.choose) put(c.choose.path, e.house != null ? e.house : c.choose.value);
    if (e.max != null && e.max !== '' && 'max_price' in o) o.max_price = Number(e.max);     // the input's ceiling, from the works' settings
    return o;
  }
  function said(c) {                  // "Precio de la ropa · -20 %", "Hacer un regalo · 40 pesos · a Minas del Chocó"
    const e = edits[c.id] || {}, f = c.field, ch = c.choose, out = [c.title];
    if (f) { const v = e.num != null ? e.num : f.value; out.push(f.say === 'pct' ? (v > 0 ? '+' : v < 0 ? '−' : '') + nES(Math.abs(v)) + ' %' : f.say ? f.say.replace('{}', nES(v)) :
      c.verb === 'PROBANZA' && !Number(v) ? 'sin pagar a los testigos' : /^pesos/.test(f.after) && (f.step || 1) < 1 ? p2(v) + ' ' + f.after : one(v, f.after)); }
    if (e.max != null && e.max !== '' && 'max_price' in c.order) out.push('tope ' + p2(e.max) + ' pesos');
    if (ch) { const v = e.house != null ? e.house : ch.value, o = ch.options.find(x => x.value === v), lab = String(o ? o.label : v);
      if (c.verb === 'VOTE') return 'Votar a ' + lab;
      out.push(ch.label === 'a' ? (/^El /.test(lab) ? 'al ' + lab.slice(3) : 'a ' + lab) : (ch.label ? ch.label + ' ' : '') + lab); }
    return out.join(' · ');
  }
  const payload = () => ({ orders: [...picked].map(cardOf).filter(Boolean).map(orderOf), letters: lettersOut() });

  /* ------------------------------------------------------------ the tabs and what each holds */
  function subsOf(tabKey) {           // the tab's sub-tabs; under CASA, one for each works the house holds, after Resumen
    const t = st.tabs.find(x => x.key === tabKey), out = t.subs.map(s => ({ key: s.key, name: s.name }));
    const full = l => l.filter(s => !(ONLY[tabKey] || []).includes(s.key) || cardsAt(tabKey, s.key).length);   // a sub-tab that only holds orders, with none to give, is not shown (T6)
    if (tabKey !== 'casa') return full(out);
    const own = [], seen = new Set();
    for (const b of (st.casa && st.casa.buildings) || []) if (!seen.has(b.name)) { seen.add(b.name); const k = st.casa.buildings.filter(x => x.name === b.name).length; own.push({ key: OBRA + b.name, name: cap(b.name) + (k > 1 ? ' ×' + k : ''), own: true }); }
    for (const c of st.cards) if (c.tab === 'casa' && c.sub.startsWith(OBRA) && !seen.has(c.sub.slice(OBRA.length))) { seen.add(c.sub.slice(OBRA.length)); own.push({ key: c.sub, name: c.sub_name, own: true }); }
    out.splice(1, 0, ...own);
    return full(out);
  }
  function norm(s) {                  // a game whose host was started before 2026-12-24 sends the earlier tabs: the same screen is made of them
    if (!s || !s.tabs) return s;
    const t = k => s.tabs.find(x => x.key === k), drop = (x, ks) => { if (x) x.subs = x.subs.filter(q => !ks.includes(q.key)); }, P = t('persona'), C = t('cabildo');
    drop(P, ['honra', 'tratos', 'casas']); drop(t('gremio'), ['abastos']);
    if (P && !P.subs.some(q => q.key === 'relaciones')) P.subs.splice(1, 0, { key: 'relaciones', name: 'Relaciones' });
    if (C && !C.subs.some(q => q.key === 'abastos')) C.subs.splice(2, 0, { key: 'abastos', name: 'Abastos y obras públicas' });
    for (const c of s.cards || []) { if (c.tab === 'persona' && c.sub === 'honra') c.sub = c.verb === 'PROBANZA' ? 'familia' : 'relaciones'; if (c.tab === 'gremio' && c.sub === 'abastos') c.tab = 'cabildo'; }
    return s;
  }
  const cardsAt = (tab, sub) => st.cards.filter(c => c.tab === tab && (sub == null || c.sub === sub));
  const curSub = () => { const ss = subsOf(ui.tab); return ss.find(s => s.key === ui.sub[ui.tab]) ? ui.sub[ui.tab] : (ui.sub[ui.tab] = (ss.find(s => cardsAt(ui.tab, s.key).length) || ss[0]).key); };

  function cardHtml(c) {
    const e = edits[c.id] || {}, f = c.field, ch = c.choose, on = picked.has(c.id);
    return '<div class="dk-ord' + (on ? ' on' : '') + '" data-card="' + esc(c.id) + '"><div class="dk-ord-h"><b>' + esc(c.title) + '</b><span class="dk-tick">' + (on ? '✓ elegida' : 'Elegir') + '</span></div>' +
      (c.what ? '<div class="dk-what">' + esc(c.what) + '</div>' : '') +
      (f ? '<div class="dk-set">' + esc(f.before) + ' <input type="number" data-num="' + esc(c.id) + '" step="' + (f.step || 'any') + '"' + (f.min != null ? ' min="' + f.min + '"' : '') + (f.max != null ? ' max="' + f.max + '"' : '') +
        ' value="' + esc(e.num != null ? e.num : f.value) + '"> ' + esc(f.after) + (c.preview ? ' <span class="dk-prev" data-prev="' + esc(c.id) + '">' + esc(prevText(c)) + '</span>' : '') + '</div>' : '') +
      (ch ? '<div class="dk-set">' + (ch.label ? esc(ch.label) + ' ' : '') + '<select data-house="' + esc(c.id) + '">' + ch.options.map(o => '<option value="' + esc(o.value) + '"' +
        ((e.house != null ? e.house : ch.value) === o.value ? ' selected' : '') + '>' + esc(o.label) + '</option>').join('') + '</select></div>' : '') +
      (c.facts.concat(plazaFacts(c)).length ? '<div class="dk-facts">' + c.facts.concat(plazaFacts(c)).map(esc).join(' ') + '</div>' : '') +
      c.risk.map(r => '<div class="dk-risk">⚠ ' + esc(r) + '</div>').join('') + '</div>';
  }
  function prevText(c) {              // "→ quedaría en 28,03 pesos" under a price change
    const e = edits[c.id] || {}, v = c.preview.base * (1 + Number(e.num != null ? e.num : c.field.value) / 100);
    return isFinite(v) ? '→ ' + c.preview.say.replace('{}', v.toLocaleString('es', { maximumFractionDigits: 2 })) : '';
  }
  const orders = (list, none) => '<h3>ÓRDENES POSIBLES</h3>' +
    (list.length ? '<div class="dk-ords">' + list.map(cardHtml).join('') + '</div>' : '<p class="dk-line dk-dim">' + esc(none || 'Nada que ordenar aquí esta vuelta.') + '</p>');

  /* ------------------------------------------------------------ a works' settings (SEAT_STORY_PLAN, T2) */
  // The same orders as the cards, given as settings that stay: a change picks its card with the number in it, and putting the
  // setting back where it was unpicks it.  Nothing is sent that a card could not send.
  let capWarn = false;
  function setPick(id, on) {
    if (!on) { picked.delete(id); return true; }
    if (picked.has(id)) return true;
    if (picked.size >= st.max_orders) { capWarn = true; return false; }
    picked.add(id); return true;
  }
  const priceAt = (c, pct) => { const b = c.bounds || [0, Infinity]; return Math.min(b[1], Math.max(b[0], c.preview.base * (1 + pct / 100))); };
  const priceRead = c => { const e = edits[c.id] || {}, pct = picked.has(c.id) ? Number(e.num) || 0 : 0;
    return pct ? '<b class="dk-chg">' + p2(c.preview.base) + ' → ' + p2(priceAt(c, pct)) + ' pesos</b> <small>' + (pct > 0 ? '+' : '−') + Math.abs(pct) + ' %</small>' : '<b>' + p2(c.preview.base) + ' pesos</b> <small>sin cambios</small>'; };
  function mandos(list, bs) {
    const w = (bs[0] && bs[0].b.standing) || null, by = v => list.filter(c => c.verb === v && c.read !== false);
    if (!w || !w.makes) return orders(list);
    const hands = bs.reduce((n, x) => n + (x.b.standing ? x.b.standing.hands : 0), 0), room = bs.reduce((n, x) => n + (x.b.standing ? x.b.standing.room : 0), 0);
    const wage = bs.reduce((n, x) => n + ((x.b.standing && x.b.standing.wage) || 0), 0);
    const rows = [], used = new Set(), row = (label, ctl, read, note) => rows.push('<div class="dk-m"><span class="dk-m-l">' + label + '</span><div class="dk-m-c">' + ctl + '</div><div class="dk-m-r">' + read + '</div>' + (note ? '<div class="dk-m-n">' + note + '</div>' : '') + '</div>');
    for (const c of by('PRICE')) { if (!c.preview || !c.field) continue; used.add(c.id);
      const f = c.field, e = edits[c.id] || {}, pct = picked.has(c.id) ? Number(e.num) || 0 : 0, good = c.order.good, pz = good === w.makes ? w.plaza.makes : null;
      const at = v => 100 * ((v / c.preview.base - 1) * 100 - f.min) / (f.max - f.min), g = (st.gremios || []).find(x => x.good === good && x.floor);
      const mark = (v, cls, tip) => v == null ? '' : at(v) < 0 || at(v) > 100 ? '' : '<span class="dk-mk ' + cls + '" style="left:' + at(v).toFixed(1) + '%" title="' + esc(tip) + '"></span>';
      const cp = (((st.plaza || {}).goods || []).find(x => x.good === good) || {}).cap;
      const far = pz == null ? '' : at(pz) > 100 ? 'en la plaza está a ' + p2(pz) + ' pesos, más de lo que puedes subir esta vuelta' : at(pz) < 0 ? 'en la plaza está a ' + p2(pz) + ' pesos, menos de lo que puedes bajar esta vuelta' : 'marca dorada: en la plaza, a ' + p2(pz);
      row('Precio ' + esc(deG(gname(good))), '<div class="dk-track">' + mark(pz, 'pz', 'en la plaza') + (g ? mark(g.floor, 'fl', 'precio mínimo del gremio') : '') + mark(cp, 'ts', 'la tasa del Cabildo') +
        '<input type="range" data-mprice="' + esc(c.id) + '" min="' + f.min + '" max="' + f.max + '" step="1" value="' + pct + '"></div><div class="dk-ends"><span>' + p2(priceAt(c, f.min)) + '</span><span>' + p2(priceAt(c, f.max)) + '</span></div>',
        '<span data-mread="' + esc(c.id) + '">' + priceRead(c) + '</span>', [far, g ? 'Precio mínimo del gremio: ' + p2(g.floor) + ' pesos' : '', cp != null ? 'Tasa del Cabildo: ' + p2(cp) + ' pesos (marca azul)' : ''].filter(Boolean).join(' · ')); }
    const hire = by('HIRE')[0], fire = by('FIRE')[0];
    if (hire || fire) { [hire, fire].forEach(c => c && used.add(c.id));
      const d = hire && picked.has(hire.id) ? Number((edits[hire.id] || {}).num) || 0 : fire && picked.has(fire.id) ? -(Number((edits[fire.id] || {}).num) || 0) : 0, t = hands + d, each = hands ? wage / hands : null;
      const up = hire ? Math.min(room, hands + (hire.field.max || 10)) : hands, dn = fire ? 0 : hands;
      row('Brazos', '<button class="dk-step" data-mhands="-1"' + (t <= dn ? ' disabled' : '') + '>−</button><b class="dk-num' + (d ? ' dk-chg' : '') + '">' + t + '</b><button class="dk-step" data-mhands="1"' + (t >= up ? ' disabled' : '') + '>+</button> <small>de ' + room + '</small>',
        d ? '<b class="dk-chg">' + hands + ' → ' + t + ' brazos</b>' + (each != null ? ' <small>jornales ' + p2(wage) + ' → ' + p2(each * t) + '</small>' : '') : '<b>' + hands + ' brazos</b>' + (wage ? ' <small>jornales: ' + p2(wage) + ' pesos por vuelta</small>' : ''),
        (w.hire_no && d >= 0 ? '<span class="dk-bad">' + esc(w.hire_no) + '</span>' : w.idle && w.idle.cause === 'input' && d >= 0 ? 'más brazos no harán más hasta que haya ' + esc(gname(w.uses)) : w.can_make != null ? 'con ' + hands + ' brazos hace hasta ' + w.can_make + (w.can_make === 1 ? ' pieza' : ' piezas') + ' por vuelta' + (w.tools && w.tools.mult > 1 ? ', contando las herramientas' : '') : '') + (hire && hire.field.max && t < up ? ' · no más de ' + hire.field.max + ' más por orden' : '')); }
    for (const c of by('STOCK')) { if (!c.field) continue; used.add(c.id);
      const si = c.order.good === w.uses ? w.set.input : null, e = edits[c.id] || {}, on = picked.has(c.id), cur = (si && si.stock) || 0, curMax = si && si.max_price != null ? si.max_price : c.order.max_price;
      const v = on && e.num != null ? e.num : cur, mx = on && e.max != null ? e.max : (curMax != null ? curMax : '');
      row('Compra de ' + esc(gname(c.order.good).toLowerCase()), 'tener <button class="dk-step" data-mstock="-5" data-id="' + esc(c.id) + '">−</button><input type="number" class="dk-in' + (on ? ' dk-chg' : '') + '" data-m="stock" data-num="' + esc(c.id) + '" min="0" step="1" value="' + esc(v) + '"><button class="dk-step" data-mstock="5" data-id="' + esc(c.id) + '">+</button>' +
        ' · tope <input type="number" class="dk-in' + (on ? ' dk-chg' : '') + '" data-m="stock" data-mmax="' + esc(c.id) + '" min="0" step="0.5" value="' + esc(mx) + '"> pesos',
        on ? '<b class="dk-chg">' + dec(cur) + ' → ' + dec(v) + '</b>' : cur ? '<b>ahora: tener ' + dec(cur) + '</b>' : '<b class="dk-bad">no tienes compra ordenada</b>',
        (c.order.good === w.uses ? 'hay ' + dec(w.on_hand) + ' en almacén' + (w.takes ? ' · cada pieza gasta ' + dec(w.takes) : '') + (w.plaza.uses != null ? ' · en la plaza, a ' + p2(w.plaza.uses) : '') : '') +
        (mx !== '' && c.order.good === w.uses && w.plaza.uses != null && Number(mx) < w.plaza.uses ? ' · <span class="dk-bad">Tu tope está por debajo del precio de la plaza: puede que no compres nada.</span>' : '')); }
    const btns = by('DUMP').map(c => { used.add(c.id); const on = picked.has(c.id), n = c.order.good === w.makes ? w.stock : null;
      return '<button class="dk-mbtn' + (on ? ' on' : '') + '" data-mtoggle="' + esc(c.id) + '"' + (n === 0 && !on ? ' disabled title="no hay nada en almacén"' : '') + '>' + (on ? '✓ ' : '') + esc(c.title) + ([n != null ? dec(n) + ' en almacén' : '', c.dump_pct ? 'al ' + c.dump_pct + ' % del precio de la plaza' : ''].filter(Boolean).length ? ' <small>' + [n != null ? dec(n) + ' en almacén' : '', c.dump_pct ? 'al ' + c.dump_pct + ' % del precio de la plaza' : ''].filter(Boolean).join(', ') + '</small>' : '') + '</button>'; }).join('');
    const rest = list.filter(c => !used.has(c.id));
    const n = picked.size, warn = capWarn; capWarn = false;
    return '<h3>ÓRDENES FIJAS</h3><div class="dk-mandos">' + rows.join('') + (btns ? '<div class="dk-m-b">' + btns + '</div>' : '') +
      '<div class="dk-m-f' + (warn ? ' bad' : '') + '">' + (warn ? 'Solo ' + st.max_orders + ' órdenes por vuelta: quita una para elegir otra.' : n + ' de ' + st.max_orders + ' órdenes · en verde, lo que cambias · valen hasta que las cambies') + '</div></div>' +
      (rest.length ? '<div class="dk-ords dk-rest">' + rest.map(cardHtml).join('') + '</div>' : '');
  }

  /* ------------------------------------------------------------ what came of last turn's orders (SEAT_STORY_PLAN, T3) */
  const lastRep = () => st.report && st.report.turn === st.turn - 1 ? st.report : null;
  const mark = o => '<span class="' + (o.ok ? 'dk-ok' : 'dk-no') + '">' + (o.ok ? '✓' : '✗') + '</span> ';
    function strip(tab, sub, extra) {   // at the top of a sheet: the orders given here last turn, and what the gates did with each
    const r = lastRep(), mine = r ? r.orders.filter(o => o.tab === tab && o.sub === sub) : [];
    if (!mine.length && !extra) return '';
    return '<div class="dk-strip"><span class="h">LA VUELTA PASADA</span>' + mine.map(o => '<span>' + mark(o) + esc(o.words) + ' <span class="dk-dim">' + (o.ok ? '' : 'Rechazada. ') + esc(o.message) + '</span></span>').join('') +
      (extra ? '<span class="dk-dim">' + extra + '</span>' : '') + (mine.length ? '<button class="dk-link" data-mode="parte">ver el parte</button>' : '') + '</div>';
  }
  const sg = n => (n > 0 ? '+' : n < 0 ? '−' : '') + fmt(Math.abs(n));
  function orderCards(e) {
    return (e.orders.length ? '<div class="dk-row">' + e.orders.map(o => '<div class="dk-card ' + (o.ok ? 'on' : 'no') + '"><b>' + mark(o) + esc(o.words) + '</b><small>' + (o.ok ? 'Hecho. ' : 'Rechazada. ') + esc(o.message) + '</small>' +
        (o.tab && o.sub ? '<small><button class="dk-link" ' + (o.tab === 'plaza' ? 'data-plaza=""' : 'data-tab="' + esc(o.tab) + '" data-to="' + esc(o.sub) + '"') + '>ver su página</button></small>' : '') + '</div>').join('') + '</div>'
      : '<p class="dk-line dk-dim">No diste ninguna orden: la casa siguió como estaba.</p>') +
      e.letters.map(l => '<p class="dk-line">' + mark(l) + '✉ ' + esc(l.words || '') + (l.words && !/[.!?»]$/.test(l.words) ? '.' : '') + ' <span class="dk-dim">' + (l.ok ? '' : 'Rechazada. ') + esc(l.message) + '</span></p>').join('');
  }
  function parteSheet() {             // the turn's report: shown first after the seal
    const e = st.report;
    const news = (st.happened || []).map(l => '<p class="dk-line"><b>' + esc(l) + '</b></p>').join('');     // a death, a debt collected, a proof read, a price over the tasa
    if (!e) return '<h3>EL PARTE</h3>' + news + '<p class="dk-line dk-dim">Aún no has sellado ninguna vuelta. Aquí verás, tras cada sello, qué fue de cada orden y qué hizo tu casa.</p>';
    const a = e.after || {}, bs = ((st.casa && st.casa.buildings) || []).filter(b => b.standing && b.standing.makes), fresh = e.turn === st.turn - 1;
    const works = fresh ? bs.map(b => { const w = b.standing; return '<p class="dk-line"><button class="dk-link" data-tab="casa" data-to="' + esc(OBRA + b.name) + '">' + esc(cap(b.name)) + '</button>: hizo ' + dec(w.made) + (w.can_make != null && w.made <= w.can_make ? ' de ' + w.can_make : '') +
      ', vendió ' + dec(w.sold) + (w.takings ? ' por ' + fmt(w.takings) + ' pesos' : '') + (w.bought ? ' y compró ' + dec(w.bought) + ' de ' + esc(gname(w.uses).toLowerCase()) + ' a ' + p2(w.paid) : '') + '.' +
      (w.idle ? ' <span class="dk-no">Parada. ' + esc(w.idle.text) + '</span>' : '') + '</p>'; }).join('') : '';
    return '<div class="dk-two"><div><h3>LO QUE PASÓ EN TU CASA EN LA VUELTA ' + e.turn + '</h3>' + kv([a.gold != null && e.gold != null ? ['Caja', fmt(e.gold) + ' → ' + fmt(a.gold) + ' pesos <small class="' + (a.gold < e.gold ? 'dk-bad' : 'dk-good') + '">' + sg(Math.round(a.gold) - Math.round(e.gold)) + '</small>'] : null,
        a.hands != null ? ['Brazos', fmt(a.hands)] : null]) + news + works +
      (fresh ? ((st.inquiries || {}).learned || []).filter(q => q.turn === e.turn).map(q => '<p class="dk-line">Llegó lo que mandaste averiguar de <button class="dk-link" data-write="' + esc(q.about) + '">' + esc(q.about) + '</button>: ' + esc(q.said) + (q.found ? ' <span class="dk-no">Esa casa supo que preguntaste.</span>' : '') + '</p>').join('') : '') +
      (st.letters.length ? '<p class="dk-line"><button class="dk-btn alt" data-write="' + esc(st.letters[0].from) + '">✉ Te han escrito: ' + st.letters.length + (st.letters.length === 1 ? ' carta espera' : ' cartas esperan') + ' respuesta</button></p>' : '') +
      '<p class="dk-line"><button class="dk-btn" id="dkGo">Dar las órdenes de la vuelta ' + st.turn + '</button><button class="dk-btn alt" data-tab="casa" data-to="ordenes">Ver todas las órdenes</button></p></div>' +
      '<div><h3>QUÉ FUE DE TUS ÓRDENES DE LA VUELTA ' + e.turn + '</h3>' + orderCards(e) + '</div></div>';
  }
  function ordersBook() {             // every turn's orders, for the whole game
    const log = (st.orders_log || []).slice().reverse();
    if (!log.length) return '<h3>ÓRDENES DADAS</h3><p class="dk-line dk-dim">Aún no has sellado ninguna vuelta. Cada orden que des queda escrita aquí, con lo que fue de ella.</p>';
    return '<h3>ÓRDENES DADAS EN TODA LA PARTIDA</h3><table><tr><th>vuelta</th><th>orden</th><th>hecha</th><th>qué pasó</th><th>caja, en pesos</th></tr>' + log.map(e => { const a = e.after, n = Math.max(1, e.orders.length + e.letters.length);
      const cash = '<td rowspan="' + n + '">' + (a && a.gold != null && e.gold != null ? fmt(e.gold) + ' → ' + fmt(a.gold) + ' <span class="' + (a.gold < e.gold ? 'dk-bad' : 'dk-good') + '">' + sg(Math.round(a.gold) - Math.round(e.gold)) + '</span>' : e.gold != null ? fmt(e.gold) + ' → …' : '—') + '</td>';
      const rows = e.orders.map(o => '<td>' + esc(o.words) + '</td><td>' + mark(o) + '</td><td>' + esc(o.message) + '</td>')
        .concat(e.letters.map(l => '<td>✉ ' + esc(l.words) + '</td><td>' + mark(l) + '</td><td>' + esc(l.message) + '</td>'));
      if (!rows.length) rows.push('<td colspan="3" class="dk-dim">ninguna orden: la casa siguió como estaba</td>');
      return rows.map((r, i) => '<tr>' + (i ? '' : '<td rowspan="' + n + '">' + e.turn + '</td>') + r + (i ? '' : cash) + '</tr>').join(''); }).join('') + '</table>';
  }

  /* ------------------------------------------------------------ the plaza: the market sheet (SEAT_STORY_PLAN, T4) */
  function spark(s, w, h, quiet) {
    if (!s || s.length < 2) return quiet ? '' : '<span class="dk-dim">—</span>';
    const lo = Math.min(...s), r = (Math.max(...s) - lo) || 1, x = i => (2 + i * (w - 4) / (s.length - 1)).toFixed(1), y = v => (h - 3 - (v - lo) * (h - 6) / r).toFixed(1);
    return '<svg class="dk-spark" width="' + w + '" height="' + h + '"><polyline fill="none" stroke="#6b4a24" stroke-width="1.5" points="' + s.map((v, i) => x(i) + ',' + y(v)).join(' ') + '"/><circle cx="' + x(s.length - 1) + '" cy="' + y(s[s.length - 1]) + '" r="2.2" fill="#6b4a24"/></svg>';
  }
  function chart(g) {                 // one good's prices over the last turns, with the usual price, a guild's floor and a tasa drawn across
    const s = g.series || [], W = 380, H = 150, L = 44, R = 78, T = 10, B = 22;
    if (s.length < 2) return '<p class="dk-line dk-dim">Aún no han pasado bastantes vueltas para dibujar sus precios.</p>';
    const refs = [[g.usual, 'habitual', '#8a7a5c'], [g.floor, 'gremio', '#8a1f1f'], [g.cap, 'tasa', '#2f4f8a']].filter(r => r[0] != null);
    const all = s.concat(refs.map(r => r[0])), lo = Math.min(...all), hi = Math.max(...all), pad = (hi - lo || 1) * 0.08, a = lo - pad, b = hi + pad;
    const x = i => L + i * (W - L - R) / (s.length - 1), y = v => T + (b - v) * (H - T - B) / (b - a);
    return '<svg width="' + W + '" height="' + H + '" style="background:#fffaf0;border:1px solid #c9b48a;border-radius:6px"><line x1="' + L + '" y1="' + (H - B) + '" x2="' + (W - R) + '" y2="' + (H - B) + '" stroke="#c9b48a"/>' +
      [hi, lo].map(v => '<text x="' + (L - 6) + '" y="' + (y(v) + 4) + '" text-anchor="end" font-size="11" fill="#6b5a40">' + p2(v) + '</text>').join('') +
      refs.map(r => '<line x1="' + L + '" y1="' + y(r[0]) + '" x2="' + (W - R) + '" y2="' + y(r[0]) + '" stroke="' + r[2] + '" stroke-dasharray="4 3"/><text x="' + (W - R + 5) + '" y="' + (y(r[0]) + 4) + '" font-size="11" fill="' + r[2] + '">' + r[1] + '</text>').join('') +
      '<polyline fill="none" stroke="#6b4a24" stroke-width="2" points="' + s.map((v, i) => x(i).toFixed(1) + ',' + y(v).toFixed(1)).join(' ') + '"/>' +
      s.map((v, i) => '<circle cx="' + x(i).toFixed(1) + '" cy="' + y(v).toFixed(1) + '" r="' + (i === s.length - 1 ? 3.5 : 2.5) + '" fill="#6b4a24"><title>' + (i === s.length - 1 ? 'ahora' : 'hace ' + vueltas(s.length - 1 - i)) + ': ' + p2(v) + ' pesos</title></circle>').join('') +
      '<text x="' + L + '" y="' + (H - 6) + '" font-size="11" fill="#6b5a40">hace ' + vueltas(s.length - 1) + '</text><text x="' + (W - R) + '" y="' + (H - 6) + '" text-anchor="end" font-size="11" fill="#6b5a40">ahora · ' + p2(s[s.length - 1]) + '</text></svg>';
  }
  const pct = (a, b) => b ? Math.round(100 * (a - b) / b) : 0;
  const workOf = g => { const b = ((st.casa && st.casa.buildings) || []).find(x => x.standing && (x.standing.makes === g || x.standing.uses === g)); return b ? b.name : ''; };
  function mineCell(g) {              // the seat's own hand in a good
    if (g.role === 'makes') return g.ask == null ? 'lo haces' : 'vendes a ' + p2(g.ask) + (g.price != null && g.ask > g.price * 1.02 ? ' <span class="dk-no">✗ por encima de la plaza</span>' : ' <span class="dk-ok">✓</span>');
    if (g.role === 'uses') return g.buy_level ? 'tope ' + p2(g.buy_max) + (g.price != null && g.buy_max != null && g.buy_max < g.price ? ' <span class="dk-no">✗ tu tope no alcanza</span>' : ' <span class="dk-ok">✓</span>') : '<span class="dk-no">no tienes compra ordenada</span>';
    return '';
  }
  function plazaSheet() {
    const P = st.plaza || { goods: [] }, f = ui.pz || 'todos';
    const keep = { todos: () => true, mios: g => g.role, gente: g => g.wanted != null, falta: g => g.short > 0 }[f];
    const rows = P.goods.filter(keep).sort((a, b) => (b.role ? 1 : 0) - (a.role ? 1 : 0));
    const seg = [['todos', 'todos los géneros'], ['mios', 'los míos'], ['gente', 'lo que compra la gente'], ['falta', 'lo que faltó']].map(([k, n]) => '<button data-pz="' + k + '" class="' + (f === k ? 'on' : '') + '">' + n + '</button>').join('');
    const head = '<p class="dk-pzh"><span class="dk-seg">' + seg + '</span>Alcabala: ' + (P.tax != null ? dec(P.tax) + ' %' : '—') + ' · ' + (P.docked ? P.docked + (P.docked === 1 ? ' flota' : ' flotas') + ' en puerto' : 'ninguna flota en puerto') +
      ' · tasas: ' + (P.tasas.length ? P.tasas.map(t => esc(t.name) + ' a ' + p2(t.cap)).join(', ') : 'ninguna') + '</p>';
    const body = rows.map(g => { const d = g.usual && g.price != null ? pct(g.price, g.usual) : null, open = ui.good === g.good, top = g.sellers.slice(0, 3);
      let h = '<tr class="dk-pzr' + (g.role ? ' mine' : '') + (open ? ' open' : '') + '" data-good="' + esc(g.good) + '"><td>' + (g.role === 'makes' ? '<span class="dk-star" title="lo que haces">★</span> ' : g.role === 'uses' ? '<span class="dk-star" title="lo que gastas">◆</span> ' : '') + esc(cap(g.name)) + '</td>' +
        '<td class="n"><b>' + (g.price != null ? p2(g.price) : '—') + '</b></td><td class="n">' + (g.usual != null ? p2(g.usual) + (d ? ' <span class="' + (d > 0 ? 'dk-good' : 'dk-bad') + '">' + (d > 0 ? '▲' : '▼') + Math.abs(d) + ' %</span>' : '') : '—') + '</td>' +
        '<td>' + spark(g.series, 86, 22) + '</td><td class="n">' + (g.sold ? dec(g.sold) : '—') + '</td><td class="n x">' + (g.wanted != null ? dec(g.wanted) : '') + '</td><td class="n">' + (g.short == null ? '' : g.short > 0 ? '<span class="dk-no">' + dec(g.short) + '</span>' : '0') + '</td>' +
        '<td class="w x">' + (top.map(s => (s.me ? '<b>tú</b>' : esc(s.name)) + ' ' + dec(s.qty)).join(' · ') || '<span class="dk-dim">nadie vendió</span>') + (g.sellers.length > 3 ? ' · +' + (g.sellers.length - 3) : '') + '</td>' +
        '<td>' + ([g.floor != null ? 'gremio: no menos de ' + p2(g.floor) : '', g.cap != null ? 'tasa: no más de ' + p2(g.cap) : ''].filter(Boolean).join(' · ') || '') + '</td><td>' + mineCell(g) + '</td></tr>';
      if (open) { const wk = workOf(g.good);
        h += '<tr class="dk-pzd"><td colspan="10"><div class="dk-pzg"><div>' + chart(g) + '</div><div><h3>QUIÉN VENDIÓ ' + esc(g.name.toUpperCase()) + ' ESTA VUELTA</h3>' +
          (g.sellers.length ? '<table>' + g.sellers.map(s => '<tr><td>' + (s.me ? '<b>tu casa</b>' : esc(s.name)) + '</td><td class="n">' + dec(s.qty) + '</td><td>' + (s.house ? '<button class="dk-link" data-see="' + esc(s.name) + '">ver en el mapa</button> · <button class="dk-link" data-write="' + esc(s.name) + '">escribirle</button>' : '') + '</td></tr>').join('') + '</table>'
            : '<p class="dk-line dk-dim">Nadie vendió esta vuelta.</p>') + '<p class="dk-line dk-dim">En la plaza no se sabe quién compra.</p></div>' +
          '<div><h3>LAS CUENTAS ' + esc(deG(g.name).toUpperCase()) + '</h3>' + kv([['Precio en la plaza', g.price != null ? p2(g.price) + ' pesos' : '—'], g.paid != null ? ['Se pagó de media', p2(g.paid) + ' pesos'] : null, ['Precio habitual', g.usual != null ? p2(g.usual) + ' pesos' : '—'],
            ['Vendido esta vuelta', dec(g.sold)], g.wanted != null ? ['La gente', 'quiso ' + dec(g.wanted) + ' y compró ' + dec(g.got)] : ['La gente', 'no lo compra: lo gastan los negocios'],
            g.short ? ['Faltó', '<span class="dk-no">' + dec(g.short) + '</span> <small>lo que traigas, se vende</small>'] : null, g.floor != null ? ['Precio mínimo del gremio', p2(g.floor) + ' pesos'] : null,
            g.cap != null ? ['Tasa del Cabildo', p2(g.cap) + ' pesos' + (g.cap_until != null ? ', hasta la vuelta ' + g.cap_until : '')] : null, g.role ? ['Tu casa', mineCell(g)] : null]) +
          (wk ? '<p class="dk-line"><button class="dk-btn alt" data-tab="casa" data-to="' + esc(OBRA + wk) + '">Ir a tu ' + esc(wk) + '</button></p>' : '') + '</div></div></td></tr>'; }
      return h; }).join('');
    const loose = cardsAt('plaza');
    return head + (rows.length ? '<table class="dk-pz"><tr><th>género</th><th class="n">precio</th><th class="n">habitual</th><th>últimas vueltas</th><th class="n">vendido</th><th class="n x">la gente quiso</th><th class="n">le faltó</th><th class="x">quién vendió</th><th>gremio y tasa</th><th>tu casa</th></tr>' + body + '</table>' +
      '<p class="dk-line dk-dim">★ lo que haces · ◆ lo que gastas · pulsa un género para ver su gráfico y sus vendedores. «Le faltó» solo se sabe de lo que compra la gente; de lo que gastan los negocios no hay cuenta.</p>'
      : '<p class="dk-line dk-dim">Ningún género en esta lista.</p>') + (loose.length ? orders(loose) : '');
  }

  /* ------------------------------------------------------------ the short series, the debts, the Cabildo's switches (SEAT_STORY_PLAN, T5 and T6) */
  const ser = k => (((st.series || {}).house) || []).slice(-24).map(p => p[k]).filter(v => v != null);
  const wser = (n, k) => ((((st.series || {}).works) || {})[n] || []).slice(-24).map(p => p[k]).filter(v => v != null);
  const mini = s => { const h = spark(s, 64, 16, true); return h ? ' ' + h : ''; };
  function plazaFacts(c) {            // what the plaza says of the good a thin card is about
    const P = st.plaza, v = c.verb;
    if (!P) return [];
    if (v === 'PETITION' || v === 'RESOLVE') return P.tax != null && !c.facts.some(f => /alcabala/.test(f)) ? ['La alcabala está ahora al ' + dec(P.tax) + ' %.'] : [];
    if (!['GREMIO', 'JOIN', 'LEAVE', 'TASA', 'SMUGGLE', 'OVERCHARGE', 'FOUND'].includes(v)) return [];
    const g = P.goods.find(x => x.good === (c.makes || c.order.good)), out = [];
    if (!g) return [];
    if (g.price != null && v !== 'TASA') out.push('En la plaza, a ' + p2(g.price) + ' pesos' + (g.usual != null ? ' (precio habitual: ' + p2(g.usual) + ')' : '') + '.'); else if (g.usual != null) out.push('Precio habitual: ' + p2(g.usual) + ' pesos.');
    const who = g.sellers.filter(s => s.house || s.me).slice(0, 4).map(s => s.me ? 'tu casa' : s.name);
    if (who.length) out.push(who.length === 1 && who[0] === 'tu casa' ? 'Esta vuelta vendiste tú solo.' : 'Vendieron esta vuelta: ' + who.join(', ') + '.');
    if (g.short > 0) out.push('A la gente le faltaron ' + dec(g.short) + '.');
    return out;
  }
  function debtsSheet() {
    const d = st.debts || { owe: [], owed: [] };
    const due = x => x.kind === 'censo' ? 'sin plazo' + (x.behind ? ' · <span class="dk-no">' + x.behind + (x.behind === 1 ? ' vuelta' : ' vueltas') + ' sin pagar (' + p2(x.arrears) + ')</span>' : '') :
      x.due == null ? '—' : 'vuelta ' + x.due + (x.left < 0 ? ' · <span class="dk-no">vencida hace ' + vueltas(-x.left) + '</span>' : (x.left === 0 ? ' · vence esta vuelta' : (x.left === 1 ? ' · queda ' : ' · quedan ') + vueltas(x.left)));
    const tab = (rows, who, none) => rows.length ? '<table><tr><th>' + who + '</th><th>pesos</th><th>réditos</th><th>vence</th></tr>' + rows.map(x => '<tr><td>' + esc(x.to || x.from || '—') + (x.kind === 'censo' ? ' <span class="dk-dim">· censo sobre tu ' + esc(x.on) + '</span>' : '') +
      '</td><td>' + fmt(x.balance) + '</td><td>' + (x.each != null ? dec(x.each) + (x.each === 1 ? ' peso' : ' pesos') + ' por vuelta' : x.rate != null ? 'el ' + dec(x.rate) + ' % de lo prestado, cada vuelta' : 'cada vuelta') + '</td><td>' + due(x) + '</td></tr>').join('') + '</table>' : '<p class="dk-line dk-dim">' + none + '</p>';
    return two('<h3>LO QUE DEBES</h3>' + tab(d.owe, 'a quién', 'Tu casa no debe nada.') + '<h3>LO QUE TE DEBEN</h3>' + tab(d.owed, 'quién', 'Nadie te debe nada.') +
      '<p class="dk-line dk-dim">Los préstamos entre casas se piden y se ofrecen en la página de cada casa: <button class="dk-link" data-tab="persona" data-to="relaciones">PERSONA · Relaciones</button>.</p>',
      orders(cardsAt('casa', 'dinero'), 'Ni censos que tomar ni deudas que pagar esta vuelta.'));
  }
  function cabMandos(list) {          // standing for the Cabildo and a motion's vote are switches; they pick the same cards
    const sw = list.filter(c => c.verb === 'STAND' || c.verb === 'WITHDRAW'), votes = list.filter(c => c.verb === 'AYE' || c.verb === 'NAY'), rest = list.filter(c => !sw.includes(c) && !votes.includes(c));
    if (!sw.length && !votes.length) return orders(list);
    const seg = (a, b) => '<span class="dk-seg" style="margin:0">' + a + b + '</span>', warn = capWarn; capWarn = false;
    const rows = sw.map(c => { const on = picked.has(c.id), now = c.verb === 'WITHDRAW', want = now !== on;
      return '<div class="dk-m"><span class="dk-m-l">Candidatura</span><div class="dk-m-c">' + seg('<button data-msw="' + esc(c.id) + '" data-want="1" class="' + (want ? 'on' : '') + '">Presentarse</button>', '<button data-msw="' + esc(c.id) + '" data-want="0" class="' + (want ? '' : 'on') + '">No presentarse</button>') +
        '</div><div class="dk-m-r">' + (on ? '<b class="dk-chg">' + (now ? 'Te retiras' : 'Te presentas') + '</b>' : '<b>' + (now ? 'Te presentas' : 'No te presentas') + '</b> <small>(sin cambios)</small>') + '</div><div class="dk-m-n">' + esc(c.what) + (c.facts.length ? ' ' + c.facts.map(esc).join(' ') : '') + '</div></div>'; })
      .concat(votes.map(c => { const on = picked.has(c.id), cur = (edits[c.id] || {}).house || c.choose.value;
        return '<div class="dk-m"><span class="dk-m-l">' + esc(c.title) + '</span><div class="dk-m-c">' + seg('<button data-mvote="AYE" data-id="' + esc(c.id) + '" class="' + (on && cur === 'AYE' ? 'on' : '') + '">A favor</button>', '<button data-mvote="NAY" data-id="' + esc(c.id) + '" class="' + (on && cur === 'NAY' ? 'on' : '') + '">En contra</button>') +
          '</div><div class="dk-m-r">' + (on ? '<b class="dk-chg">votas ' + (cur === 'AYE' ? 'a favor' : 'en contra') + '</b>' : '<b>sin voto</b>') + '</div><div class="dk-m-n">' + esc(c.what) + '</div></div>'; }));
    return '<h3>TU CASA EN EL CABILDO</h3><div class="dk-mandos">' + rows.join('') + '<div class="dk-m-f' + (warn ? ' bad' : '') + '">' + (warn ? 'Solo ' + st.max_orders + ' órdenes por vuelta: quita una para elegir otra.' : picked.size + ' de ' + st.max_orders + ' órdenes · en verde, lo que cambias') + '</div></div>' +
      (rest.length ? '<div class="dk-ords dk-rest">' + rest.map(cardHtml).join('') + '</div>' : '');
  }
  /* ------------------------------------------------------------ Relaciones: one page for each house (Daniel, 2026-12-23) */
  // Everything the seat knows of a house and everything it can do to it, in one place: the letters that wait, what has
  // passed between the two, and each act open this turn.  An act is the same card or the same letter as elsewhere.
  const GOV = 'El Gobernador';
  function relOf(name) {
    const d = st.debts || { owe: [], owed: [] }, r = lastRep();
    return { name, gov: name === GOV, h: st.houses.find(x => x.name === name) || null, rec: (st.record || []).find(x => x.other === name) || null,
      owe: d.owe.filter(x => x.to === name), owed: d.owed.filter(x => x.from === name), guild: (st.gremios || []).filter(g => g.mine && g.members.includes(name)),
      wait: st.letters.filter(l => l.from === name), wrote: st.news.filter(n => n.from === name),
      sells: ((st.plaza || {}).goods || []).flatMap(g => g.sellers.filter(s => s.name === name).map(s => ({ name: g.name, good: g.good, qty: s.qty }))),
      sent: r ? r.letters.filter(l => l.to === name) : [] };
  }
  function openRel(name, write) { ui.tab = 'persona'; ui.mode = ''; ui.sub.persona = 'relaciones'; ui.rel = name; ui.rv = {}; ui.relMsg = ''; show(true); render();
    const row = sheet.querySelector('.dk-rr.on'); if (row) row.scrollIntoView({ block: 'nearest' });
    if (write) { const v = sheet.querySelector('[data-rv="say"]'); if (v) v.focus(); } }
  function relSheet() {
    const all = [relOf(GOV)].concat(st.houses.filter(h => !h.me).map(h => relOf(h.name))), f = ui.rf || 'todas';
    const keep = { todas: () => true, cartas: x => x.wrote.length || x.wait.length, trato: x => x.rec || x.wrote.length || x.wait.length, rivales: x => x.h && x.h.rival, gremio: x => x.guild.length,
      boda: x => (x.rec && x.rec.kin) || (x.h && x.h.to_marry.length), deuda: x => x.owe.length || x.owed.length }[f];
    const w8 = x => (x.wait.length ? 0 : x.gov ? 1 : x.wrote.length ? 2 : x.rec ? 3 : 4);
    const list = all.filter(keep).sort((a, b) => w8(a) - w8(b) || ((a.h || {}).rank || 0) - ((b.h || {}).rank || 0));
    if (!list.find(x => x.name === ui.rel)) ui.rel = (list[0] || {}).name || '';
    const cur = list.find(x => x.name === ui.rel);
    const bdg = x => (x.wait.length ? '<span class="dk-bdg r">✉ ' + x.wait.length + '</span>' : '') + (x.h && x.h.rival ? '<span class="dk-bdg r">rival</span>' : '') + (x.rec && x.rec.kin ? '<span class="dk-bdg g">pariente</span>' : '') +
      (x.guild.length ? '<span class="dk-bdg b">gremio</span>' : '') + (x.owed.length ? '<span class="dk-bdg g">te debe</span>' : '') + (x.owe.length ? '<span class="dk-bdg r">le debes</span>' : '') + (!x.wait.length && x.wrote.length ? '<span class="dk-bdg">te escribió</span>' : '') +
      (x.h && x.h.lean && x.h.lean.tone && Math.abs(x.h.lean.score) >= 2 ? '<span class="dk-bdg ' + (x.h.lean.tone === 'good' ? 'g' : 'r') + '" title="cómo te mira: ' + esc(x.h.lean.word) + '">' + (x.h.lean.tone === 'good' ? '▲' : '▼') + ' ' + dec(Math.abs(x.h.lean.score)) + '</span>' : '');
    const waits = [...new Set(st.letters.map(l => l.from))];
    const seg = [['todas', 'todas'], ['cartas', 'te escribieron'], ['trato', 'con trato'], ['rivales', 'rivales'], ['gremio', 'tu gremio'], ['boda', 'bodas y parientes'], ['deuda', 'deudas']].map(([k, n]) => '<button data-rf="' + k + '" class="' + (f === k ? 'on' : '') + '">' + n + '</button>').join('');
    const rows = list.map(x => '<div class="dk-rr' + (x.name === ui.rel ? ' on' : '') + '" data-rel="' + esc(x.name) + '"><i>' + (x.gov ? '♛' : x.h.rank + '.º') + '</i><span>' + esc(x.name) + bdg(x) + '</span><i></i>' +
      '<small>' + (x.gov ? 'el palacio' : esc(x.h.head) + ' · ' + esc(x.h.makes.map(gname).join(', ') || 'comercia, no hace género')) + '</small></div>').join('');
    return (waits.length ? '<div class="dk-strip"><span class="h">✉ ESPERAN TU RESPUESTA</span>' + waits.map(w => '<button class="dk-link" data-write="' + esc(w) + '">' + esc(w) + '</button>').join('') + '</div>' : '') +
      '<p class="dk-pzh"><span class="dk-seg">' + seg + '</span>' + list.length + (list.length === 1 ? ' casa' : ' casas') + '. Elige una para escribirle, regalarle o tratar con ella.</p>' +
      '<div class="dk-rel"><div class="dk-rl">' + (rows || '<p class="dk-line dk-dim" style="padding:8px">Ninguna casa en esta lista.</p>') + '</div><div>' + (cur ? relPage(cur) : '') + '</div></div>';
  }
  function relPage(x) {
    const h = x.h, n = x.name, P = PL(), works = !x.gov && P ? P.of(n).filter(w => w.n >= 0) : [];
    const L = h && h.lean, sgd = v => (v > 0 ? '+' : v < 0 ? '−' : '') + dec(Math.abs(v)), seat = halls.cabildo ? (halls.cabildo.seats || []).find(q => q.house === n) : null;
    const gs = (st.gremios || []).filter(g => g.members.includes(n)), FAMA = { limpio: 'sangre limpia', 'se murmura': 'se murmura de su sangre', nuevo: 'tenida por cristiana nueva' };
    const looks = !L ? null : ['Cómo te mira', '<span class="' + (L.tone === 'good' ? 'dk-good' : L.tone === 'bad' ? 'dk-bad' : '') + '">' + esc(L.word) + '</span> <small>' + (L.parts.length ? sgd(L.score) + ' · ' + L.parts.map(p => esc(p.text) + ' ' + sgd(p.n)).join(' · ') : 'nada pesa todavía entre las dos casas') + '</small>'];
    const head = '<div class="dk-rh"><b>' + esc(n) + '</b>' + (x.gov ? '<span>gobierna la ciudad por el Rey</span>' : '<span>' + h.rank + '.º en caudal · ' + esc(h.head) + ', ' + h.age + ' años · ' + esc(h.temper) + '</span>') +
      (x.gov ? '<button class="dk-link" data-hall="gobernador">entrar en el palacio</button>' : '<button class="dk-link" data-see="' + esc(n) + '">ver en el mapa</button>') + '</div>' +
      (x.gov ? (st.favour != null ? kv([['Favor del Gobernador', dec(st.favour) + ' <small>Lo ganan los regalos y se pierde con el tiempo. Cuenta en el libro de Mando.</small>']]) : '') : kv([looks, h.character ? ['Carácter', h.character.traits.map((t, i) => esc(t) + ((h.character.trait_notes || [])[i] ? ' <small>(' + esc(h.character.trait_notes[i]) + ')</small>' : '')).join(', ')] : null,
        h.character ? ['Quiere', esc(h.character.want_text)] : null, ['Hace', esc(h.makes.map(gname).join(', ')) || '—'],
        seat ? ['En el Cabildo', esc(seat.office)] : null, gs.length ? ['Gremios', gs.map(g => esc(g.name) + ' (precio mínimo: ' + p2(g.floor) + ')').join(', ')] : null,
        h.fama ? ['Nación y fama', (h.nacion ? esc(h.nacion) + ' · ' : '') + esc(FAMA[h.fama] || h.fama)] : null,
        x.sells.length ? ['Vendió esta vuelta', x.sells.map(s => dec(s.qty) + ' de <button class="dk-link" data-plaza="' + esc(s.good) + '">' + esc(s.name) + '</button>').join(', ')] : null,
        ['En edad de casar', h.to_marry.map(c => esc(c.name) + ' (' + (c.sex === 'm' ? 'hijo' : 'hija') + ', ' + c.age + ')').join(', ') || 'nadie'],
        works.length ? ['Sus negocios', works.map(w => '<button class="dk-link" data-see="' + esc(n) + '" data-work="' + esc(w.name) + '">' + esc(w.name) + '</button>').join(', ')] : null]) +
        (L ? '<p class="dk-line dk-dim" style="font-size:12px">«Cómo te mira» decide su voto en el Cabildo. La mejoran los regalos, las ventas entre las dos casas, las ofertas suyas que aceptes, tus votos por ella y el parentesco; la empeoran una deuda sin pagar, una reclamación ante el Gobernador y romper el precio del gremio. Las palabras de una carta no la cambian.</p>' : ''));
    // what has passed between the two
    const rec = x.rec, them = x.gov ? 'él' : 'ella';
    let mid = x.wait.map(l => '<div class="dk-card" style="margin-bottom:6px"><b>✉ Espera tu respuesta</b><div class="dk-line">' + esc(l.terms) + '</div>' + (l.words ? '<div class="dk-line"><i>«' + esc(l.words) + '»</i></div>' : '') +
      '<button class="dk-btn alt' + (answers[l.id] === 'accept' ? ' on' : '') + '" data-ans="accept" data-id="' + esc(l.id) + '">Aceptar</button><button class="dk-btn alt bad' + (answers[l.id] === 'reject' ? ' on' : '') + '" data-ans="reject" data-id="' + esc(l.id) + '">Rechazar</button></div>').join('');
    const gift = w => w.gift ? ' y envía ' + one(w.gift, 'pesos') + ' de regalo' : '';       // the gift is news of the letter, not the house's own words
    mid += x.wrote.map(w => '<p class="dk-line">✉ ' + (w.outcome ? esc(w.outcome) : w.words ? 'Te escribe' + gift(w) + ': <i>«' + esc(w.words) + '»</i>' : 'Te envía ' + one(w.gift, 'pesos') + ' de regalo.') + '</p>').join('');
    mid += x.sent.map(l => '<p class="dk-line dk-dim">' + mark(l) + (l.kind === 'SPY' ? 'La vuelta pasada mandaste averiguar sus cuentas.' : 'Enviada la vuelta pasada. ' + esc(l.words) + '.') + (l.ok ? '' : ' Rechazada. ' + esc(l.message)) + '</p>').join('');
    const inq = st.inquiries || { learned: [], watched: [] };   // what a letter of inquiry found, with the turn it was true (the engine keeps it: intel.learned)
    mid += inq.learned.filter(q => q.about === n).map(q => '<p class="dk-line"><b>Lo que averiguaste en la vuelta ' + esc(q.turn) + ':</b> ' + esc(q.said) + '</p>').join('');
    mid += inq.watched.filter(q => q.by === n).map(q => '<p class="dk-line dk-no">En la vuelta ' + esc(q.turn) + ' se supo que esta casa mandó averiguar tus cuentas.</p>').join('');
    const grows = d => d.each != null ? '; crece ' + one(dec(d.each), 'pesos') + ' cada vuelta' : d.rate != null ? '; crece cada vuelta un ' + dec(d.rate) + ' % de lo prestado' : '';
    mid += x.owe.map(d => '<p class="dk-line"><span class="dk-no">Le debes ' + fmt(d.balance) + ' pesos</span>' + grows(d) + (d.due != null ? '; vence en la vuelta ' + d.due : '') + '.</p>').join('') +
      x.owed.map(d => '<p class="dk-line"><span class="dk-ok">Te debe ' + fmt(d.balance) + ' pesos</span>' + grows(d) + (d.due != null ? '; vence en la vuelta ' + d.due : '') + '.</p>').join('');
    mid += x.guild.map(g => '<p class="dk-line">Las dos casas están en el gremio ' + esc(deG(g.name)) + ' (precio mínimo: ' + p2(g.floor) + ' pesos).</p>').join('');
    if (rec) { const tags = [rec.kin ? 'parientes por matrimonio' : '', rec.deals ? rec.deals + (rec.deals === 1 ? ' venta' : ' ventas') + ' entre las dos casas' : '', rec.guild_turns ? vueltas(rec.guild_turns) + ' juntas en un gremio' : ''].filter(Boolean);
      mid += (tags.length ? '<p class="dk-line">' + esc(tags.join(' · ')) + '</p>' : '') +
        (rec.rows.length ? '<table><tr><th></th><th>tú</th><th>' + them + '</th></tr>' + rec.rows.map(r => '<tr><td>' + esc(r.what) + '</td><td>' + r.mine + '</td><td>' + r.theirs + '</td></tr>').join('') + '</table>' : '') +
        rec.last.map(e => '<p class="dk-line dk-dim">vuelta ' + esc(e.turn) + ' · ' + (e.said ? esc(e.said) : (e.mine ? 'tu casa' : esc(n)) + ' ' + esc(plain(e.text))) + '</p>').join(''); }
    if (!mid) mid = '<p class="dk-line dk-dim">Todavía no hay nada entre tu casa y ' + (x.gov ? 'el Gobernador' : 'esta') + '. Empieza con una carta' + (x.gov ? ' o un regalo.' : ', un regalo o un trato.') + '</p>';
    return '<div class="dk-rg"><div>' + head + '<h3>ENTRE LAS DOS CASAS</h3>' + mid + '</div><div><h3>QUÉ PUEDES HACER</h3>' +
      (ui.relMsg ? '<p class="dk-line dk-no">' + esc(ui.relMsg) + '</p>' : '') + '<div class="dk-acts">' + relActs(x) + '</div><p class="dk-line dk-dim" style="font-size:12px">Llevas ' + picked.size + ' de ' + st.max_orders + (st.max_orders === 1 ? ' orden' : ' órdenes') + ' y ' + lettersOut().length + ' de ' + st.max_letters + (st.max_letters === 1 ? ' carta' : ' cartas') +
      ' esta vuelta. Cada orden gasta una de tus órdenes; cada carta, una de tus cartas.</p></div></div>';
  }
  function relActs(x) {
    const n = x.name, h = x.h, rv = ui.rv || {}, out = [];
    // an act in one line; what it does is its hint (title), and only why it cannot be done, or its risk, is written under it
    const act = (on, off, title, kind, ctl, note, warn) => out.push('<div class="dk-act' + (on ? ' on' : '') + (off ? ' off' : '') + '"><span><b>' + title + '</b><span class="dk-kind">' + kind + '</span></span><span>' + (off ? '<small style="grid-column:auto">' + esc(off) + '</small>' : ctl[0] || '') + '</span><span>' + (off ? '' : ctl[1] || '') + '</span>' +
      (!off && (note || warn) ? '<small>' + [note, warn].filter(Boolean).join(' ') + '</small>' : '') + '</div>');
    const letter = (kind, title, ph, dflt, note, off) => { const i = written.findIndex(w => { const p = letterParts(w); return p && p.to === n && p.kind === kind; });
      if (i >= 0) return act(true, '', title, 'carta', ['<span class="dk-chg">' + esc(letterWords(written[i])) + '</span>', '<button class="dk-btn alt" data-del="' + i + '">Quitar</button>'], '');
      const num = KIND[kind][1], v = rv[kind] != null ? rv[kind] : dflt;
      act(false, off, title, 'carta', [kind === 'spy' ? '' : '<input ' + (num ? 'type="number" min="0" step="1"' : 'type="text" maxlength="300"') + ' data-rv="' + kind + '" placeholder="' + esc(ph) + '" value="' + esc(v == null ? '' : v) + '">' + (num ? ' pesos' : ''),
        '<button class="dk-btn" data-ract="' + kind + '">' + (kind === 'say' ? 'Escribir' : kind === 'spy' ? 'Averiguar' : 'Proponer') + '</button>'], note); };
    const order = (c, title, note, off) => { const e = edits[c.id] || {}, to = c.choose ? (e.house != null ? e.house : c.choose.value) : c.order.house, on = picked.has(c.id) && (!c.choose || to === n), f = c.field;
      const other = picked.has(c.id) && c.choose && to !== n ? 'Esta vuelta ya va a ' + esc(to) + ': si lo eliges aquí, pasa a ' + esc(n) + '.' : '';
      const v = on && e.num != null ? e.num : rv[c.id] != null ? rv[c.id] : f ? f.value : '';
      act(on, off, title, 'orden', [f ? esc(f.before) + ' <input type="number" data-rv="' + esc(c.id) + '"' + (f.min != null ? ' min="' + f.min + '"' : '') + (f.max != null ? ' max="' + f.max + '"' : '') + ' step="' + (f.step || 1) + '" value="' + esc(v) + '"' + (on ? ' class="dk-chg"' : '') + '> ' + esc(f.after) : '',
        '<button class="dk-btn' + (on ? ' on' : '') + '" data-rord="' + esc(c.id) + '">' + (on ? '✓ elegida' : 'Elegir') + '</button>'], [note].concat(c.facts.map(esc)).filter(Boolean).join(' '), [other, c.risk.map(r => '<span class="dk-no">⚠ ' + esc(r) + '</span>').join(' ')].filter(Boolean).join(' ')); };
    const has = (v, test) => st.cards.find(c => c.verb === v && (test ? test(c) : true)), opt = c => c.choose && c.choose.options.some(o => o.value === n);
    letter('say', 'Escribirle', 'lo que le dices', '', 'No obliga a nada; cada casa contesta según su carácter.');
    const gift = has('GIFT', opt); if (gift) order(gift, 'Hacerle un regalo', x.gov ? 'Gana su favor.' : 'Mejora cómo te mira.');
    if (x.gov) { out.push('<p class="dk-line dk-dim">La alcabala se le pide en <button class="dk-link" data-tab="cabildo" data-to="gobernador">CABILDO · El Gobernador</button>.</p>'); return out.join(''); }
    for (const c of st.cards.filter(c => ['REPAY', 'DEMAND', 'FORGIVE'].includes(c.verb) && c.order.house === n)) order(c, esc(c.title), esc(c.what));
    const loanNote = 'Réditos del ' + LOAN.rate + ' % de lo prestado cada vuelta, a devolver en ' + LOAN.turns + ' vueltas: 200 pesos cuestan ' + dec(200 * LOAN.rate / 100) + ' pesos por vuelta y unos ' + fmt(200 * (1 + LOAN.rate / 100 * LOAN.turns)) + ' pesos en total.';
    letter('borrow', 'Pedirle un préstamo', 'pesos', 200, loanNote + ' Lo acepta o no según su caja y lo que haya entre las dos casas.');
    letter('loan', 'Ofrecerle un préstamo', 'pesos', 200, loanNote + ' Si no paga, se reclama ante el Gobernador.');
    const same = st.good && h.makes.includes(st.good), pz = same ? (((st.plaza || {}).goods || []).find(g => g.good === st.good) || {}).price : null;
    letter('gremio', 'Ofrecerle un gremio ' + esc(deG(gname(st.good))), 'precio mínimo', pz != null ? Math.round(pz) : '', 'Ninguna de las dos casas vende por debajo de ese precio.', same ? '' : n + ' no hace ' + gname(st.good) + ': un gremio se ofrece a quien hace lo mismo.');
    letter('marry', 'Pedir la mano de su hija para tu hijo', 'dote que pides', 300, 'Una boda emparenta a las dos casas: cuenta en la honra y en los votos.', matchNo('marry', n));
    letter('marrytheirs', 'Ofrecer la mano de tu hija a su hijo', 'dote que ofreces', 300, 'La dote sale de tu caja el día de la boda.', matchNo('marrytheirs', n));
    letter('spy', 'Averiguar sus cuentas', '', '', 'Cuesta ' + fmt(st.spy_cost || 40) + ' pesos. La vuelta que viene verás en esta página su caja, lo que guarda y a cuánto vende, tal como están hoy. Puede enterarse de quién preguntó. Una averiguación por vuelta.');
    const vote = has('VOTE', opt); if (vote) order(Object.assign({}, vote, { facts: [] }), 'Darle tu voto para regidor', 'Tu voto en la elección del Cabildo.');   // "Te presentas..." is for your own candidacy's sheet
    const nom = has('NOMINATE', opt); if (nom) order(nom, 'Proponer licencia para su casa', esc(nom.what));
    const ins = has('INSPECT', opt); if (ins) order(ins, 'Inspeccionarla', esc(ins.what));
    const den = has('DENOUNCE', opt); if (den) order(den, 'Denunciarla', esc(den.what));
    return out.join('');
  }
  const you = n => n === st.house ? 'tu casa' : esc(n);          // the seat's own house in a list of houses (SEAT_WORDS, rule 1)
  const kv = rows => '<div class="dk-facts-box"><div class="dk-kv">' + rows.filter(Boolean).map(r => '<span>' + esc(r[0]) + '</span><b>' + r[1] + '</b>').join('') + '</div></div>';
  const two = (left, right) => '<div class="dk-two">' + '<div>' + left + '</div><div>' + right + '</div></div>';
  const lines = (l, none) => (l || []).length ? l.map(x => '<p class="dk-line">' + esc(String(x).trim()) + '</p>').join('') : '<p class="dk-line dk-dim">' + esc(none) + '</p>';

  const HELP = { caudal: 'Lo que vale tu casa: la caja y, a mitad de precio, lo que hay en almacén.', mando: 'Sube con los oficios del Cabildo, las mociones y el favor del Gobernador.',
                 honra: 'Sube con las bodas, respetar el precio del gremio, los regalos y las deudas pagadas.', sombra: 'Sube con el contrabando, las averiguaciones, las denuncias y los regalos al Gobernador.' };
  function ledgerStrip() {
    return '<div class="dk-led">' + (st.ledgers || []).map(r => '<div class="' + (r.rank === 1 && r.leader ? 'first' : '') + '"><b>' +
      esc(r.name.toUpperCase()) + '</b><span class="v">' + fmt(r.value) + '</span> <span class="dk-dim">' + (r.key === 'caudal' ? 'pesos' : Math.round(r.value) === 1 ? 'punto' : 'puntos') + (r.rank ? ' · ' + r.rank + '.º de ' + r.of + ' casas' : '') + '</span>' +
      '<small>' + (r.hidden ? 'el puesto se sabrá al final del acto' : !r.leader ? 'nadie ha escrito aún en este libro' : r.rank === 1 ? 'tu casa va primera' : 'va primera ' + esc(r.leader) + ', con ' + fmt(r.leader_value)) + '</small><small>' + esc(HELP[r.key]) + '</small></div>').join('') + '</div>';
  }
  function projSheet() {              // the books' projection, as a table: each move the house could make, played forward
    const p = st.projection;                                      // a change with its sign, the minus sign and not a hyphen (sg)
    if (!p || !p.rows.length) return '<h3>LO QUE PREVÉN TUS CUENTAS</h3><p class="dk-line dk-dim">Tus cuentas no prevén nada esta vuelta: la casa no tiene negocio que haga género para vender.</p>';
    const base = p.rows.find(r => r.cash != null);
    return '<h3>LO QUE PREVÉN TUS CUENTAS' + (p.horizon ? ' PARA LAS PRÓXIMAS ' + p.horizon + ' VUELTAS' : '') + '</h3><table class="dk-proj"><tr><th>si decides</th><th>harás</th><th>venderás</th><th>cobrarás</th><th>la caja sube o baja</th><th>frente a no cambiar nada</th><th>sin vender</th><th>brazos</th></tr>' +
      p.rows.map(r => '<tr class="' + (r.answer ? 'ans' : '') + (r === base ? ' me' : '') + '"><td>' + esc(r.move) + '</td>' + (r.cash == null ? '<td colspan="7" class="no">No se puede.' + (r.no ? ' ' + esc(r.no) : '') + '</td>' :
        '<td>' + fmt(r.made) + '</td><td>' + fmt(r.sold) + '</td><td>' + fmt(r.takings) + '</td><td>' + sg(r.cash) + '</td><td class="' + (base && r !== base ? (r.cash > base.cash ? 'up' : r.cash < base.cash ? 'down' : '') : '') + '">' + (!base || r === base ? '—' : r.cash === base.cash ? 'igual' : sg(r.cash - base.cash)) + '</td><td>' + fmt(r.unsold) + '</td><td>' + esc(r.hands) +
        (r.note ? ' <span class="dk-dim">(' + esc(r.note) + ')</span>' : '') + '</td>') + '</tr>' +
        (r.followed ? '<tr class="ans"><td colspan="8" class="no" style="padding-left:22px">hasta ahora lo han hecho ' + r.followed[0] + ' de ' + r.followed[1] + (r.followed[1] === 1 ? ' vez' : ' veces') + '</td></tr>' : '')).join('') + '</table>' +
      '<p class="dk-line dk-dim">Cada fila supone que las demás casas no cambian nada; las de precio se cuentan otra vez suponiendo que tus rivales te siguen. Es una cuenta, no una promesa.</p>';
  }
  const vueltas = n => n + (Number(n) === 1 ? ' vuelta' : ' vueltas');
  function obraLine(r) {              // an open repair: how long, since when, and what it still waits for
    const wait = (r.needs || []).filter(x => x.qty > 0), kind = r.kind === 'rebuild' ? 'reconstrucción' : 'reparación';
    return cap(kind) + (r.started != null ? ', abierta en la vuelta ' + r.started : '') + '. ' + (r.turns_left ? (r.turns_left === 1 ? 'Le queda ' : 'Le quedan ') + vueltas(r.turns_left) + ' de trabajo.' : 'El trabajo está hecho.') +
      (wait.length ? '<br><span class="dk-no">Espera ' + wait.map(x => dec(x.qty) + ' de ' + esc(x.name)).join(', ') + '.</span><br><small>' + wait.map(x => cap(esc(x.name)) + ': ' + (x.sold ? 'esta vuelta se vendieron ' + dec(x.sold) + ' en la ciudad' : 'nadie vendió esta vuelta') +
        (x.price != null ? ', a ' + p2(x.price) + ' pesos' : '') + '.').join(' ') + ' Tu casa compra estos materiales sola en cuanto alguien los vende; se reparten entre todas las obras de la ciudad.</small><br>' +
        wait.map(x => '<button class="dk-link" data-plaza="' + esc(x.good) + '">' + esc(x.name) + ' en la plaza</button>').join(' · ') : '');
  }
  const COND = { sound: 'en buen estado', damaged: 'dañado', razed: 'en ruinas' }, MAT = { thatch: 'paja', timber: 'madera', stone: 'piedra', cut_timber: 'madera aserrada' };

  const SHEET = {
    persona: {
      familia() { const f = st.family, me = st.houses.find(h => h.me) || {};
        if (!f) return '<h3>LA FAMILIA</h3><p class="dk-line dk-dim">En esta partida no hay libro de familias.</p>';
        const age = c => c.age >= (c.sex === 'm' ? 18 : 15) ? 'en edad de casar' : 'menor de edad';
        const kids = f.children.length ? '<table><tr><th>nombre</th><th>hijo o hija</th><th>edad</th><th>estado</th></tr>' + f.children.map(c => '<tr><td>' + esc(c.name) + '</td><td>' + (c.sex === 'm' ? 'hijo' : 'hija') +
          '</td><td>' + esc(c.age) + '</td><td>' + (c.married ? (c.sex === 'm' ? 'casado' : 'casada') : age(c)) + '</td></tr>').join('') + '</table>' : '<p class="dk-line dk-dim">Sin hijos en casa.</p>';
        const b = f.blood, FAMA = { limpio: 'sangre limpia', 'se murmura': 'se murmura de su sangre', nuevo: 'tenida por cristiana nueva' },
          PROB = { pending: 'en curso', proved: 'hecha y en el archivo', failed: 'fallida', exposed: 'comprada y descubierta' };
        const blood = !b ? '<p class="dk-line dk-dim">Nada escrito de la sangre de la casa.</p>' : kv([['Nación', esc(b.nacion)], ['Fama', esc(FAMA[b.fama] || b.fama)],
          ['Linaje verdadero (solo lo sabe tu casa)', b.linaje === 'nuevo' ? 'cristiano nuevo' : 'cristiano viejo'], b.secreto ? ['En secreto', 'la casa guarda la ley de Moisés'] : null,
          ['Probanza de limpieza', b.probanza ? esc(PROB[b.probanza.status] || b.probanza.status) + (b.probanza.status === 'pending' && b.probanza.due != null ? ' · se falla en la vuelta ' + esc(b.probanza.due) : '') +
            (b.forged && b.probanza.status === 'proved' ? ' · con testigos comprados' : '') : 'no hecha'],
          b.kin.length ? ['Tus parientes, como los ve la ciudad', b.kin.map(k => esc(k.name) + ' (' + esc(k.nacion) + ', ' + esc(FAMA[k.fama] || k.fama) + ')').join('; ')] : null]) +
          '<p class="dk-line dk-dim">Una casa de la que se murmura paga dotes más caras y gana menos votos. Una probanza cuesta ' + fmt(b.cost) + ' pesos y se falla en ' + b.turns + ' vueltas; con ' + fmt(b.bribe_min) +
          ' pesos o más a los testigos sale limpia, y puede descubrirse.</p>' + (cardsAt('persona', 'familia').length ? '<div class="dk-ords">' + cardsAt('persona', 'familia').map(cardHtml).join('') + '</div>' : '');
        return two('<h3>LA CABEZA DE LA CASA</h3>' + kv([['Cabeza de la casa', f.steward ? 'un mayordomo, hasta que el heredero tenga edad' : esc(f.title || f.head.name)], f.steward ? null : ['Edad', esc(f.head.age)],
            ['Tipo de casa', esc(f.head.kind || f.head.temper || me.temper || '—')], ['Esposa', f.spouse ? 'doña ' + esc(f.spouse.name) + ', ' + esc(f.spouse.age) + ' años' : 'viudo'],
            f.successions ? ['Sucesiones', f.successions] : null, ['Año', f.year + '.º de esta crónica (' + f.turns_per_year + ' vueltas hacen un año)']]) +
          '<h3>SANGRE Y NOMBRE</h3>' + blood,
          '<h3>LOS HIJOS</h3>' + kids + '<p class="dk-line dk-dim">Un hijo puede casar desde los 18 años y una hija desde los 15. Las bodas se piden por carta, en la página de la otra casa.</p>' +
          (f.married_out.length ? '<h3>HIJAS CASADAS FUERA</h3>' + f.married_out.map(x => '<p class="dk-line">' + esc(x.name) + ', en <button class="dk-link" data-see="' + esc(x.into) + '">' + esc(x.into) + '</button></p>').join('') : '') +
          '<h3>PARIENTES POR MATRIMONIO</h3>' + (f.kin.length ? f.kin.map(k => '<p class="dk-line"><button class="dk-link" data-see="' + esc(k) + '">' + esc(k) + '</button></p>').join('') : '<p class="dk-line dk-dim">Ninguno todavía.</p>')); },
      relaciones() { return relSheet(); },
      libros() { return '<h3>LOS CUATRO LIBROS</h3>' + ledgerStrip(); },
    },
    casa: {
      resumen() { const c = st.casa || {}, bs = c.buildings || [];
        return two('<h3>TU CASA</h3>' + kv([['Caja', fmt(st.gold) + ' pesos' + mini(ser('gold'))], ['Cobrado esta vuelta', fmt(c.income) + ' pesos' + mini(ser('income'))], ['Pagado esta vuelta', fmt(c.costs) + ' pesos' + mini(ser('costs'))],
          ['Deudas', c.loans ? '<button class="dk-link" data-sub="dinero">' + c.loans + (c.loans === 1 ? ' deuda' : ' deudas') + '</button>' : 'ninguna'], ['Brazos', fmt(c.workers) + mini(ser('hands'))], ['En almacén', esc(goods(c.goods))],
          (c.stored || []).length ? ['En bodegas ajenas', esc(goods(c.stored))] : null, ['Vendido esta vuelta', esc(goods(c.sold))]]) +
          '<h3>TUS NEGOCIOS</h3>' + (bs.length ? bs.map((b, i) => '<p class="dk-line"><button class="dk-link" data-sub="' + esc(OBRA + b.name) + '">' + esc(cap(b.name)) + (bs.filter(x => x.name === b.name).length > 1 ? ' ' + (bs.slice(0, i + 1).filter(x => x.name === b.name).length) : '') + '</button> <span class="dk-dim">' +
            (b.type === 'bodega' ? dec(b.used) + ' de ' + dec(b.capacity) + ' llenos' : b.workers + ' de ' + b.room_for + ' brazos') + (b.condition && b.condition !== 'sound' ? ' · edificio ' + esc(COND[b.condition] || b.condition) : '') + '</span></p>').join('')
            : '<p class="dk-line dk-dim">Tu casa no tiene ningún negocio. Mira «Fundar y remates».</p>'),
          projSheet()); },
      ordenes() { return ordersBook(); },
      fundar() { return orders(cardsAt('casa', 'fundar'), 'Esta vuelta no hay licencia que pedir ni remate abierto.'); },
      dinero() { return debtsSheet(); },
      sombra() { return orders(cardsAt('casa', 'sombra'), 'Nada se ofrece en la sombra esta vuelta.'); },
      obra(name) { const all = (st.casa && st.casa.buildings) || [], bs = all.map((b, n) => ({ b, n })).filter(x => x.b.name === name), key = OBRA + name, many = bs.length > 1;
        const links = n => '<p class="dk-line"><button class="dk-link" data-see="' + esc(st.house) + '" data-work="' + esc(name) + '" data-n="' + n + '">ver en el mapa</button> · <button class="dk-link" data-inside="' + n + '">ver por dentro</button>' +
          (many ? '' : ' · <button class="dk-link" data-head="1">seguir a la cabeza de la casa</button>') +
          [...new Set(bs.flatMap(x => x.b.standing ? [x.b.standing.makes, x.b.standing.uses] : []).filter(Boolean))].map(g => ' · <button class="dk-link" data-plaza="' + esc(g) + '">' + esc(gname(g)) + ' en la plaza</button>').join('') + '</p>';
        const state = b => 'edificio ' + esc(COND[b.condition] || b.condition || '—') + (b.material ? ', de ' + esc(MAT[b.material] || b.material) : '');
        const old = b => kv([b.type === 'bodega' ? ['Lleno', dec(b.used) + ' de ' + dec(b.capacity)] : ['Brazos', b.workers + ' de ' + b.room_for],
          b.type === 'bodega' ? ['Mozos y escribientes', (b.dock_workers || 0) + ' y ' + (b.clerks || 0)] : null,
          b.fields ? ['Tierras', fmt(b.fields)] : null, b.uses ? ['Gasta', esc(gname(b.uses))] : null, b.makes ? ['Hace', esc(gname(b.makes))] : null,
          ['Hizo esta vuelta', esc(goods(b.made))], ['Estado', state(b)],
          b.tenants && b.tenants.length ? ['Guarda para', b.tenants.map(t => esc(t.name)).join(', ')] : null]);
        // A works' standing (SEAT_STORY_PLAN, T1): what came in, what the hands did, what went out; then the accounts of a piece.
        const cell = (head, big, lines) => '<div class="dk-fl"><span class="dk-fl-h">' + esc(head) + '</span><b>' + big + '</b>' + lines.filter(Boolean).map(l => '<i>' + l + '</i>').join('') + '</div>';
        const tile = (head, big, small, cls) => '<div class="dk-tile' + (cls ? ' ' + cls : '') + '"><span class="dk-fl-h">' + head + '</span><b>' + big + '</b><i>' + small + '</i></div>';
        const stand = (b, n) => { const w = b.standing, si = w.set.input, pz = w.plaza.makes, d = w.ask != null && pz ? Math.round(100 * (w.ask - pz) / pz) : null, r = w.repair, T = w.tools, U = w.uses ? gname(w.uses) : '';
          // 1. what it is and in what state; 2. the turn in four figures; 3. what comes in, who works, what goes out; 4. what holds it back, beside a piece's account
          const head = '<div class="dk-oh"><b>' + esc((b.fields ? 'tierras' : name).toUpperCase()) + '</b><span class="dk-pill' + (b.condition && b.condition !== 'sound' ? ' bad' : '') + '">edificio ' + esc(COND[b.condition] || b.condition || '—') + (r ? ' · en obra' : '') + '</span><span>' +
            [b.material ? 'de ' + esc(MAT[b.material] || b.material) : '', w.skill != null ? 'destreza de los brazos: ' + dec(w.skill) + ' de 5' : '',
             T ? (T.held ? '<button class="dk-link" data-plaza="tools">' + dec(T.held) + ' herramientas</button>' + (T.mult > 1 ? ': con ellas hace ' + (T.mult >= 2 ? 'el doble' : '×' + dec(T.mult)) : '') : '<button class="dk-link" data-plaza="tools">sin herramientas</button> (con 3 haría el doble)') : ''].filter(Boolean).join(' · ') + '</span></div>';
          const tiles = '<div class="dk-tiles">' + tile('hizo', dec(w.made) + mini(wser(n, 'made')), w.can_make == null ? 'esta vuelta' : w.made < w.can_make ? (Number(w.can_make) === 1 ? 'de la 1 que pueden tus brazos' : 'de las ' + w.can_make + ' que pueden tus brazos') : 'todo lo que pueden tus brazos', w.idle ? 'bad' : '') +
            tile('vendió', dec(w.sold) + mini(wser(n, 'sold')), w.takings ? 'cobró ' + fmt(w.takings) + ' pesos' : 'no cobró nada') +
            tile('ganancia por pieza', w.margin != null ? 'unos ' + p2(w.margin) + ' <small>pesos</small>' : '—', w.cost != null && w.ask != null ? 'vendes a ' + p2(w.ask) + ' pesos · te cuesta unos ' + p2(w.cost) + ' pesos' : 'aún no hay cuenta', w.margin != null && w.margin < 0 ? 'bad' : '') +
            (w.left != null ? tile('ganancia de la vuelta', (Math.round(w.left) ? sg(w.left) : '0') + ' <small>pesos</small>', 'ventas, menos jornales' + (U ? ' y ' + esc(U) + ' comprada' : ''), Math.round(w.left) < 0 ? 'bad' : Math.round(w.left) > 0 ? 'good' : '') : '') + '</div>';
          const flow = '<div class="dk-flow">' +
            (w.uses ? cell('entra · ' + U, dec(w.on_hand) + ' en almacén', [w.enough_for != null ? 'alcanza para ' + w.enough_for + ' piezas' + (w.takes ? ' (' + dec(w.takes) + ' por pieza)' : '') : '',
              si && si.stock ? 'compra hasta tener ' + dec(si.stock) + (si.max_price != null ? ', tope ' + p2(si.max_price) + ' pesos' : '') : '<span class="dk-bad">no tienes compra ordenada</span>',
              w.bought ? 'esta vuelta compró ' + dec(w.bought) + ' de ' + esc(U) + ' a ' + p2(w.paid) + ' pesos' : 'no compró esta vuelta' + (w.plaza.uses != null ? ' · en la plaza, a ' + p2(w.plaza.uses) + ' pesos' : '')]) + '<span class="dk-arrow">→</span>' : '') +
            cell('trabajan', w.hands + ' de ' + w.room + ' brazos', [w.can_make != null ? 'pueden hacer hasta ' + w.can_make + (w.can_make === 1 ? ' pieza' : ' piezas') + ' por vuelta' : '', w.wage != null ? 'jornales: ' + p2(w.wage) + ' pesos por vuelta' : '', b.fields ? fmt(b.fields) + ' tierras' : '']) +
            '<span class="dk-arrow">→</span>' +
            cell('sale · ' + gname(w.makes), dec(w.stock || 0) + ' en almacén', [w.ask != null ? 'vendes a ' + p2(w.ask) + mini(wser(n, 'ask')) : '',
              pz != null ? 'en la plaza, a ' + p2(pz) + mini(wser(n, 'plaza')) + (d ? ' <span class="' + (d > 0 ? 'dk-bad' : 'dk-dim') + '">' + (d > 0 ? 'vendes un ' + d + ' % por encima' : 'vendes un ' + (-d) + ' % por debajo') + '</span>' : '') : '']) + '</div>';
          // each step in the number of its figure ("se vendió 1", "se vendieron 3"); what came or went outside the plaza says so
          const STEP = { had: ['había', 'había'], other: v => (v > 0 ? ['entró sin pasar por la plaza (un trato o un desembarco)', 'entraron sin pasar por la plaza (un trato o un desembarco)'] : ['salió sin pasar por la plaza (un trato o una merma)', 'salieron sin pasar por la plaza (un trato o una merma)']),
            seized: ['el Gobernador decomisó', 'el Gobernador decomisó'], used: ['se gastó', 'se gastaron'], made: ['se hizo', 'se hicieron'], sold: ['se vendió', 'se vendieron'], bought: ['se compró', 'se compraron'], has: ['queda', 'quedan'] };
          const steps = (g, l) => !l ? '' : '<div><b>' + esc(cap(gname(g))) + '</b> ' + l.map(x => { const t = typeof STEP[x.key] === 'function' ? STEP[x.key](x.n) : STEP[x.key], lab = t[Math.abs(x.n) === 1 ? 0 : 1];
            return '<span' + (x.key === 'seized' ? ' class="dk-bad"' : '') + '>' + lab + ' <b>' + dec(Math.abs(x.n)) + '</b></span>'; }).join(' <i>·</i> ') + '</div>';
          const store = w.store ? '<div class="dk-store"><span class="dk-fl-h">el almacén esta vuelta</span>' + steps(w.uses, w.store.uses) + steps(w.makes, w.store.makes) +
            '<small>Orden de cada vuelta: primero actúa el Gobernador, luego tu casa trabaja con lo que hay en almacén y por último se compra y se vende en la plaza. Lo que compras en una vuelta se trabaja en la siguiente.</small></div>' : '';
          const hold = (w.holds || []).length ? '<div class="dk-holds"><b>QUÉ FRENA EL NEGOCIO</b>' + w.holds.map(x => esc(x.text)).join('<br>') + '</div>' : '';
          const warn = (w.idle ? '<p class="dk-idle">⚠ PARADA. ' + esc(w.idle.text) + '</p>' : '') + hold + (w.over_tasa ? '<p class="dk-note">' + esc(w.over_tasa) + '</p>' : '') + (hold ? '' : (w.notes || []).map(t => '<p class="dk-note">' + esc(t) + '</p>').join('')) + (r ? '<div class="dk-holds" style="background:#fbf3df;border-color:#c9b48a"><b>LA OBRA</b>' + obraLine(r) + '</div>' : '');
          const line = (a, how, v, cls) => '<tr' + (cls ? ' class="' + cls + '"' : '') + '><td>' + a + '</td><td class="h">' + how + '</td><td class="n">' + v + '</td></tr>';
          const acc = w.cost == null ? '' : '<div class="dk-accb"><b>LA CUENTA DE UNA PIEZA, ESTIMADA</b><table class="dk-acc">' +
            (w.cost_in != null && w.uses ? line(cap(esc(U)), dec(w.takes) + ' a ' + p2(w.in_price), p2(w.cost_in)) : '') +
            (w.cost_wage != null ? line('Jornales', p2(w.wage) + ' entre ' + dec(w.made || w.can_make) + ((w.made || w.can_make) === 1 ? ' pieza' : ' piezas'), p2(w.cost_wage)) : '') +
            line('Coste', '', 'unos ' + p2(w.cost), 'sum') + (w.ask != null ? line('Tu precio', pz != null ? 'en la plaza, a ' + p2(pz) : '', p2(w.ask)) : '') +
            (w.margin != null ? line('Ganancia', '', '<span class="' + (w.margin < 0 ? 'dk-bad' : 'dk-good') + '">unos ' + p2(w.margin) + '</span>', 'sum') : '') + '</table></div>';
          return head + tiles + flow + '<div class="dk-under' + (warn && acc ? '' : ' one') + '">' + (warn ? '<div>' + warn + '</div>' : '') + acc + '</div>' + store; };
        const facts = bs.map(({ b, n }, k) => (many ? '<h3>' + esc(name.toUpperCase()) + ' ' + (k + 1) + '</h3>' : '') + (b.standing && b.standing.makes ? stand(b, n) : old(b)) + links(n)).join('');
        const bare = bs.some(x => !(x.b.standing && x.b.standing.makes));      // a bodega, or a works with no standing: the old facts under the name
        return '<div class="dk-two obra">' + '<div>' + (many || !bare ? '' : '<h3>' + esc(name.toUpperCase()) + '</h3>') + (facts || '<p class="dk-line dk-dim">Sin cifras de este negocio.</p>') +
          (many ? '<p class="dk-line dk-dim">Tu casa tiene ' + bs.length + ' negocios con este nombre y una orden los nombra a todos: los brazos nuevos van al que tiene más sitio y los despidos salen del que tiene más brazos. ' +
            '<button class="dk-link" data-head="1">Seguir a la cabeza de la casa</button></p>' : '') + '</div><div>' + mandos(cardsAt('casa', key), bs) + '</div></div>'; },
    },
    gremio: {
      mio() { const mine = (st.gremios || []).filter(g => g.mine);
        return two('<h3>TUS GREMIOS</h3>' + (mine.length ? mine.map(g => kv([['Gremio', esc(cap(g.name))], ['Precio mínimo', p2(g.floor) + ' pesos'], ['Desde la vuelta', esc(g.since)], ['Miembros', g.members.map(you).join(', ')]])).join('<div style="height:8px"></div>')
          : '<p class="dk-line dk-dim">Tu casa no está en ningún gremio. Un gremio se propone aquí, o por carta a quien hace lo mismo que tú.</p>'), orders(cardsAt('gremio', 'mio'))); },
      ciudad() { const gs = st.gremios || [];
        return '<h3>LOS GREMIOS DE LA CIUDAD</h3>' + (gs.length ? '<table><tr><th>gremio</th><th>precio mínimo</th><th>desde</th><th>miembros</th></tr>' + gs.map(g => '<tr class="' + (g.mine ? 'me' : '') + '"><td>' + esc(cap(g.name)) + '</td><td>' + p2(g.floor) +
          ' pesos</td><td>vuelta ' + esc(g.since) + '</td><td>' + g.members.map(you).join(', ') + '</td></tr>').join('') + '</table>' : '<p class="dk-line dk-dim">No hay ningún gremio en la ciudad.</p>'); },
    },
    cabildo: {
      cabildo() { const h = halls.cabildo;
        const facts = !h ? '<p class="dk-line dk-dim">El Cabildo no ha abierto sus libros.</p>' : kv([['Próxima elección', h.next_election != null ? 'vuelta ' + h.next_election : '—'],
          ['Regidores y alcaldes', h.seats.map(s => you(s.house) + ' (' + esc(s.office) + ')').join(', ') || 'vacíos'], ['Candidatos', h.candidates.map(you).join(', ') || 'nadie'],
          ['Última elección (votos)', h.last_result.slice(0, 6).map(v => you(v.house) + ' ' + v.votes).join(', ') || '—'], ['Mociones abiertas', (st.motions || []).length ? st.motions.map(m => esc(m.text) + (m.mine ? ' (la propones tú)' : m.by ? ' (la propone ' + esc(m.by) + ')' : '')).join('; ') : 'ninguna'],
          ['Tasas', h.tasas.map(t => esc(t.name) + ' a ' + p2(t.cap) + ' pesos' + (t.until != null ? ' (hasta la vuelta ' + t.until + ')' : '')).join(', ') || 'ninguna']]);
        return two('<h3>EL CABILDO</h3>' + facts + '<p class="dk-line"><button class="dk-link" data-hall="cabildo">entrar en el Cabildo</button></p>', cabMandos(cardsAt('cabildo', 'cabildo'))); },
      gobernador() { const h = halls.gobernador;
        const facts = !h ? '<p class="dk-line dk-dim">El palacio no ha abierto sus libros.</p>' : kv([['Gobernador', esc(h.governor || '—')], ['Tesoro real', fmt(h.treasury) + ' pesos'], ['Alcabala', dec(h.tax_rate) + ' %'],
          ['Situado (lo que envía el Rey)', fmt(h.situado) + ' pesos'], ['Peticiones abiertas', h.petitions || 'ninguna'], h.turns_left != null ? ['Fin de su gobierno', 'en ' + vueltas(h.turns_left)] : null]);
        return two('<h3>EL GOBERNADOR</h3>' + facts + '<p class="dk-line dk-dim">Los regalos al Gobernador se hacen en <button class="dk-link" data-write="El Gobernador">su página de Relaciones</button>.</p><p class="dk-line"><button class="dk-link" data-hall="gobernador">entrar en el palacio</button></p>', orders(cardsAt('cabildo', 'gobernador'))); },
      abastos() { return orders(cardsAt('cabildo', 'abastos'), 'Esta vuelta no hay abasto ni obra pública en puja.'); },
      justicia() { return orders(cardsAt('cabildo', 'justicia'), 'Ni acta contra tu casa ni nada que denunciar esta vuelta.'); },
      cronica() { return ((st.said || []).length ? '<h3>EN LA PLAZA SE DIJO</h3>' : '') + (st.said || []).map(s => '<p class="dk-line dk-dim">' + esc(s.name) + ': «' + esc(s.voice) + '»</p>').join('') + '<h3>CRÓNICA' + (st.turn > 1 ? ' DE LA VUELTA ' + (st.turn - 1) : '') + '</h3>' + lines(st.chronicle, 'Esta vuelta no hay nada que contar.'); },
    },
  };
  let halls = {};

  const KIND = {
    say: ['lo que le dices', false], gremio: ['precio mínimo del gremio, en pesos', true], spy: ['(no hace falta escribir nada; cuesta 40 pesos)', false],
    marry: ['dote que pides, en pesos', true], marrytheirs: ['dote que ofreces, en pesos', true],
    borrow: ['cuántos pesos pides', true], loan: ['cuántos pesos prestas', true] };
  function scribeSays(r) {            // "Sin reparo.", "Pasa, con un aviso: ...", "Será rechazada. ..."
    const m = plain(r.message), parts = m.split(/ ?Aviso: /);
    if (!r.ok) return 'Será rechazada. ' + esc(m);
    if (parts.length < 2) return 'Sin reparo. ' + esc(m);
    const w = parts.slice(1).join(' ');
    return 'Pasa, con un aviso: ' + esc(w[0].toLowerCase() + w.slice(1)) + (parts[0] ? ' ' + esc(parts[0]) : '');
  }
  function sealSheet() {              // the scribe's word on what is about to be sealed, and the seal
    const n = picked.size + lettersOut().length;
    let h = '<h3>TU ESCRIBANO DICE</h3>';
    if (scribe && scribe.error) h += '<p class="dk-line" style="color:#a12a2a">' + esc(scribe.error) + '</p>';
    else if (scribe && scribe.results) { const mine = [...picked].map(cardOf).filter(Boolean);
      h += '<div class="dk-row">' + scribe.results.map((r, k) => '<div class="dk-card ' + (r.ok ? 'on' : 'no') + '"><b>' + esc(k < mine.length ? said(mine[k]) : r.words || r.text) + '</b><small>' + scribeSays(r) + '</small></div>').join('') + '</div>'; }
    else h += '<p class="dk-line dk-dim">' + (n ? 'El escribano lee tus órdenes…' : 'Sin órdenes ni cartas: la casa sigue como está.') + '</p>';
    h += '<p class="dk-line" style="margin-top:12px"><button class="dk-btn" id="dkSend" style="font-size:15px;padding:9px 18px"' + (n && !scribe ? ' disabled' : '') + '>' + (st.decided ? 'La vuelta está sellada: pasarla' : n ? 'Sellar y pasar la vuelta' : 'Pasar la vuelta') + '</button>' +
      '<button class="dk-btn alt" id="dkBack">Volver a las órdenes</button> <span class="dk-dim" style="margin-left:14px">o no cambies nada durante ' +
      '<select id="dkSkipN"><option>2</option><option selected>4</option><option>8</option></select> vueltas ' +
      '<button class="dk-btn alt" id="dkSkip" title="La casa sigue con sus órdenes. Se detiene si te escriben o si ocurre algo en tu casa.">Pasar esas vueltas</button></span></p>';
    return h;
  }
  function endSheet() {
    const n = st.laurels.length, best = Math.min(...st.ledgers.map(r => r.rank || 99));
    const title = st.fallen ? 'La casa ha caído' : n >= 3 ? 'La primera casa de Cartagena' : n === 2 ? 'Casa de dos laureles' : n === 1 ? 'Casa laureada' :
      best <= 5 ? 'Casa principal de la ciudad' : best <= 15 ? 'Una casa que sigue en pie' : 'Una casa entre tantas';
    let h = '<div class="dk-end"><h1>' + esc(title) + '</h1><p>' + (st.fallen ? esc(st.fallen) : 'Se cierra el primer acto: veinticuatro años desde las cenizas.') + '</p>' +
      (n ? '<p>Laurel de <b>' + st.laurels.map(esc).join('</b>, <b>') + '</b>.</p>' : st.fallen ? '' : '<p>Ningún laurel esta vez. El mejor puesto de la casa: ' + best + '.º.</p>') + '</div>';
    h += ledgerStrip();
    h += '<h3>LOS LIBROS DE LA CIUDAD</h3><div class="dk-row">' + st.ledgers.map(r => '<div class="dk-card"><b>' + esc(r.name) + '</b>' +
      r.top.map((t, i) => '<div class="dk-line"' + (t.house === st.house ? ' style="font-weight:700"' : '') + '>' + (i + 1) + '. ' + esc(t.house) + ' · ' + fmt(t.value) + '</div>').join('') + '</div>').join('') + '</div>';
    h += '<h3>LO QUE HIZO TU CASA</h3>' + (st.deeds.length ? '<table><tr><th>libro</th><th>hecho</th><th>veces</th><th>puntos</th></tr>' +
      st.deeds.map(d => '<tr><td>' + esc(d.ledger) + '</td><td>' + esc(d.words) + '</td><td>' + d.times + '</td><td>' + (d.points > 0 ? '+' : d.points < 0 ? '−' : '') + Math.abs(d.points) + '</td></tr>').join('') + '</table>'
      : '<p class="dk-line dk-dim">Nada quedó escrito en los libros de Mando, Honra ni Sombra.</p>');
    return h + '<p class="dk-line dk-dim" style="margin-top:14px">La crónica de tu casa termina aquí.</p>';
  }

  /* ------------------------------------------------------------ drawing */
  function layout() {                 // the picture gives up the room the panel takes
    const h = !ui.open ? 0 : st && st.over ? Math.round(innerHeight * 0.6) : Math.max(230, Math.min(430, Math.round(innerHeight * (innerHeight < 900 ? 0.46 : 0.4))));   // a short screen gives the sheet a little more of itself
    dock.classList.toggle('open', ui.open);
    document.documentElement.style.setProperty('--dockPanel', h + 'px');
    window.dispatchEvent(new Event('resize'));
  }
  function renderBar() {
    if (!st) { bar.innerHTML = '<span id="dkWho">' + esc(busy || 'El despacho se abre…') + '</span>'; return; }
    if (st.over) { bar.innerHTML = '<button class="dk-tab on" data-fold="1">' + (st.fallen ? 'LA CASA HA CAÍDO' : 'FIN DEL PRIMER ACTO') + '</button><span id="dkWho"><b>' + esc(st.house) + '</b> · vuelta ' + st.turn + ' de ' + st.end_turn + '</span>'; return; }
    const nL = lettersOut().length, n = picked.size, wait = st.letters.length, nP = cardsAt('plaza').filter(c => picked.has(c.id)).length;
    bar.innerHTML = st.tabs.map(t => { const k = cardsAt(t.key).filter(c => picked.has(c.id)).length;
        return '<button class="dk-tab' + (ui.open && !ui.mode && ui.tab === t.key ? ' on' : '') + '" data-tab="' + t.key + '">' + esc(t.name) + (k ? '<span class="dk-dot">' + k + '</span>' : '') + (t.key === 'persona' && wait ? '<span class="dk-dot red" title="cartas que esperan respuesta">✉ ' + wait + '</span>' : '') + '</button>'; }).join('') +
      '<span id="dkWho"><b>' + esc(st.house) + '</b> · vuelta ' + st.turn + ' de ' + st.end_turn + ' · caja ' + fmt(st.gold) + ' pesos</span>' +
      '<span id="dkLed" title="Tu puesto entre las casas en cada uno de los cuatro libros. El de Sombra es secreto hasta el final: ves tus puntos.">' + (st.ledgers || []).map(r => esc(r.name.toUpperCase()) + ' <b>' + (r.hidden ? fmt(r.value) + (Math.round(r.value) === 1 ? ' punto' : ' puntos') : r.rank ? r.rank + '.º' : '—') + '</b>').join(' · ') + '</span>' +
      '<span id="dkRight"><button class="dk-tab' + (ui.open && ui.mode === 'plaza' ? ' on' : '') + '" data-mode="plaza" style="letter-spacing:0" title="los precios, lo vendido y quién vende">⚖ Plaza' + (nP ? '<span class="dk-dot">' + nP + '</span>' : '') + '</button>' +
      '<button class="dk-tab' + (ui.open && ui.mode === 'parte' ? ' on' : '') + '" data-mode="parte" style="letter-spacing:0" title="qué fue de tus órdenes">Parte</button>' +
      '<span id="dkCount" title="órdenes y cartas de esta vuelta">' + (busy ? esc(busy) : n + ' de ' + st.max_orders + ' órdenes · ' + nL + ' de ' + st.max_letters + ' cartas') + '</span>' +
      '<button id="dkSeal"' + (busy ? ' disabled' : '') + '>' + (st.decided ? 'Pasar la vuelta' : 'Sellar la vuelta') + '</button></span>';
  }
  function render() {
    renderBar();
    if (!st) return;
    if (st.over) { subsEl.innerHTML = '<button id="dkFold">▾ ver la ciudad</button>'; pickedEl.innerHTML = ''; sheet.innerHTML = endSheet(); return; }
    const fold = '<button id="dkFold">▾ plegar</button>';
    if (ui.mode === 'sello') { subsEl.innerHTML = '<button class="dk-sub on">El sello</button>' + fold; sheet.innerHTML = sealSheet(); }
    else if (ui.mode === 'parte') { subsEl.innerHTML = '<button class="dk-sub on">El parte de la vuelta</button>' + fold; sheet.innerHTML = parteSheet(); }
    else if (ui.mode === 'plaza') { subsEl.innerHTML = '<button class="dk-sub on">La plaza · vuelta ' + st.turn + '</button>' + fold; sheet.innerHTML = plazaSheet(); const r = sheet.querySelector('tr.open'); if (r && ui.jump) r.scrollIntoView({ block: 'start' }); ui.jump = false; }
    else {
      const cur = curSub();
      subsEl.innerHTML = subsOf(ui.tab).map(s => { const all = cardsAt(ui.tab, s.key), k = all.filter(c => picked.has(c.id)).length;
        return '<button class="dk-sub' + (s.own ? ' own' : '') + (s.key === cur ? ' on' : '') + '" data-sub="' + esc(s.key) + '"' + (all.length ? ' title="' + (all.length === 1 ? '1 orden posible' : all.length + ' órdenes posibles') + '"' : '') + '>' + esc(s.name) +
          (k ? '<span class="dk-dot">' + k + '</span>' : all.length ? ' <span class="dk-dim">·' + all.length + '</span>' : '') + (s.key === 'relaciones' && st.letters.length ? '<span class="dk-dot red">✉ ' + st.letters.length + '</span>' : '') + '</button>'; }).join('') + fold;
      const f = SHEET[ui.tab];
      sheet.innerHTML = strip(ui.tab, cur) + (cur.startsWith(OBRA) ? f.obra(cur.slice(OBRA.length)) : f[cur] ? f[cur]() : '');
    }
    const chosen = [...picked].map(cardOf).filter(Boolean);
    pickedEl.innerHTML = hint() + (chosen.length || written.length || Object.keys(answers).length ? 'Para esta vuelta: ' + chosen.map(c => '<span class="dk-chip">' + esc(said(c)) + '<span data-unpick="' + esc(c.id) + '">✕</span></span>').join('') +
      Object.entries(answers).map(([id, a]) => '<span class="dk-chip">' + (a === 'accept' ? 'Aceptar' : 'Rechazar') + ' la oferta de ' + esc((st.letters.find(l => String(l.id) === String(id)) || {}).from || 'otra casa') + '<span data-unans="' + esc(id) + '">✕</span></span>').join('') +
      written.map((w, i) => '<span class="dk-chip">✉ ' + esc(letterWords(w)) + '<span data-del="' + i + '">✕</span></span>').join('') : '');
    if (ui.relJump) { ui.relJump = false; const on = sheet.querySelector('.dk-rr.on'); if (on) on.scrollIntoView({ block: 'nearest' }); }
  }
  /* A room opened in place (S5): the inside of a works, or a hall, drawn by the 3D page in a frame over the picture; the dock stays. */
  let roomEl = null;
  function openRoom(query, title) {
    closeRoom();
    const wrap = document.getElementById('stageWrap');
    if (!wrap) { location.href = '/vista3d?' + query + '&seat=1'; return; }
    roomEl = Object.assign(document.createElement('div'), { id: 'dkRoom' });
    roomEl.innerHTML = '<iframe title="' + esc(title) + '" src="/vista3d?' + query + '&seat=1&embed=1"></iframe><button id="dkRoomX" title="Volver a la ciudad (tecla Esc)">← Volver a la ciudad</button><span id="dkRoomT">' + esc(title) + '</span>';
    wrap.appendChild(roomEl);
    roomEl.querySelector('#dkRoomX').addEventListener('click', closeRoom);
  }
  function closeRoom() { if (roomEl) { roomEl.remove(); roomEl = null; } }
  window.addEventListener('message', e => { if (e.origin === location.origin && e.data && e.data.seat === 'room-close') closeRoom(); });

  /* The keys (S5): 1 to 4 the tabs, Enter the seal (and, on the scribe's sheet, the sending), Esc back. Never while a field has the keyboard. */
  window.addEventListener('keydown', e => {
    if (!st || st.over || e.ctrlKey || e.altKey || e.metaKey || (e.target.closest && e.target.closest('input, select, textarea, [contenteditable]'))) return;
    const k = e.key;
    if (k >= '1' && k <= '4' && st.tabs[Number(k) - 1]) { const key = st.tabs[Number(k) - 1].key, same = ui.open && !ui.mode && ui.tab === key; ui.tab = key; ui.mode = ''; show(!same); render(); }
    else if (k === 'Enter') {                                      // a key held down is one press, and the scribe's sheet is on the page a moment before Enter can send it (c16-qa, 2026-12-23)
      if (!e.repeat && !busy) { if (ui.mode === 'sello') { const b = sheet.querySelector('#dkSend'); if (b && !b.disabled && Date.now() - sealAt > 900) send(); } else seal(); } }
    else if (k === 'Escape') { if (roomEl) closeRoom(); else if (ui.mode) { ui.mode = ''; render(); } else if (ui.open) { show(false); render(); } else return; }
    else return;
    e.preventDefault(); e.stopPropagation();
  }, true);

  /* The first turns' hints (S5): one line over the sheet, what to do now; closed for good with its cross. */
  let hintOff = false;
  try { hintOff = localStorage.getItem('c16.seat.hints') === '0'; } catch (x) { /* shown */ }
  function hint() {
    const n = picked.size, wait = st && st.letters.length;
    if (hintOff || !st || st.over || st.turn > 3 || ui.mode) return '';
    const onRel = ui.tab === 'persona' && ui.sub.persona === 'relaciones';
    const own = ((st.casa && st.casa.buildings) || [])[0];
    const text = st.decided ? 'La vuelta está sellada. «Pasar la vuelta» deja correr la ciudad.' :
      wait && !onRel ? 'Te han escrito: abre PERSONA · Relaciones y contesta, o deja la carta sin respuesta.' :
      !n && st.turn === 1 ? 'Así se juega: elige hasta ' + st.max_orders + ' órdenes para tu casa' + (own ? ' (empieza por «' + cap(own.name) + '», bajo CASA)' : '') + ', y luego sella la vuelta. La ciudad sigue a la vista: arrastra para girarla, y pulsa una bandera para saber de quién es.' :
      !n ? 'Ninguna orden elegida: la casa seguirá como está. Las teclas 1 a 4 abren las pestañas; Enter sella.' :
      'Con «Sellar la vuelta» (o Enter) tu escribano te dice qué pasará antes de enviar nada.';
    return '<div class="dk-hint"><b>vuelta ' + st.turn + '</b> ' + esc(text) + '<span data-hint="1" title="no mostrar más">✕</span></div>';
  }
  const show = (open) => { if (ui.open !== open) { ui.open = open; layout(); } };
  const dirty = () => { scribe = null; if (ui.mode === 'sello') ui.mode = ''; };

  /* ------------------------------------------------------------ the person's hand */
  dock.addEventListener('click', async e => {
    const t = e.target.closest('[data-tab],[data-mode],[data-sub],[data-fold],[data-card],[data-ans],[data-del],[data-unpick],[data-unans],[data-write],[data-inside],[data-hall],[data-see],[data-head],[data-hint],[data-plaza],[data-pz],[data-good],[data-rel],button,input,select') || e.target;
    if (!st) return;
    if (t.id === 'dkFold' || t.dataset.fold) { show(!ui.open); render(); return; }
    if (t.dataset.hint) { hintOff = true; try { localStorage.setItem('c16.seat.hints', '0'); } catch (x) { /* not kept */ } render(); return; }
    if (t.dataset.see) { closeRoom(); seeHouse(t.dataset.see, t.dataset.work || null, t.dataset.n != null ? Number(t.dataset.n) : null); return; }
    if (t.dataset.head) { const P = PL(); if (P) P.clear(); vista().then(v => v && v.follow && v.follow(true)); return; }
    if (t.dataset.tab) { const same = ui.open && !ui.mode && ui.tab === t.dataset.tab && !t.dataset.to; ui.tab = t.dataset.tab; if (t.dataset.to) ui.sub[ui.tab] = t.dataset.to; ui.mode = ''; show(!same); render(); return; }
    if (t.dataset.mode) { const same = ui.open && ui.mode === t.dataset.mode; ui.mode = same ? '' : t.dataset.mode; show(!same); render(); return; }
    if (t.dataset.sub) { ui.tab = t.closest('#dkSheet') ? 'casa' : ui.tab; ui.sub[ui.tab] = t.dataset.sub; ui.mode = ''; render();
      if (ui.tab === 'casa' && t.dataset.sub.startsWith(OBRA)) seeHouse(st.house, t.dataset.sub.slice(OBRA.length));   // the works' sub-tab turns the eye to its building
      return; }
    if (t.dataset.write) { openRel(t.dataset.write, true); return; }
    if (t.dataset.plaza != null) { ui.mode = 'plaza'; ui.good = t.dataset.plaza; ui.pz = 'todos'; ui.jump = true; show(true); render(); return; }
    if (t.dataset.pz) { ui.pz = t.dataset.pz; render(); return; }
    if (t.dataset.rf) { ui.rf = t.dataset.rf; render(); return; }
    if (t.dataset.ract) { const k = t.dataset.ract, inp = sheet.querySelector('[data-rv="' + k + '"]'), [line, err] = mkLetter(k, ui.rel, inp ? inp.value : '');
      if (line) { written.push(line); delete ui.rv[k]; ui.relMsg = ''; dirty(); wordLetters(); } else ui.relMsg = err;
      render(); if (!line && inp) { const again = sheet.querySelector('[data-rv="' + k + '"]'); if (again) again.focus(); } return; }
    if (t.dataset.rord) { const id = t.dataset.rord, c = cardOf(id), e = edits[id] || {}, to = c.choose ? (e.house != null ? e.house : c.choose.value) : null, on = picked.has(id) && (!c.choose || to === ui.rel);
      ui.relMsg = '';
      if (on) picked.delete(id);
      else if (setPick(id, true)) { const x = edits[id] = edits[id] || {}; if (c.choose) x.house = ui.rel; const inp = sheet.querySelector('[data-rv="' + CSS.escape(id) + '"]'); if (inp && inp.value !== '') x.num = inp.value; }
      else { capWarn = false; ui.relMsg = 'Solo ' + st.max_orders + ' órdenes por vuelta: quita una para elegir otra.'; }
      dirty(); render(); return; }
    if (t.dataset.msw) { const c = cardOf(t.dataset.msw), now = c.verb === 'WITHDRAW'; setPick(c.id, (t.dataset.want === '1') !== now); dirty(); render(); return; }
    if (t.dataset.mvote) { const id = t.dataset.id, c = cardOf(id), cur = (edits[id] || {}).house || c.choose.value;
      if (picked.has(id) && cur === t.dataset.mvote) picked.delete(id); else if (setPick(id, true)) (edits[id] = edits[id] || {}).house = t.dataset.mvote;
      dirty(); render(); return; }
    if (t.dataset.rel && t.tagName !== 'BUTTON') { ui.rel = t.dataset.rel; ui.rv = {}; ui.relMsg = ''; render(); return; }
    if (t.dataset.good) { ui.good = ui.good === t.dataset.good ? '' : t.dataset.good; render(); return; }
    if (t.id === 'dkGo') { ui.mode = ''; render(); return; }
    if (t.dataset.inside) { openRoom('room=' + encodeURIComponent(st.house) + '&b=' + (Number(t.dataset.inside) || 0), 'Tu casa por dentro'); return; }
    if (t.dataset.hall) { openRoom('hall=' + t.dataset.hall, t.dataset.hall === 'cabildo' ? 'El Cabildo' : 'El palacio del Gobernador'); return; }
    if (t.dataset.unpick) { picked.delete(t.dataset.unpick); dirty(); render(); return; }
    if (t.dataset.unans) { delete answers[t.dataset.unans]; dirty(); render(); return; }
    if (t.dataset.ans) {
      const id = t.dataset.id;
      if (answers[id] === t.dataset.ans) delete answers[id];
      else if (answers[id] || lettersOut().length < st.max_letters) answers[id] = t.dataset.ans;
      dirty(); render(); return;
    }
    if (t.dataset.del) { written.splice(Number(t.dataset.del), 1); dirty(); render(); return; }
    if (t.id === 'dkSeal') { seal(); return; }
    if (t.id === 'dkSend') { send(); return; }
    if (t.id === 'dkBack') { ui.mode = ''; render(); return; }
    if (t.id === 'dkSkip') { skip(Number(sheet.querySelector('#dkSkipN').value)); return; }
    if (t.dataset.mtoggle) { setPick(t.dataset.mtoggle, !picked.has(t.dataset.mtoggle)); dirty(); render(); return; }
    if (t.dataset.mhands) { const list = cardsAt('casa', curSub()), hire = list.find(c => c.verb === 'HIRE'), fire = list.find(c => c.verb === 'FIRE');
      const d0 = hire && picked.has(hire.id) ? Number((edits[hire.id] || {}).num) || 0 : fire && picked.has(fire.id) ? -(Number((edits[fire.id] || {}).num) || 0) : 0, d = d0 + Number(t.dataset.mhands);
      if (hire) picked.delete(hire.id); if (fire) picked.delete(fire.id);
      const c = d > 0 ? hire : d < 0 ? fire : null;
      if (c) { if (setPick(c.id, true)) (edits[c.id] = edits[c.id] || {}).num = Math.abs(d); else { const back = d0 > 0 ? hire : d0 < 0 ? fire : null; if (back) picked.add(back.id); } }
      dirty(); render(); return; }
    if (t.dataset.mstock) { const id = t.dataset.id, inp = sheet.querySelector('[data-num="' + CSS.escape(id) + '"]'); inp.value = Math.max(0, (Number(inp.value) || 0) + Number(t.dataset.mstock)); syncStock(id); dirty(); render(); return; }
    if (t.tagName === 'INPUT' || t.tagName === 'SELECT' || t.tagName === 'OPTION' || t.tagName === 'BUTTON') return;
    const card = t.closest('[data-card]');
    if (card) {
      const id = card.dataset.card;
      if (picked.has(id)) picked.delete(id); else if (picked.size < st.max_orders) picked.add(id);
      else { const el = bar.querySelector('#dkCount'); el.textContent = 'Solo ' + st.max_orders + ' órdenes por vuelta: quita una para elegir otra'; el.classList.add('bad'); return; }
      dirty(); render();
    }
  });
  function syncStock(id) {            // the input's two boxes against what is set now: any difference is the order
    const c = cardOf(id), w = ((st.casa.buildings.find(b => b.standing && b.standing.uses === c.order.good) || {}).standing) || { set: {} }, si = w.set.input;
    const lv = sheet.querySelector('[data-num="' + CSS.escape(id) + '"]').value, mx = sheet.querySelector('[data-mmax="' + CSS.escape(id) + '"]').value;
    const cur = (si && si.stock) || 0, curMax = si && si.max_price != null ? si.max_price : c.order.max_price;
    const diff = Number(lv) !== cur || (mx !== '' && Number(mx) !== Number(curMax));
    const e = edits[id] = edits[id] || {}; e.num = lv; e.max = mx;
    if (diff && lv !== '') { if (!setPick(id, true)) { delete e.num; delete e.max; } } else picked.delete(id);
  }
  dock.addEventListener('keydown', e => { const k = e.target.dataset && e.target.dataset.rv; if (e.key === 'Enter' && k) { const b = sheet.querySelector('[data-ract="' + CSS.escape(k) + '"],[data-rord="' + CSS.escape(k) + '"]'); if (b) b.click(); } });
  dock.addEventListener('input', e => {
    const d = e.target.dataset;
    if (d.rv != null) { (ui.rv = ui.rv || {})[d.rv] = e.target.value; const c = cardOf(d.rv); if (c && picked.has(d.rv)) { (edits[d.rv] = edits[d.rv] || {}).num = e.target.value; scribe = null; } return; }
    if (d.mprice != null) { const id = d.mprice, c = cardOf(id), v = Number(e.target.value);
      if (v && !setPick(id, true)) { e.target.value = 0; } else { (edits[id] = edits[id] || {}).num = Number(e.target.value); if (!v) picked.delete(id); }
      const el = sheet.querySelector('[data-mread="' + CSS.escape(id) + '"]'); if (el) el.innerHTML = priceRead(c); scribe = null; return; }
    if (d.m === 'stock') { syncStock(d.num != null ? d.num : d.mmax); scribe = null; return; }
    if (d.num != null) { (edits[d.num] = edits[d.num] || {}).num = e.target.value; const c = cardOf(d.num), el = sheet.querySelector('[data-prev="' + CSS.escape(d.num) + '"]'); if (c && c.preview && el) el.textContent = prevText(c); scribe = null; }
  });
  dock.addEventListener('change', e => {
    const d = e.target.dataset;
    if (d.house != null) { (edits[d.house] = edits[d.house] || {}).house = e.target.value; scribe = null; }
    if (d.mprice != null || d.m === 'stock') { dirty(); render(); return; }                    // a setting let go: the bar and the chips say it
    if ((d.num != null && picked.has(d.num)) || (d.house != null && picked.has(d.house))) render();   // the chip says the new figure
  });

  function mkLetter(kind, to, val) {  // [the line the host reads, or '', and why not]
    val = String(val == null ? '' : val).trim();
    if (lettersOut().length >= st.max_letters) return ['', 'Ya van ' + st.max_letters + ' cartas esta vuelta. Quita una (✕) para escribir otra.'];
    const line = kind === 'say' ? (val ? 'say ' + to + ': ' + val.replace(/;/g, ',') : '') : kind === 'spy' ? 'spy ' + to :
      !val || isNaN(Number(val)) ? '' : kind === 'gremio' ? 'gremio ' + to + ' ' + val : kind === 'marry' ? 'marry ' + to + ' ' + val + ' mine' :
      kind === 'marrytheirs' ? 'marry ' + to + ' ' + val : kind + ' ' + to + ' ' + val + ' ' + LOAN.rate + ' ' + LOAN.turns;
    const no = matchNo(kind, to);
    if (no) return ['', no];
    if (!line) return ['', KIND[kind][1] ? 'Aquí va una cifra en pesos, no palabras.' : 'Escribe lo que le dices.'];
    return [line, ''];
  }
  function matchNo(kind, to) {        // the engine refuses a match with nobody of age: say so here
    if (kind !== 'marry' && kind !== 'marrytheirs') return '';
    const mine = st.houses.find(x => x.me), theirs = st.houses.find(x => x.name === to);
    const need = kind === 'marry' ? ['m', 'f'] : ['f', 'm'], has = (x, sex) => x && x.to_marry.some(c => c.sex === sex);
    if (!has(mine, need[0])) {       // and when that changes: the eldest still under age, from the family's own sheet
      const at = need[0] === 'm' ? 18 : 15, kid = (((st.family || {}).children) || []).filter(c => !c.married && c.sex === need[0] && c.age < at).sort((a, b) => b.age - a.age)[0];
      return 'Tu casa no tiene ' + (need[0] === 'm' ? 'hijo soltero' : 'hija soltera') + ' en edad de casar' +
        (kid ? ': ' + kid.name + ' la tendrá dentro de ' + (at - kid.age) + (at - kid.age === 1 ? ' año.' : ' años.') : ': no hay ' + (need[0] === 'm' ? 'ningún hijo soltero' : 'ninguna hija soltera') + ' en casa.');
    }
    if (!has(theirs, need[1])) return to + ' no tiene ' + (need[1] === 'm' ? 'hijo soltero' : 'hija soltera') + ' en edad de casar.';
    return '';
  }
  let sealAt = 0;                      // when the scribe's sheet last had its say on the page
  async function seal() {              // the bar's seal: the scribe first, then the person sends
    if (st.decided) return runTurn();
    const body = payload();
    scribe = null; ui.mode = 'sello'; sealAt = Date.now(); show(true); render();
    if (!body.orders.length && !body.letters.length) return;
    const p = await post('/api/seat/preview', body).catch(() => ({ error: 'El escribano no responde.' }));
    if (ui.mode !== 'sello') return;                           // the person went back to the cards meanwhile
    scribe = p; sealAt = Date.now(); render();
  }
  async function send() {
    if (st.decided) return runTurn();
    const d = await post('/api/seat/decide', payload()).catch(() => ({ error: 'El despacho no responde.' }));
    if (d.error) { scribe = { error: d.error }; render(); return; }
    await runTurn();
  }
  async function runTurn() {
    closeRoom();
    busy = st.hood_secs ? 'La ciudad decide… tus vecinos piensan, unos ' + Math.max(20, st.hood_secs) + ' segundos' : 'La ciudad decide…';
    ui.mode = ''; renderBar();
    await turn();
    busy = ''; report = true; await refresh();
  }
  async function skip(n) {             // the house keeps its orders; stop when somebody writes or the game ends
    ui.mode = '';
    for (let i = 0; i < n; i++) {
      busy = 'Pasan las vueltas… ' + (i + 1) + ' de ' + n; renderBar();
      if (!st.decided) { const d = await post('/api/seat/decide', { orders: [], letters: [] }); if (d.error) break; }
      await turn();
      await refresh(true);
      if (st.over || (st.letters && st.letters.length) || (st.news && st.news.length)) break;
    }
    busy = ''; await refresh();
  }

  async function refresh(quiet) {
    const r = await fetch('/api/seat/state');
    if (!r.ok) { st = null; busy = 'Se perdió el hilo con la ciudad: vuelve a abrir la página.'; renderBar(); return; }
    st = norm(await r.json());
    if (!followed && st.house) { followed = true; vista().then(v => v && v.followHouse(st.house)); }   // the eye goes to the seat's own head
    vista().then(v => { const P = PL(); if (v && P) { P.start(v); P.load(st.house); } });                // the marks on the map, read again after every turn
    picked.clear(); answers = {}; written = []; edits = {}; scribe = null;
    if (quiet) { renderBar(); return; }
    halls = {};
    if (!st.over) for (const w of ['cabildo', 'gobernador']) fetch('/api/spectate/hall/' + w).then(x => x.ok ? x.json() : null).then(h => { halls[w] = h; if (ui.tab === 'cabildo' && !ui.mode) render(); }).catch(() => {});
    if (st.over) { ui.open = true; ui.mode = ''; }
    else if (linked) {                                            // the link's place, once
      if (linked === 'cartas') { ui.tab = 'persona'; ui.sub.persona = 'relaciones'; ui.rf = st.letters.length ? 'cartas' : ui.rf; }      // an old link to the letters: they are on Relaciones now
      else if (linked === 'plaza' || linked === 'parte') { ui.mode = linked; ui.good = Q.get('good') || ''; ui.jump = true; } else if (st.tabs.some(t => t.key === linked)) { ui.tab = linked; const sb = Q.get('sub'); if (sb) ui.sub[linked] = sb === 'casas' || sb === 'tratos' ? 'relaciones' : sb; if (Q.get('house')) { ui.rel = Q.get('house'); ui.relJump = true; } }
      linked = null;
    }
    else if (report && lastRep()) ui.mode = 'parte';              // after the seal, the turn's report first (T3); it says if a letter waits
    else if (st.letters.length && !ui.mode) { ui.tab = 'persona'; ui.sub.persona = 'relaciones'; ui.rel = st.letters[0].from; ui.relJump = true; }   // a letter waits: its house's page is shown first
    report = false;
    layout(); render();
  }

  window.addEventListener('seat:place', e => {                    // a place chosen on the map: the seat's own works opens its sub-tab, another house its sheet
    const d = e.detail;
    if (!st || st.over || busy) return;
    if (!d) return;
    if (ui.mode === 'sello') return;                               // the scribe's sheet is not left by a click on the town
    if (d.mine) { ui.tab = 'casa'; ui.mode = ''; ui.sub.casa = d.n < 0 ? 'resumen' : OBRA + d.name; }
    else { ui.tab = 'persona'; ui.mode = ''; ui.sub.persona = 'relaciones'; ui.rel = d.house; ui.rv = {}; ui.relMsg = ''; ui.relJump = true; }
    show(true); render();
  });
  window.addEventListener('resize', e => { if (e.isTrusted) layout(); });
  layout(); renderBar(); refresh();
})();
