/* aban:kleine-modelle. Vom Seitenbau angehängt, siehe tools/modelle_klein/README.md.
   Zu den Modellen der Liste liegt unter /models/klein/ eine gepackte Fassung. Der Lader holt
   zuerst diese und bei einem Ladefehler das Original. ?grosseModelle schaltet den Umweg ab. */
(function () {
  "use strict";
  /*ENTPACKER*/
  var G = window.THREE && window.THREE.GLTFLoader, L = {/*LISTE*/};
  if (!G || /[?&]grosseModelle\b/.test(location.search)) return;
  var laden = G.prototype.load, lesen = G.prototype.parse;

  // Adresse der kleinen Fassung, sonst unverändert. Auch für Seiten, die selbst per fetch laden.
  G.klein = function (url) {
    var m = /^(?:https?:\/\/[^\/]+)?\/?models\/([\w-]+)\.glb$/.exec(url);
    return m && Object.prototype.hasOwnProperty.call(L, m[1]) ? "/models/klein/" + m[1] + ".glb?v=" + L[m[1]] : url;
  };
  G.kleineModelle = L;

  G.prototype.parse = function () {
    if (!this.meshoptDecoder) this.setMeshoptDecoder(MeshoptDecoder);
    return lesen.apply(this, arguments);
  };

  G.prototype.load = function (url, ok, fort, fehl) {
    var s = this, k = s.path ? url : G.klein(url), da = false;
    if (k === url) return laden.call(s, url, ok, fort, fehl);
    return laden.call(s, k, function (g) { da = true; if (ok) ok(g); }, fort, function (e) {
      // Nur das Laden wiederholen, nie einen Fehler aus dem Spielcode.
      if (da) { if (fehl) fehl(e); } else laden.call(s, url, ok, fort, fehl);
    });
  };
})();
