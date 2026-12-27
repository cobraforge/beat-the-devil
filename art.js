// art.js — the sculpted art: loading it, and drawing cells of it.
// Everything here was modelled, lit and simulated offline (dev/forge) and is
// drawn as pictures. The game draws its own shapes wherever a sheet has not
// arrived, so it plays the same with none of this; a level looks once, as it
// starts, at what has loaded, and keeps to that.
window.BTD_ART = (function(){
"use strict";
var V = 1;                                   // bump when a sheet is re-baked
// name: [columns, cells]; the cell size is the picture's own, divided up
var SHEETS = {
  pit: [1, 1], pitnear: [1, 1], pitglow: [2, 2],
  flame: [9, 36], lick: [9, 18], heart: [1, 1], breath: [6, 30], jet: [4, 16], blast: [5, 20],
  devil: [1, 1], jaw: [4, 7], maw: [4, 7], eyes: [2, 2], devilburn: [1, 1], bust: [1, 1], bustburn: [1, 1],
  dungeon: [1, 1], dungeonglow: [1, 1], fork: [1, 1], cage: [1, 1], point: [1, 1],
  w_back: [1, 1], w_front: [1, 1], w_upper: [1, 1], w_fore: [1, 1], w_fist: [1, 1], w_lamp: [1, 1], w_shutter: [1, 1], w_ball: [1, 1], w_helm: [1, 1], w_pauldron: [1, 1],
  k_body: [1, 1], k_helm: [1, 1], k_thigh: [1, 1], k_shin: [1, 1], k_boot: [1, 1], k_trident: [1, 1], k_xbow: [1, 1],
  g_frame: [1, 1], g_leaf: [1, 1], g_clouds: [1, 1],
  hand: [4, 16], handfire: [4, 16], handburn: [1, 1], arm: [1, 1], armfire: [1, 1], armburn: [1, 1]
};
// what each part of the game needs, in the order it is fetched
var GROUPS = {
  pit: ['pit', 'pitnear', 'pitglow'],
  fire: ['flame', 'breath', 'jet', 'blast', 'fork', 'lick', 'heart'],
  devil: ['devil', 'jaw', 'maw', 'eyes', 'bust', 'devilburn', 'bustburn', 'hand', 'handfire', 'arm', 'armfire', 'handburn', 'armburn', 'point'],
  dungeon: ['dungeon', 'dungeonglow', 'cage', 'w_back', 'w_front', 'w_upper', 'w_fore', 'w_fist', 'w_lamp', 'w_shutter', 'w_ball', 'w_helm', 'w_pauldron',
            'k_body', 'k_helm', 'k_thigh', 'k_shin', 'k_boot', 'k_trident', 'k_xbow', 'g_frame', 'g_leaf', 'g_clouds']
};
var NEED = { 1: ['pit', 'fire', 'devil'], 2: ['pit', 'fire', 'dungeon'] };
var img = {}, on = {}, off = /[?&]noart\b/.test(location.search), began = performance.now(), settled = false;
function load(name){
  if (img[name]) return img[name].p;
  var e = img[name] = { im: null, ok: false, cols: SHEETS[name][0], n: SHEETS[name][1], cw: 0, ch: 0, warm: false };
  // The file having come is what counts. decode() only spares the first draw a
  // wait, and a busy phone refuses it now and then for a picture that is fine.
  function fetchIt(tries){
    return new Promise(function(res){
      var im = new Image(); im.decoding = 'async';
      im.onload = function(){ res(im); };
      im.onerror = function(){ if (tries > 1) setTimeout(function(){ fetchIt(tries - 1).then(res); }, 600); else res(null); };
      im.src = 'art/' + name + '.webp?v=' + V;
    });
  }
  return e.p = fetchIt(2).then(function(im){
    if (!im) return;                          // not there: the drawn version stands in
    e.im = im; e.cw = im.naturalWidth / e.cols; e.ch = im.naturalHeight / Math.ceil(e.n / e.cols);
    return (im.decode ? im.decode() : Promise.resolve()).catch(function(){}).then(function(){ e.ok = true; });
  });
}
function loadGroup(g){ return Promise.all(GROUPS[g].map(load)); }
function here(g){ return GROUPS[g].every(function(n){ return img[n] && img[n].ok; }); }
return {
  // everything, a group at a time, the first thing seen first; each() as every group comes
  load: function(each){
    if (off) return Promise.resolve();
    return Object.keys(GROUPS).reduce(function(p, g){ return p.then(function(){ return loadGroup(g); }).then(each); }, Promise.resolve()).then(function(){ settled = true; });
  },
  // still on its way, and worth waiting for in the dark rather than showing one thing and then another
  coming: function(g){ return !off && !settled && !on[g] && performance.now() - began < 4000; },
  // look at what has come; called when nothing is on screen to change under the
  // player. A level is all of a piece: if any of what it needs is missing, it
  // is drawn the old way throughout rather than half and half.
  latch: function(level){
    if (off) return;
    var all = !level || NEED[level].every(here);
    Object.keys(GROUPS).forEach(function(g){ on[g] = level ? all && here(g) : here(g); });
  },
  has: function(g){ return on[g] === true; },
  // settles when a level's art is here, or has failed, or has been waited for long enough
  soon: function(level, ms){
    if (off || NEED[level].every(here)) return null;
    return Promise.race([Promise.all(NEED[level].map(loadGroup)), new Promise(function(r){ setTimeout(r, ms); })]);
  },
  done: function(){ return off || settled; },
  // a sheet's first use uploads it to the GPU; done early, a pixel at a time, it is not a hitch in the fight
  warm: function(ctx){
    for (var n in img) if (img[n].ok && !img[n].warm){
      img[n].warm = true;
      ctx.save(); ctx.globalAlpha = 0.004; ctx.drawImage(img[n].im, 0, 0, 1, 1); ctx.restore();
      return;
    }
  },
  // cell i of a sheet into x, y, w, h
  cell: function(ctx, name, i, x, y, w, h){
    var e = img[name], c = i % e.cols, r = (i / e.cols) | 0;
    var b = e.n > 1 ? 1 : 0;                  // a cell among others is read a pixel in, so its neighbours never bleed over
    ctx.drawImage(e.im, c * e.cw + b, r * e.ch + b, e.cw - 2 * b, e.ch - 2 * b, x, y, w, h);
  },
  // part of cell i (u0..u1 across, v0..v1 down, in 0..1)
  part: function(ctx, name, i, u0, v0, u1, v1, x, y, w, h){
    var e = img[name], c = i % e.cols, r = (i / e.cols) | 0;
    ctx.drawImage(e.im, (c + u0) * e.cw, (r + v0) * e.ch, (u1 - u0) * e.cw, (v1 - v0) * e.ch, x, y, w, h);
  }
};
})();
