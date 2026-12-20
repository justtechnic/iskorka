#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
add_download_tab.py — возвращает прежний iskorka.html из бэкапа и добавляет вкладку «Скачать».

  python3 add_download_tab.py                 # восстановить исходник + добавить вкладку
  python3 add_download_tab.py --keep          # не восстанавливать, только добавить вкладку
  python3 add_download_tab.py --file имя.html # восстановить из конкретного бэкапа
  python3 add_download_tab.py --revert        # убрать вкладку
  python3 add_download_tab.py --list          # показать все бэкапы
"""
import os, sys, glob, shutil, time

BASE = os.path.dirname(os.path.abspath(__file__))
CUR = os.path.join(BASE, 'iskorka.html')
A, B = '<!--IKDL-->', '<!--/IKDL-->'
NEW_MARKS = ['Студия сцены', 'iskorka_v2', 'class="grw']

BLOCK = A + r'''
<style>
#ikdl{position:fixed;inset:0;z-index:99999;display:none;font-family:-apple-system,BlinkMacSystemFont,"SF Pro Rounded","Segoe UI",Roboto,Arial,sans-serif;
--k-bg:#06120e;--k-bg2:#0a1f16;--k-sf:#0d2318;--k-sf2:#123020;--k-ln:#1e4634;--k-ln2:#2c6a4c;
--k-g:#3fae6a;--k-g2:#7fd67f;--k-gold:#ffc247;--k-gold2:#f0932b;--k-pink:#ff5d9e;--k-cyan:#38d6ff;--k-lime:#a3e635;
--k-tx:#e9f6ec;--k-mu:#93b3a1;--k-cream:#fdf6e6;color:var(--k-tx);line-height:1.5}
#ikdl.open{display:block}
#ikdl *{box-sizing:border-box}
#ikdl button{font:inherit;color:inherit;border:none;background:none;cursor:pointer}
#ikdl a{color:inherit;text-decoration:none}
#ikdl-bg{position:absolute;inset:0;background:radial-gradient(90% 70% at 20% 0%,#12402c,transparent 60%),radial-gradient(70% 60% at 90% 20%,#0e3a4a,transparent 62%),linear-gradient(170deg,var(--k-bg2),var(--k-bg))}
#ikdl-bg::after{content:"";position:absolute;inset:0;opacity:.06;mix-blend-mode:overlay;background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='140' height='140'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='3'/></filter><rect width='140' height='140' filter='url(%23n)'/></svg>")}
#ikdl-blob{position:absolute;width:56vw;height:56vw;left:-14vw;top:-18vw;border-radius:50%;filter:blur(90px);opacity:.42;mix-blend-mode:screen;background:radial-gradient(circle,var(--k-g),transparent 68%);animation:ikdlFloat 26s ease-in-out infinite}
@keyframes ikdlFloat{0%,100%{transform:translate3d(0,0,0)}50%{transform:translate3d(6vw,5vh,0) scale(1.12)}}
#ikdl-top{position:relative;z-index:2;display:flex;align-items:center;gap:12px;padding:14px clamp(14px,3vw,30px);
border-bottom:1px solid var(--k-ln);background:rgba(4,14,10,.72);backdrop-filter:blur(14px)}
#ikdl-top b{font-size:16px;font-weight:900;display:flex;align-items:center;gap:9px}
#ikdl-top b i{width:34px;height:34px;border-radius:11px;display:grid;place-items:center;font-style:normal;font-size:18px;background:linear-gradient(140deg,var(--k-g2),var(--k-g))}
#ikdl-sp{flex:1}
#ikdl-sound,#ikdl-close{width:36px;height:36px;border-radius:11px;display:grid;place-items:center;font-size:15px;background:var(--k-sf);border:1px solid var(--k-ln);transition:.18s}
#ikdl-sound:hover,#ikdl-close:hover{border-color:var(--k-g);transform:translateY(-1px)}
#ikdl-sound.off{opacity:.5}
#ikdl-body{position:relative;z-index:2;height:calc(100% - 63px);overflow-y:auto;padding:0 clamp(14px,3vw,30px) 60px;scrollbar-width:thin;scrollbar-color:var(--k-g) var(--k-bg2)}
#ikdl-body::-webkit-scrollbar{width:11px}
#ikdl-body::-webkit-scrollbar-track{background:var(--k-bg2)}
#ikdl-body::-webkit-scrollbar-thumb{background:linear-gradient(180deg,var(--k-g2),var(--k-g));border-radius:99px;border:3px solid var(--k-bg2)}
#ikdl-body::-webkit-scrollbar-thumb:hover{background:linear-gradient(180deg,var(--k-gold),var(--k-gold2))}
.ikdl-w{max-width:1120px;margin:0 auto}
.ikdl-hero{display:grid;grid-template-columns:1.1fr .9fr;gap:clamp(20px,4vw,48px);align-items:center;padding:44px 0 34px}
.ikdl-hero>*{opacity:0;transform:translateY(20px);animation:ikdlRise .75s cubic-bezier(.2,.8,.3,1) forwards}
.ikdl-hero>*:nth-child(2){animation-delay:.12s}
@keyframes ikdlRise{to{opacity:1;transform:none}}
.ikdl-ey{display:inline-flex;align-items:center;gap:8px;padding:6px 13px;border-radius:99px;font-size:11px;font-weight:800;letter-spacing:.5px;text-transform:uppercase;color:var(--k-g2);background:rgba(63,174,106,.12);border:1px solid rgba(63,174,106,.34)}
.ikdl-ey s{width:7px;height:7px;border-radius:50%;background:var(--k-lime);box-shadow:0 0 10px var(--k-lime);text-decoration:none;animation:ikdlPulse 2.2s ease-in-out infinite}
@keyframes ikdlPulse{0%,100%{opacity:1}50%{opacity:.4}}
#ikdl h1{font-size:clamp(28px,4.6vw,50px);line-height:1.05;font-weight:900;letter-spacing:-1.1px;margin:16px 0 14px}
#ikdl h2{font-size:clamp(21px,3vw,31px);font-weight:900;letter-spacing:-.6px;margin:10px 0 18px}
.ikdl-grad{background:linear-gradient(96deg,var(--k-gold),var(--k-pink) 48%,var(--k-g2));-webkit-background-clip:text;background-clip:text;color:transparent}
.ikdl-ld{color:var(--k-mu);font-weight:600;font-size:15px;max-width:52ch}
#ikdl-device{display:inline-flex;align-items:center;gap:9px;margin-top:18px;padding:8px 14px;border-radius:99px;background:var(--k-sf);border:1px solid var(--k-ln2);font-size:12.5px;font-weight:700}
#ikdl-device b{color:var(--k-gold)}
.ikdl-cta{display:inline-flex;align-items:center;justify-content:center;gap:8px;padding:14px 24px;border-radius:15px;font-weight:800;font-size:15px;color:#08170f;background:linear-gradient(135deg,var(--k-gold),var(--k-gold2));box-shadow:0 12px 28px rgba(240,147,43,.34),inset 0 1px 0 rgba(255,255,255,.4);transition:.18s}
.ikdl-cta:hover{transform:translateY(-2px);filter:brightness(1.07)}
.ikdl-cta.gh{color:var(--k-tx);background:var(--k-sf);border:1px solid var(--k-ln2);box-shadow:none}
.ikdl-cta.gr{color:#04140c;background:linear-gradient(135deg,var(--k-g2),var(--k-g));box-shadow:0 12px 28px rgba(63,174,106,.3)}
.ikdl-cta.sm{padding:10px 16px;font-size:13px;border-radius:12px}
.ikdl-btns{display:flex;gap:11px;flex-wrap:wrap;margin-top:22px}
.ikdl-stats{display:flex;gap:24px;flex-wrap:wrap;margin-top:26px;padding-top:20px;border-top:1px solid var(--k-ln)}
.ikdl-stats div b{display:block;font-size:22px;font-weight:900;background:linear-gradient(120deg,var(--k-g2),var(--k-gold));-webkit-background-clip:text;background-clip:text;color:transparent}
.ikdl-stats div span{font-size:11.5px;color:var(--k-mu);font-weight:700}
.ikdl-art{position:relative;display:grid;place-items:center;min-height:330px}
.ikdl-orb{position:relative;width:min(340px,80vw);aspect-ratio:1;border-radius:50%;display:grid;place-items:center;border:1px solid var(--k-ln2);
background:radial-gradient(circle at 38% 30%,rgba(63,174,106,.34),rgba(9,32,22,.9) 62%,rgba(4,14,10,.98));box-shadow:0 26px 66px rgba(0,0,0,.55);animation:ikdlBob 7s ease-in-out infinite}
@keyframes ikdlBob{0%,100%{transform:translateY(0)}50%{transform:translateY(-12px)}}
.ikdl-orb svg{width:78%;height:78%;filter:drop-shadow(0 18px 30px rgba(0,0,0,.5))}
.ikdl-brz{transform-origin:110px 172px;animation:ikdlBr 4.2s ease-in-out infinite}
@keyframes ikdlBr{0%,100%{transform:scale(1)}50%{transform:scale(1.03)}}
.ikdl-lid{transform-origin:center;animation:ikdlBl 6s infinite}
@keyframes ikdlBl{0%,92%,100%{transform:scaleY(0)}95%{transform:scaleY(1)}}
.ikdl-badge{position:absolute;display:flex;align-items:center;gap:7px;padding:8px 13px;border-radius:13px;font-size:12px;font-weight:800;background:linear-gradient(150deg,var(--k-sf2),var(--k-sf));border:1px solid var(--k-ln2);box-shadow:0 12px 30px rgba(0,0,0,.5)}
.ikdl-badge.b1{top:4%;right:-2%;color:var(--k-lime);animation:ikdlBob 6s ease-in-out infinite .4s}
.ikdl-badge.b2{bottom:10%;left:-4%;color:var(--k-cyan);animation:ikdlBob 7.5s ease-in-out infinite .9s}
.ikdl-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px}
.ikdl-card{padding:20px;border-radius:20px;background:linear-gradient(160deg,var(--k-sf2),var(--k-sf));border:1px solid var(--k-ln);transition:.28s}
.ikdl-card:hover{transform:translateY(-5px);border-color:var(--k-ca);box-shadow:0 20px 46px rgba(0,0,0,.5)}
.ikdl-card i{width:44px;height:44px;border-radius:14px;display:grid;place-items:center;font-size:21px;font-style:normal;margin-bottom:12px;background:rgba(255,255,255,.06);border:1px solid var(--k-ln2)}
.ikdl-card b{display:block;font-size:15.5px;font-weight:800}
.ikdl-card p{color:var(--k-mu);font-size:13px;font-weight:600;margin-top:7px}
.ikdl-inst{display:grid;grid-template-columns:1fr .8fr;gap:clamp(18px,3vw,36px);align-items:start;margin-top:16px}
.ikdl-tabs{display:flex;gap:7px;flex-wrap:wrap;margin-bottom:16px}
.ikdl-tab{padding:9px 14px;border-radius:12px;font-size:13px;font-weight:800;background:var(--k-sf);border:1px solid var(--k-ln);color:var(--k-mu);transition:.18s}
.ikdl-tab:hover{color:var(--k-tx);border-color:var(--k-ln2)}
.ikdl-tab[aria-selected=true]{color:#08170f;background:linear-gradient(135deg,var(--k-gold),var(--k-gold2));border-color:transparent}
.ikdl-panel{padding:22px;border-radius:22px;background:linear-gradient(160deg,var(--k-sf2),var(--k-sf));border:1px solid var(--k-ln);box-shadow:0 20px 50px rgba(0,0,0,.45)}
.ikdl-panel h3{font-size:17px;font-weight:900;margin-bottom:4px}
.ikdl-panel .sub{color:var(--k-mu);font-size:13px;font-weight:600;margin-bottom:16px}
.ikdl-steps{list-style:none;counter-reset:s;margin:0;padding:0}
.ikdl-steps li{counter-increment:s;position:relative;padding:0 0 17px 46px;font-size:13px;font-weight:600;color:var(--k-mu)}
.ikdl-steps li b{display:block;color:var(--k-tx);font-size:14px;font-weight:800;margin-bottom:2px}
.ikdl-steps li::before{content:counter(s);position:absolute;left:0;top:0;width:30px;height:30px;border-radius:10px;display:grid;place-items:center;font-weight:900;font-size:12.5px;color:#08170f;background:linear-gradient(140deg,var(--k-g2),var(--k-g))}
.ikdl-steps li::after{content:"";position:absolute;left:15px;top:32px;bottom:2px;width:2px;background:linear-gradient(180deg,var(--k-ln2),transparent)}
.ikdl-steps li:last-child{padding-bottom:0}
.ikdl-steps li:last-child::after{display:none}
.ikdl-note{display:flex;gap:9px;margin-top:16px;padding:12px 14px;border-radius:14px;font-size:12px;font-weight:600;background:rgba(56,214,255,.08);border:1px solid rgba(56,214,255,.28);color:#cfeeff}
.ikdl-mock{position:relative;display:grid;place-items:center;min-height:430px}
.ikdl-hint{position:absolute;top:-6px;left:50%;transform:translateX(-50%);padding:6px 13px;border-radius:99px;font-size:11px;font-weight:800;white-space:nowrap;background:linear-gradient(135deg,var(--k-pink),#d63f7f);color:#fff;z-index:3}
.ikdl-phone{width:238px;height:490px;border-radius:38px;padding:10px;background:linear-gradient(160deg,#1b3a2a,#0a1c13);border:1px solid var(--k-ln2);box-shadow:0 24px 60px rgba(0,0,0,.55);animation:ikdlBob 8s ease-in-out infinite}
.ikdl-scr{width:100%;height:100%;border-radius:29px;overflow:hidden;background:var(--k-bg);display:flex;flex-direction:column}
.ikdl-lap{width:100%;max-width:420px;animation:ikdlBob 9s ease-in-out infinite}
.ikdl-lap .ikdl-scr{border-radius:11px 11px 0 0;aspect-ratio:16/10;height:auto}
.ikdl-lap .lid2{padding:9px 9px 0;border-radius:16px 16px 0 0;background:linear-gradient(160deg,#1b3a2a,#0a1c13);border:1px solid var(--k-ln2);border-bottom:none}
.ikdl-lap .base{height:12px;border-radius:0 0 13px 13px;background:linear-gradient(180deg,#20402e,#0c1f15);border:1px solid var(--k-ln2);border-top:none}
.ikdl-mtop{display:flex;align-items:center;gap:5px;padding:12px 10px 8px;border-bottom:1px solid var(--k-ln);overflow:hidden}
.ikdl-mtop s{text-decoration:none;font-size:11px;font-weight:900;white-space:nowrap}
.ikdl-mchip{font-size:8.5px;font-weight:800;padding:3px 7px;border-radius:99px;background:var(--k-sf);border:1px solid var(--k-ln);color:var(--k-mu);white-space:nowrap}
.ikdl-mchip.on{color:var(--k-g2);border-color:rgba(63,174,106,.45)}
.ikdl-mchip.go{color:#2b1a00;background:linear-gradient(135deg,var(--k-gold),var(--k-gold2));border-color:transparent}
.ikdl-mscene{flex:1;display:grid;place-items:center;position:relative;background:radial-gradient(circle at 50% 40%,rgba(63,174,106,.16),transparent 62%)}
.ikdl-mscene svg{width:96px;height:96px}
.ikdl-mbub{position:absolute;bottom:8px;left:8px;right:8px;padding:7px 9px;border-radius:11px;font-size:9.5px;font-weight:700;text-align:center;min-height:30px;display:grid;place-items:center;background:linear-gradient(150deg,var(--k-sf2),var(--k-sf));border:1px solid var(--k-ln2)}
.ikdl-mlist{padding:8px 9px 10px;display:flex;flex-direction:column;gap:5px;border-top:1px solid var(--k-ln)}
.ikdl-mrow{display:flex;align-items:center;gap:7px;padding:5px 7px;border-radius:9px;background:var(--k-sf);border:1px solid var(--k-ln)}
.ikdl-mg{width:20px;height:20px;border-radius:6px;display:grid;place-items:center;font-size:10px;font-weight:900;color:#08130d;flex:0 0 auto}
.ikdl-mg.g5{background:linear-gradient(140deg,#a3e635,#3fae6a)}
.ikdl-mg.g4{background:linear-gradient(140deg,#7fe0ff,#38d6ff)}
.ikdl-mg.g3{background:linear-gradient(140deg,#ffd08a,#ffb020)}
.ikdl-ms{font-size:9.5px;font-weight:700;flex:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ikdl-share{display:grid;grid-template-columns:.85fr 1.15fr;gap:clamp(18px,3vw,36px);align-items:center;margin-top:16px}
.ikdl-qr{padding:22px;border-radius:24px;text-align:center;background:linear-gradient(160deg,var(--k-sf2),var(--k-sf));border:1px solid var(--k-ln)}
.ikdl-qrf{background:var(--k-cream);border-radius:18px;padding:12px;display:inline-block;margin-bottom:12px}
.ikdl-qrf img{width:184px;height:184px;display:block;image-rendering:pixelated;border-radius:6px}
.ikdl-qfb{width:184px;height:184px;display:grid;place-items:center;color:#0a1f16;font-weight:800;font-size:12px;padding:12px}
#ikdl-code{width:100%;background:#04100b;border:1px solid var(--k-ln2);color:var(--k-tx);border-radius:12px;padding:11px 13px;font-size:14px;font-weight:700;font-family:ui-monospace,Menlo,monospace}
#ikdl-code:focus{outline:none;border-color:var(--k-gold);box-shadow:0 0 0 3px rgba(255,194,71,.16)}
#ikdl-link{margin-top:11px;font-size:11px;color:var(--k-mu);font-weight:600;word-break:break-all;background:#04100b;border:1px solid var(--k-ln);border-radius:11px;padding:9px 11px;text-align:left}
.ikdl-list{list-style:none;margin:14px 0 0;padding:0;display:flex;flex-direction:column;gap:11px}
.ikdl-list li{display:flex;gap:12px;padding:14px 16px;border-radius:15px;background:linear-gradient(160deg,var(--k-sf2),var(--k-sf));border:1px solid var(--k-ln)}
.ikdl-list em{width:32px;height:32px;border-radius:10px;display:grid;place-items:center;font-style:normal;font-size:15px;flex:0 0 auto;background:rgba(255,93,158,.13);border:1px solid rgba(255,93,158,.32)}
.ikdl-list b{display:block;font-size:14px;font-weight:800}
.ikdl-list span{font-size:12.5px;color:var(--k-mu);font-weight:600}
.ikdl-acc{display:flex;flex-direction:column;gap:9px;margin-top:14px}
.ikdl-it{border-radius:15px;overflow:hidden;background:linear-gradient(160deg,var(--k-sf2),var(--k-sf));border:1px solid var(--k-ln)}
.ikdl-it>button{width:100%;display:flex;align-items:center;gap:12px;padding:15px 17px;text-align:left;font-size:14.5px;font-weight:800}
.ikdl-it>button s{flex:1;text-decoration:none}
.ikdl-it>button u{width:26px;height:26px;border-radius:8px;display:grid;place-items:center;font-size:12px;text-decoration:none;background:var(--k-bg2);border:1px solid var(--k-ln);transition:.26s}
.ikdl-it.open>button u{transform:rotate(180deg);background:var(--k-g);color:#04140c}
.ikdl-it div{max-height:0;overflow:hidden;transition:max-height .32s cubic-bezier(.3,.9,.3,1)}
.ikdl-it p{padding:0 17px 16px;color:var(--k-mu);font-size:13px;font-weight:600}
.ikdl-sec{padding:34px 0}
.ikdl-rv{opacity:0;transform:translateY(22px);transition:opacity .6s cubic-bezier(.2,.8,.3,1),transform .6s cubic-bezier(.2,.8,.3,1)}
.ikdl-rv.in{opacity:1;transform:none}
#ikdl-toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);z-index:100000;padding:12px 18px;border-radius:14px;font-size:13px;font-weight:800;background:linear-gradient(150deg,var(--k-sf2),var(--k-sf));border:1px solid var(--k-ln2);box-shadow:0 18px 44px rgba(0,0,0,.6);opacity:0;pointer-events:none;transition:.28s}
#ikdl-toast.on{opacity:1}
#ikdl-tab{display:inline-flex;align-items:center;gap:7px;padding:8px 14px;border-radius:12px;font-size:13px;font-weight:800;color:#08170f;background:linear-gradient(135deg,#ffc247,#f0932b);box-shadow:0 8px 20px rgba(240,147,43,.32);cursor:pointer;border:none;white-space:nowrap}
#ikdl-tab:hover{filter:brightness(1.07);transform:translateY(-1px)}
#ikdl-tab.ikdl-float{position:fixed;right:16px;bottom:16px;z-index:99998;padding:12px 18px;border-radius:99px}
@media(max-width:960px){.ikdl-hero,.ikdl-inst,.ikdl-share{grid-template-columns:1fr}.ikdl-art{order:-1;min-height:270px}.ikdl-mock{min-height:380px}}
@media(prefers-reduced-motion:reduce){#ikdl *{animation-duration:.001ms!important;transition-duration:.01ms!important}}
</style>
<div id="ikdl" role="dialog" aria-modal="true" aria-label="Скачать приложение">
<div id="ikdl-bg"><div id="ikdl-blob"></div></div>
<div id="ikdl-top"><b><i>🐼</i>Скачать Искорку</b><div id="ikdl-sp"></div>
<button id="ikdl-sound" type="button" aria-label="Звук">🔊</button>
<button id="ikdl-close" type="button" aria-label="Закрыть">✕</button></div>
<div id="ikdl-body"><div class="ikdl-w">
<div class="ikdl-hero">
<div>
<span class="ikdl-ey"><s></s>Бесплатно · без магазина приложений</span>
<h1>Панда, которая <span class="ikdl-grad">болеет за твои оценки</span> — в одном тапе от тебя</h1>
<p class="ikdl-ld">Искорка ставится прямо из браузера на телефон, планшет и компьютер. Иконка на рабочем столе, отдельное окно, оценки из МЭШ и общий дневник на всех устройствах.</p>
<div id="ikdl-device">🔎 Определяем устройство…</div>
<div class="ikdl-btns"><button class="ikdl-cta" id="ikdl-install" type="button">📲 Установить сейчас</button>
<button class="ikdl-cta gh" id="ikdl-toqr" type="button">Показать QR-код</button></div>
<div class="ikdl-stats"><div><b>10 сек</b><span>на установку</span></div><div><b>~1 МБ</b><span>места</span></div><div><b>5</b><span>платформ</span></div><div><b>0 ₽</b><span>навсегда</span></div></div>
</div>
<div class="ikdl-art"><div class="ikdl-orb" id="ikdl-orb">
<svg viewBox="0 0 220 224" role="img" aria-label="Панда Искорка">
<defs><radialGradient id="ikfw" cx="40%" cy="32%" r="78%"><stop offset="0" stop-color="#fffdf7"/><stop offset="1" stop-color="#e6ddca"/></radialGradient>
<linearGradient id="ikfb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2d352e"/><stop offset="1" stop-color="#0f130d"/></linearGradient>
<linearGradient id="iksg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffd97a"/><stop offset="1" stop-color="#f0932b"/></linearGradient></defs>
<ellipse cx="110" cy="208" rx="60" ry="9" fill="rgba(0,0,0,.42)"/>
<g class="ikdl-brz">
<ellipse cx="60" cy="154" rx="14" ry="28" fill="url(#ikfb)" transform="rotate(20 60 154)"/>
<ellipse cx="160" cy="154" rx="14" ry="28" fill="url(#ikfb)" transform="rotate(-20 160 154)"/>
<ellipse cx="110" cy="156" rx="54" ry="46" fill="url(#ikfw)"/>
<ellipse cx="84" cy="196" rx="18" ry="12" fill="url(#ikfb)"/><ellipse cx="136" cy="196" rx="18" ry="12" fill="url(#ikfb)"/>
<circle cx="70" cy="48" r="17" fill="url(#ikfb)"/><circle cx="150" cy="48" r="17" fill="url(#ikfb)"/>
<circle cx="110" cy="88" r="48" fill="url(#ikfw)"/>
<ellipse cx="88" cy="86" rx="13.5" ry="17.5" fill="url(#ikfb)" transform="rotate(-14 88 86)"/>
<ellipse cx="132" cy="86" rx="13.5" ry="17.5" fill="url(#ikfb)" transform="rotate(14 132 86)"/>
<circle cx="88" cy="84" r="6.8" fill="#fffdf7"/><circle cx="132" cy="84" r="6.8" fill="#fffdf7"/>
<circle cx="89.6" cy="85" r="3.5" fill="#0f130d"/><circle cx="130.4" cy="85" r="3.5" fill="#0f130d"/>
<circle cx="90.9" cy="83.4" r="1.3" fill="#fff"/><circle cx="131.7" cy="83.4" r="1.3" fill="#fff"/>
<rect class="ikdl-lid" x="80" y="77" width="17" height="14" rx="7" fill="url(#ikfb)"/>
<rect class="ikdl-lid" x="123" y="77" width="17" height="14" rx="7" fill="url(#ikfb)" style="animation-delay:.07s"/>
<circle cx="74" cy="101" r="7" fill="#ff5d9e" opacity=".34"/><circle cx="146" cy="101" r="7" fill="#ff5d9e" opacity=".34"/>
<path d="M104 97 q6 5 12 0 q-6 9 -12 0Z" fill="#0f130d"/>
<path d="M98 104 q12 14 24 0 q-12 6 -24 0Z" fill="#0f130d"/>
</g>
<path d="M182 32 l4.4 11 11 4.4 -11 4.4 -4.4 11 -4.4 -11 -11 -4.4 11 -4.4Z" fill="url(#iksg)"/>
</svg></div>
<div class="ikdl-badge b1">🎉 5 выше нормы!</div><div class="ikdl-badge b2">🏫 МЭШ подключён</div></div>
</div>
<div class="ikdl-sec ikdl-rv"><span class="ikdl-ey" style="color:var(--k-cyan);background:rgba(56,214,255,.1);border-color:rgba(56,214,255,.32)">Что внутри</span>
<h2>Не дневник, а <span class="ikdl-grad">группа поддержки</span></h2>
<div class="ikdl-cards">
<div class="ikdl-card" style="--k-ca:var(--k-lime)"><i>📈</i><b>Личная норма</b><p>Пятёрка по алгебре и пятёрка по русскому — разные события. Среднее считается по каждому предмету отдельно.</p></div>
<div class="ikdl-card" style="--k-ca:var(--k-pink)"><i>🐼</i><b>Живая панда</b><p>Прыгает от прорыва, грустит вместе с тобой при двойке и всегда поддерживает. Ни одного упрёка.</p></div>
<div class="ikdl-card" style="--k-ca:var(--k-gold)"><i>🏫</i><b>Оценки из МЭШ</b><p>Подключаешь дневник один раз — новые отметки прилетают сами. Ручной ввод тоже всегда на месте.</p></div>
<div class="ikdl-card" style="--k-ca:var(--k-cyan)"><i>☁️</i><b>Один код — все устройства</b><p>Телефон, планшет, ноутбук. Одинаковый код синхронизации — и дневник становится общим.</p></div>
</div></div>
<div class="ikdl-sec ikdl-rv" id="ikdl-instsec"><span class="ikdl-ey" style="color:var(--k-gold);background:rgba(255,194,71,.1);border-color:rgba(255,194,71,.34)">Установка</span>
<h2>Выбери устройство — <span class="ikdl-grad">покажем точные шаги</span></h2>
<div class="ikdl-inst"><div>
<div class="ikdl-tabs" id="ikdl-tabs" role="tablist">
<button class="ikdl-tab" type="button" data-os="ios" aria-selected="false">📱 iPhone / iPad</button>
<button class="ikdl-tab" type="button" data-os="android" aria-selected="false">🤖 Android</button>
<button class="ikdl-tab" type="button" data-os="windows" aria-selected="false">🪟 Windows</button>
<button class="ikdl-tab" type="button" data-os="macos" aria-selected="false">🍎 macOS</button>
<button class="ikdl-tab" type="button" data-os="linux" aria-selected="false">🐧 Linux</button>
</div><div class="ikdl-panel" id="ikdl-panel"></div></div>
<div class="ikdl-mock" id="ikdl-mock"></div></div></div>
<div class="ikdl-sec ikdl-rv" id="ikdl-qrsec"><span class="ikdl-ey" style="color:var(--k-pink);background:rgba(255,93,158,.1);border-color:rgba(255,93,158,.34)">Поделиться</span>
<h2>Один квадрат — <span class="ikdl-grad">и друг уже в Искорке</span></h2>
<div class="ikdl-share"><div class="ikdl-qr">
<div class="ikdl-qrf" id="ikdl-qrf"><img id="ikdl-qrimg" alt="QR-код"></div>
<input id="ikdl-code" type="text" value="panda-2026" maxlength="64" spellcheck="false" autocomplete="off" aria-label="Код синхронизации">
<div id="ikdl-link"></div>
<div class="ikdl-btns" style="margin-top:13px"><button class="ikdl-cta gr sm" id="ikdl-copy" type="button">📋 Скопировать ссылку</button>
<button class="ikdl-cta gh sm" id="ikdl-rand" type="button">🎲 Другой код</button></div></div>
<div><ul class="ikdl-list">
<li><em>1️⃣</em><div><b>Придумай код</b><span>Любая строка от 6 символов. Это ключ к дневнику: пароль и почта не нужны.</span></div></li>
<li><em>2️⃣</em><div><b>Покажи QR другу или себе на телефон</b><span>Камера открывает Искорку и сразу подставляет код.</span></div></li>
<li><em>3️⃣</em><div><b>Введи тот же код на компьютере</b><span>Кнопка ☁️ в шапке. Дневник, панда и прогресс станут общими.</span></div></li>
<li><em>4️⃣</em><div><b>Подключи МЭШ один раз</b><span>Дальше отметки прилетают сами на все устройства.</span></div></li>
</ul></div></div></div>
<div class="ikdl-sec ikdl-rv"><span class="ikdl-ey" style="color:var(--k-lime);background:rgba(163,230,53,.1);border-color:rgba(163,230,53,.32)">Вопросы</span>
<h2>Коротко о главном</h2><div class="ikdl-acc" id="ikdl-acc"></div></div>
</div></div>
<div id="ikdl-toast"></div>
</div>
<script>
(function(){
'use strict';
var D=document,panel=D.getElementById('ikdl'),body=D.getElementById('ikdl-body');
if(!panel)return;
var reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
var snd=true;try{snd=localStorage.getItem('ikdl_sound')!=='0';}catch(e){}
var ac=null;
function beep(kind){if(!snd)return;try{if(!ac)ac=new (window.AudioContext||window.webkitAudioContext)();
if(ac.state==='suspended')ac.resume();var f=kind==='ok'?[660,880,1180]:kind==='copy'?[720,980]:[520];
for(var i=0;i<f.length;i++){var o=ac.createOscillator(),g=ac.createGain(),t=ac.currentTime+i*.075;
o.type='triangle';o.frequency.setValueAtTime(f[i],t);g.gain.setValueAtTime(.0001,t);
g.gain.exponentialRampToValueAtTime(.09,t+.012);g.gain.exponentialRampToValueAtTime(.0001,t+.22);
o.connect(g);g.connect(ac.destination);o.start(t);o.stop(t+.24);}}catch(e){}}
function paintSnd(){var b=D.getElementById('ikdl-sound');b.textContent=snd?'🔊':'🔇';b.classList.toggle('off',!snd);}
D.getElementById('ikdl-sound').addEventListener('click',function(){snd=!snd;try{localStorage.setItem('ikdl_sound',snd?'1':'0');}catch(e){}paintSnd();if(snd)beep('copy');});
paintSnd();
var tt=null;
function toast(m){var el=D.getElementById('ikdl-toast');el.textContent=m;el.classList.add('on');
clearTimeout(tt);tt=setTimeout(function(){el.classList.remove('on');},2600);}
var lastFocus=null;
function open(){lastFocus=D.activeElement;panel.classList.add('open');D.body.style.overflow='hidden';
body.scrollTop=0;reveal();setTimeout(function(){D.getElementById('ikdl-close').focus();},60);}
function close(){panel.classList.remove('open');D.body.style.overflow='';if(lastFocus&&lastFocus.focus)lastFocus.focus();}
D.getElementById('ikdl-close').addEventListener('click',close);
D.addEventListener('keydown',function(e){if(e.key==='Escape'&&panel.classList.contains('open'))close();});
var host=D.querySelector('#topbar,.topbar,header,nav,#nav,.tabs,[role=tablist]');
var tab=D.createElement('button');tab.id='ikdl-tab';tab.type='button';tab.textContent='📲 Скачать';
if(host){host.appendChild(tab);}else{tab.className='ikdl-float';D.body.appendChild(tab);}
tab.addEventListener('click',open);
var ua=navigator.userAgent||'',pl=(navigator.userAgentData&&navigator.userAgentData.platform)||navigator.platform||'';
var isIPad=/Macintosh/.test(ua)&&navigator.maxTouchPoints>1;
var isIOS=/iPhone|iPad|iPod/.test(ua)||isIPad,isAndroid=/Android/.test(ua);
var isMac=!isIOS&&/Mac/.test(pl+ua),isWin=/Win/.test(pl+ua);
var isFF=/Firefox|FxiOS/.test(ua),isSaf=/Safari/.test(ua)&&!/Chrome|Chromium|CriOS|Edg|YaBrowser|OPR/.test(ua);
var osKey=isIOS?'ios':isAndroid?'android':isWin?'windows':isMac?'macos':'linux';
var osName={ios:'iPhone / iPad',android:'Android',windows:'Windows',macos:'macOS',linux:'Linux'}[osKey];
var brName=isFF?'Firefox':/YaBrowser/.test(ua)?'Яндекс Браузер':/Edg/.test(ua)?'Edge':isSaf?'Safari':'Chrome';
var alone=window.matchMedia('(display-mode: standalone)').matches||navigator.standalone===true;
D.getElementById('ikdl-device').innerHTML='🔎 Твоё устройство: <b>'+osName+'</b> · '+brName+(alone?' · уже приложение ✅':'');
var deferred=null;
window.addEventListener('beforeinstallprompt',function(e){e.preventDefault();deferred=e;paintBtn();});
window.addEventListener('appinstalled',function(){deferred=null;paintBtn();beep('ok');toast('Искорка установлена 🐼');});
function paintBtn(){var b=D.getElementById('ikdl-install');
b.textContent=alone?'✅ Уже установлено':deferred?'📲 Установить сейчас':'📖 Как установить';b.disabled=alone;}
function doInstall(){if(alone){toast('Ты уже в приложении 🐼');return;}
if(deferred){var d=deferred;deferred=null;try{d.prompt();}catch(e){showTab(osKey,true);paintBtn();return;}
d.userChoice.then(function(c){if(c&&c.outcome==='accepted')beep('ok');else showTab(osKey,true);paintBtn();}).catch(function(){showTab(osKey,true);paintBtn();});}
else{showTab(osKey,true);beep('tap');toast('Для '+osName+' установка вручную — шаги ниже');}}
D.getElementById('ikdl-install').addEventListener('click',doInstall);
paintBtn();
var DATA={
ios:{t:'iPhone и iPad',s:'Ставится через Safari — четыре тапа.',m:'phone',h:'Кнопка «Поделиться» в Safari',
st:[['Открой Искорку в Safari','Именно Safari: Chrome на iOS не умеет добавлять иконки на рабочий стол.'],
['Нажми «Поделиться»','Квадрат со стрелкой вверх — внизу на iPhone, вверху справа на iPad.'],
['Выбери «На экран „Домой“»','Прокрути список действий вниз, пункт с плюсом.'],
['Нажми «Добавить»','Панда появится на рабочем столе без адресной строки.']],
n:'Если пункта нет — прокрути список до конца или нажми «Изменить действия».'},
android:{t:'Android',s:'Chrome предложит установку сам.',m:'phone',h:'Chrome покажет окно установки',
st:[['Открой Искорку в Chrome','Подойдёт также Яндекс Браузер, Edge и Samsung Internet.'],
['Нажми «Установить сейчас»','Или меню ⋮ → «Установить приложение».'],
['Подтверди установку','Chrome спросит ещё раз — нажми «Установить».'],
['Готово','Иконка на рабочем столе и в списке приложений.']],
n:'Кнопка неактивна? Меню ⋮ → «Добавить на главный экран» — результат тот же.'},
windows:{t:'Windows',s:'Chrome или Edge поставят как обычную программу.',m:'lap',h:'Иконка установки в адресной строке',
st:[['Открой Искорку в Chrome или Edge','Оба браузера умеют ставить сайты как приложения.'],
['Нажми «Установить сейчас»','Или иконку ⊕ справа в адресной строке.'],
['Подтверди «Установить»','Приложение откроется отдельным окном без вкладок.'],
['Закрепи на панели задач','Правый клик по иконке внизу → «Закрепить».']],
n:'Удалить: меню ⋮ в окне приложения → «Удалить Искорку». Оценки останутся на сервере.'},
macos:{t:'macOS',s:'Chrome, Edge или Safari 17+ — на выбор.',m:'lap',h:'Safari: Файл → Добавить в Dock',
st:[['Открой Искорку в Chrome, Edge или Safari','Все три умеют делать из сайта приложение.'],
['Chrome / Edge: «Установить сейчас»','Или иконка установки в адресной строке справа.'],
['Safari: «Файл» → «Добавить в Dock»','Отдельное окно и иконка в Dock (macOS Sonoma и новее).'],
['Запусти из Launchpad или Dock','Браузер можно закрыть.']],
n:'В Safari пункт есть с macOS Sonoma. На старых версиях используй Chrome.'},
linux:{t:'Linux',s:'Chrome, Chromium, Edge и Brave ставят штатно.',m:'lap',h:'Меню → Установить Искорку',
st:[['Открой Искорку в Chrome / Chromium / Brave','Firefox пока не поддерживает установку веб-приложений.'],
['Нажми «Установить сейчас»','Или меню ⋮ → «Установить страницу как приложение».'],
['Подтверди','Появится отдельное окно и ярлык в меню приложений.'],
['Закрепи в док','Правый клик по иконке → «Добавить в избранное».']],
n:'Firefox не ставит PWA. Просто добавь закладку — сайт работает так же.'}};
function esc(s){return String(s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
function miniPanda(){return '<svg viewBox="0 0 220 224" aria-hidden="true"><g class="ikdl-brz">'+
'<ellipse cx="60" cy="154" rx="14" ry="28" fill="#171c15" transform="rotate(20 60 154)"/>'+
'<ellipse cx="160" cy="154" rx="14" ry="28" fill="#171c15" transform="rotate(-20 160 154)"/>'+
'<ellipse cx="110" cy="156" rx="54" ry="46" fill="#fdf6e6"/>'+
'<ellipse cx="84" cy="196" rx="18" ry="12" fill="#171c15"/><ellipse cx="136" cy="196" rx="18" ry="12" fill="#171c15"/>'+
'<circle cx="70" cy="48" r="17" fill="#171c15"/><circle cx="150" cy="48" r="17" fill="#171c15"/>'+
'<circle cx="110" cy="88" r="48" fill="#fdf6e6"/>'+
'<ellipse cx="88" cy="86" rx="13" ry="17" fill="#171c15" transform="rotate(-14 88 86)"/>'+
'<ellipse cx="132" cy="86" rx="13" ry="17" fill="#171c15" transform="rotate(14 132 86)"/>'+
'<circle cx="88" cy="84" r="6.4" fill="#fffdf7"/><circle cx="132" cy="84" r="6.4" fill="#fffdf7"/>'+
'<circle cx="89.6" cy="85" r="3.3" fill="#0f130d"/><circle cx="130.4" cy="85" r="3.3" fill="#0f130d"/>'+
'<circle cx="74" cy="101" r="7" fill="#ff5d9e" opacity=".34"/><circle cx="146" cy="101" r="7" fill="#ff5d9e" opacity=".34"/>'+
'<path d="M104 97 q6 5 12 0 q-6 9 -12 0Z" fill="#0f130d"/>'+
'<path d="M98 104 q12 14 24 0 q-12 6 -24 0Z" fill="#0f130d"/></g></svg>';}
var BUB=['Пятёрка по алгебре — выше нормы! 🚀','Четвёрка по русскому — ты растёшь 📈','Тройка? Бывает. Я рядом 💙','Из МЭШ пришли 3 новые оценки 🏫'];
var bt=null;
function mock(kind,hint){
var rows='<div class="ikdl-mrow"><span class="ikdl-mg g5">5</span><span class="ikdl-ms">Алгебра</span><span style="font-size:9px">🏫</span></div>'+
'<div class="ikdl-mrow"><span class="ikdl-mg g4">4</span><span class="ikdl-ms">Русский язык</span><span style="font-size:9px">🏫</span></div>'+
'<div class="ikdl-mrow"><span class="ikdl-mg g3">3</span><span class="ikdl-ms">Физика</span><span style="font-size:9px">✍️</span></div>';
var top='<div class="ikdl-mtop"><s>🐼 Искорка</s><span class="ikdl-mchip on">☁️ код</span><span class="ikdl-mchip">🏫 МЭШ</span><span class="ikdl-mchip go">+ Оценка</span></div>';
var sc='<div class="ikdl-mscene">'+miniPanda()+'<div class="ikdl-mbub" id="ikdl-bub">'+BUB[0]+'</div></div>';
var inner=top+sc+'<div class="ikdl-mlist">'+rows+'</div>';
var html=kind==='phone'?'<div class="ikdl-phone"><div class="ikdl-scr">'+inner+'</div></div>'
:'<div class="ikdl-lap"><div class="lid2"><div class="ikdl-scr">'+inner+'</div></div><div class="base"></div></div>';
D.getElementById('ikdl-mock').innerHTML='<div class="ikdl-hint">'+esc(hint)+'</div>'+html;
if(bt)clearInterval(bt);
if(!reduce){var i=0;bt=setInterval(function(){var e=D.getElementById('ikdl-bub');if(!e)return;
i=(i+1)%BUB.length;e.style.transition='opacity .25s';e.style.opacity='0';
setTimeout(function(){var x=D.getElementById('ikdl-bub');if(x){x.textContent=BUB[i];x.style.opacity='1';}},260);},3200);}}
function showTab(key,scroll){
var d=DATA[key];if(!d)return;
var tabs=D.querySelectorAll('#ikdl-tabs .ikdl-tab');
for(var i=0;i<tabs.length;i++)tabs[i].setAttribute('aria-selected',tabs[i].getAttribute('data-os')===key?'true':'false');
var h='<h3>'+esc(d.t)+'</h3><div class="sub">'+esc(d.s)+'</div><ol class="ikdl-steps">';
for(var j=0;j<d.st.length;j++)h+='<li><b>'+esc(d.st[j][0])+'</b>'+esc(d.st[j][1])+'</li>';
h+='</ol><div class="ikdl-note"><span>💡</span><span>'+esc(d.n)+'</span></div>';
h+='<div class="ikdl-btns"><button class="ikdl-cta sm" id="ikdl-install2" type="button">'+(deferred?'📲 Установить сейчас':'📖 Открыть Искорку')+'</button></div>';
D.getElementById('ikdl-panel').innerHTML=h;
mock(d.m,d.h);
D.getElementById('ikdl-install2').addEventListener('click',function(){
if(deferred)doInstall();else{window.open(location.origin+'/','_blank','noopener');toast('Открыли Искорку — следуй шагам выше');}});
if(scroll)D.getElementById('ikdl-instsec').scrollIntoView({behavior:reduce?'auto':'smooth',block:'start'});}
var tabs=D.querySelectorAll('#ikdl-tabs .ikdl-tab');
for(var i=0;i<tabs.length;i++)(function(b){b.addEventListener('click',function(){showTab(b.getAttribute('data-os'),false);beep('tap');});})(tabs[i]);
showTab(osKey,false);
function appCode(){try{var a=localStorage.getItem('iskorka_sync_code');if(a&&a.length>=6)return a;
var b=JSON.parse(localStorage.getItem('iskorka_sync_v1')||'{}');if(b&&b.key&&b.key.length>=6)return b.key;}catch(e){}return '';}
function code(){var v=(D.getElementById('ikdl-code').value||'').trim();return v.length>=6?v:'panda-2026';}
function link(){return location.origin+'/go/'+encodeURIComponent(code());}
function paintQr(){var l=link();D.getElementById('ikdl-link').textContent=l;
var f=D.getElementById('ikdl-qrf');f.innerHTML='<img id="ikdl-qrimg" alt="QR-код">';
var im=D.getElementById('ikdl-qrimg');
im.onerror=function(){im.onerror=function(){f.innerHTML='<div class="ikdl-qfb">QR недоступен.<br>Скопируй ссылку ниже 👇</div>';};
im.src=location.origin+'/api/qr?text='+encodeURIComponent(l);};
im.src=location.origin+'/api/pwa/qr?text='+encodeURIComponent(l);}
var pre=appCode();if(pre)D.getElementById('ikdl-code').value=pre;
var qt=null;
D.getElementById('ikdl-code').addEventListener('input',function(){clearTimeout(qt);qt=setTimeout(paintQr,320);});
D.getElementById('ikdl-rand').addEventListener('click',function(){var w=['panda','bambuk','iskra','sova','kot','lis'];
D.getElementById('ikdl-code').value=w[Math.floor(Math.random()*w.length)]+'-'+Math.floor(1000+Math.random()*9000);
paintQr();beep('copy');toast('Новый код готов 🎲');});
D.getElementById('ikdl-copy').addEventListener('click',function(){var l=link();
function ok(){beep('copy');toast('Ссылка скопирована 📋');}
function fb(){var t=D.createElement('textarea');t.value=l;t.style.position='fixed';t.style.opacity='0';
D.body.appendChild(t);t.select();try{D.execCommand('copy');ok();}catch(e){toast('Скопируй ссылку вручную');}D.body.removeChild(t);}
if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(l).then(ok).catch(fb);else fb();});
D.getElementById('ikdl-toqr').addEventListener('click',function(){D.getElementById('ikdl-qrsec').scrollIntoView({behavior:reduce?'auto':'smooth',block:'start'});});
paintQr();
var FAQ=[['Это правда бесплатно?','Да. Искорка — школьный проект: без подписок, покупок и рекламы. Установка не требует аккаунта в магазине приложений.'],
['Нужен ли интернет?','Да. Оценки, синхронизация и МЭШ работают онлайн — приложение всегда показывает свежие данные с сервера.'],
['Пароль от МЭШ нужен?','Никогда. Для автоимпорта используется только твой собственный токен дневника, который ты сам вставляешь в настройках.'],
['Сколько места займёт?','Около мегабайта: это ярлык на сайт с собственным окном и иконкой, а не тяжёлая программа.'],
['Как удалить?','На телефоне — долгое нажатие на иконку → «Удалить». На компьютере — меню ⋮ в окне приложения → «Удалить Искорку». Оценки останутся на сервере.']];
(function(){var acc=D.getElementById('ikdl-acc');
for(var i=0;i<FAQ.length;i++)(function(f){var it=D.createElement('div');it.className='ikdl-it';
it.innerHTML='<button type="button" aria-expanded="false"><s>'+esc(f[0])+'</s><u>▾</u></button><div><p>'+esc(f[1])+'</p></div>';
var b=it.querySelector('button'),d=it.querySelector('div');
b.addEventListener('click',function(){var o=it.classList.toggle('open');b.setAttribute('aria-expanded',o?'true':'false');
d.style.maxHeight=o?(d.scrollHeight+'px'):'0px';if(o)beep('tap');});
acc.appendChild(it);})(FAQ[i]);})();
var io=null;
function reveal(){var els=D.querySelectorAll('#ikdl .ikdl-rv');
if(!('IntersectionObserver' in window)){for(var i=0;i<els.length;i++)els[i].classList.add('in');return;}
if(io)io.disconnect();
io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}});},
{root:body,threshold:.08,rootMargin:'0px 0px -30px 0px'});
for(var j=0;j<els.length;j++)els[j].classList.add('in')&&0,io.observe(els[j]);}
body.addEventListener('scroll',function(){if(reduce)return;var y=body.scrollTop;
var o=D.getElementById('ikdl-orb');if(o&&y<800)o.style.transform='translateY('+(y*.06).toFixed(1)+'px)';
var bl=D.getElementById('ikdl-blob');if(bl&&y<1200)bl.style.transform='translateY('+(y*.12).toFixed(1)+'px)';},{passive:true});
window.addEventListener('resize',function(){var op=D.querySelector('#ikdl .ikdl-it.open');
if(op){var d=op.querySelector('div');d.style.maxHeight=d.scrollHeight+'px';}});
window.ikorkaOpenDownload=open;
})();
</script>
''' + B

def list_backups():
    out = []
    for p in glob.glob(os.path.join(BASE, '*.html')):
        if os.path.abspath(p) == os.path.abspath(CUR):
            continue
        try:
            s = open(p, encoding='utf-8', errors='ignore').read()
        except Exception:
            continue
        if '</html>' not in s:
            continue
        fresh = any(m in s for m in NEW_MARKS)
        out.append((os.path.getmtime(p), os.path.getsize(p), os.path.basename(p), fresh))
    out.sort(reverse=True)
    return out

def pick():
    clean = [r for r in list_backups() if not r[3]]
    return clean[0][2] if clean else None

def revert():
    s = open(CUR, encoding='utf-8').read()
    if A not in s:
        print('ℹ️ Вкладки «Скачать» в файле нет')
        return
    i, j = s.index(A), s.index(B) + len(B)
    open(CUR, 'w', encoding='utf-8').write(s[:i] + s[j:])
    print('✅ Вкладка «Скачать» удалена, остальное не тронуто')

def inject():
    s = open(CUR, encoding='utf-8').read()
    if A in s:
        print('ℹ️ Вкладка «Скачать» уже добавлена')
        return
    if '</body>' not in s:
        print('❌ В файле нет </body> — не могу вставить блок')
        sys.exit(1)
    s = s.replace('</body>', BLOCK + '\n</body>', 1)
    open(CUR, 'w', encoding='utf-8').write(s)
    print('✅ Добавлена вкладка «📲 Скачать» в шапку + панель с описанием, показом и установкой')

def main():
    args = sys.argv[1:]
    if '--list' in args:
        rows = list_backups()
        if not rows:
            print('Бэкапов .html не найдено')
        for m, sz, name, fresh in rows:
            print(('НОВАЯ ВЕРСИЯ ' if fresh else 'исходник     '),
                  time.strftime('%d.%m %H:%M', time.localtime(m)), str(sz).rjust(7), name)
        return
    if '--revert' in args:
        revert(); return
    if '--keep' not in args:
        src = None
        if '--file' in args:
            src = args[args.index('--file') + 1]
        else:
            src = pick()
        if not src:
            print('❌ Не нашёл бэкап исходной версии. Посмотри список:')
            print('   python3 add_download_tab.py --list')
            print('   затем: python3 add_download_tab.py --file имя.html')
            sys.exit(1)
        path = os.path.join(BASE, src)
        shutil.copy2(CUR, CUR + '.before_tab')
        shutil.copy2(path, CUR)
        print('↩️  Восстановлен исходный файл из:', src, '(' + str(os.path.getsize(path)) + ' байт)')
        print('   текущая версия сохранена в iskorka.html.before_tab')
    inject()
    print()
    print('▶️  python3 iskorka_server.py   →   http://127.0.0.1:8000')
    print('   В шапке появится кнопка «📲 Скачать». Обновите страницу Cmd+Shift+R.')

if __name__ == '__main__':
    main()
