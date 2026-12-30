/* Live-site hero: woman's clip plays start to end, then the man's clip, and repeat */
(function () {
  var bg = document.querySelector('.live-hero .hero-bg');
  if (!bg) return;
  var sc = bg.querySelectorAll('.sc');
  if (sc.length !== 2) return;
  var v = [sc[0].querySelector('video'), sc[1].querySelector('video')];
  if (!v[0] || !v[1]) return;
  var cur = 0;
  bg.classList.add('seq');
  v.forEach(function (x, i) {
    x.loop = false;
    x.removeAttribute('loop');
    x.addEventListener('ended', function () { if (i === cur) show(1 - i); });
  });
  function show(i) {
    cur = i;
    sc[i].classList.add('on');
    sc[1 - i].classList.remove('on');
    try { v[i].currentTime = 0; } catch (e) {}
    var p = v[i].play();
    if (p && p.catch) p.catch(function () {});
  }
  v[1].pause();
  show(0);
})();
