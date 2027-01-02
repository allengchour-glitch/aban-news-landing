/* Bewegungen von Mesh2Motion (Knochen pelvis, upperarm_l …) auf unsere 24 Knochen (Hips, LeftArm …) umrechnen.
   Braucht THREE r128. Aufruf: siehe bogen.cjs. Eine Bewegung dauert hier 2 bis 12 ms. */
(function (w) {
  "use strict";
  var NAME = {pelvis: "Hips", spine_01: "Spine02", spine_02: "Spine01", spine_03: "Spine", neck_01: "neck", head: "Head"}, NAECHSTER = {};
  [["l", "Left"], ["r", "Right"]].forEach(function (s) {
    var k = "_" + s[0], z = s[1];
    [["clavicle", "Shoulder"], ["upperarm", "Arm"], ["lowerarm", "ForeArm"], ["hand", "Hand"], ["thigh", "UpLeg"], ["calf", "Leg"], ["foot", "Foot"], ["ball", "ToeBase"]]
      .forEach(function (p) { NAME[p[0] + k] = z + p[1]; });
    NAECHSTER["upperarm" + k] = "lowerarm" + k; NAECHSTER["lowerarm" + k] = "hand" + k;
    NAECHSTER["thigh" + k] = "calf" + k; NAECHSTER["calf" + k] = "foot" + k;
  });

  // Grundstellung. Bei Figuren aus den Bindungsmatrizen: unsere Dateien sind mitten in der Bewegung gespeichert.
  function grundstellung(wurzel) {
    var o = {};
    wurzel.updateMatrixWorld(true);
    wurzel.traverse(function (n) {
      if (!n.isSkinnedMesh) return;
      n.skeleton.bones.forEach(function (b, i) {
        var p = new THREE.Vector3(), q = new THREE.Quaternion();
        n.skeleton.boneInverses[i].clone().invert().decompose(p, q, new THREE.Vector3()); o[b.name] = {p: p, q: q};
      });
    });
    if (!Object.keys(o).length) wurzel.traverse(function (n) {
      if (n.name) o[n.name] = {p: n.getWorldPosition(new THREE.Vector3()), q: n.getWorldQuaternion(new THREE.Quaternion())};
    });
    return o;
  }

  function knochen(wurzel) { var o = {}; wurzel.traverse(function (n) { if (n.name && !o[n.name]) o[n.name] = n; }); return o; }

  // clip: Bewegung des Spenders; sg/zg: Grundstellung von Spender und Ziel. Ergebnis: AnimationClip für das Ziel.
  function umrechnen(clip, spender, sg, ziel, zg, bilder) {
    bilder = bilder || 24;
    var S = knochen(spender), Z = knochen(ziel), mixer = new THREE.AnimationMixer(spender), lauf = mixer.clipAction(clip).play();
    var liste = Object.keys(NAME).filter(function (k) { return S[k] && sg[k] && Z[NAME[k]] && zg[NAME[k]]; });
    function tiefe(k) { var d = 0, o = Z[NAME[k]]; while (o) { d++; o = o.parent; } return d; }
    liste.sort(function (a, b) { return tiefe(a) - tiefe(b); });
    var ausgleich = {}, eltern = {}, werte = {}, welt = {};
    liste.forEach(function (k) {
      // Der Spender steht mit waagrechten Armen, unsere Figuren mit hängenden: Arm- und Beinrichtung angleichen.
      var c = NAECHSTER[k], q = ausgleich[k] = new THREE.Quaternion(), o = Z[NAME[k]].parent;
      if (c && sg[c]) q.setFromUnitVectors(zg[NAME[c]].p.clone().sub(zg[NAME[k]].p).normalize(), sg[c].p.clone().sub(sg[k].p).normalize());
      function gehoert(x) { return Z[NAME[x]] === o; }
      while (o && !liste.some(gehoert)) o = o.parent;
      eltern[k] = o ? liste.filter(gehoert)[0] : null;
    });
    ["l", "r"].forEach(function (s) { if (ausgleich["hand_" + s] && ausgleich["lowerarm_" + s]) ausgleich["hand_" + s].copy(ausgleich["lowerarm_" + s]); });
    var n = Math.max(2, Math.round(clip.duration * bilder) + 1), zeit = new Float32Array(n), ort = new Float32Array(n * 3);
    liste.forEach(function (k) { werte[k] = new Float32Array(n * 4); welt[k] = new THREE.Quaternion(); });
    ziel.updateMatrixWorld(true);
    // Bezogen auf die Figur selbst: Sie darf im Spiel stehen, gedreht und verkleinert sein, wie sie will.
    var hin = ziel.matrixWorld.clone().invert().multiply(Z.Hips.parent.matrixWorld), halterQ = new THREE.Quaternion();
    hin.decompose(new THREE.Vector3(), halterQ, new THREE.Vector3()); hin.invert();
    // Hüfthöhe aus der Beinlänge: In der Grundstellung sind die Beine mancher Figuren gebeugt, sonst ständen sie im Boden.
    var b = zg.LeftUpLeg.p, hoch = zg.Hips.p.y - b.y + b.distanceTo(zg.LeftLeg.p) + zg.LeftLeg.p.distanceTo(zg.LeftFoot.p) + Math.min(zg.LeftFoot.p.y, zg.RightFoot.p.y);
    var mass = hoch / sg.pelvis.p.y, mitte = new THREE.Vector3(0, hoch, 0), q = new THREE.Quaternion(), pi = new THREE.Quaternion(), v = new THREE.Vector3();
    for (var i = 0; i < n; i++) {
      zeit[i] = Math.min(clip.duration, i / bilder);
      mixer.setTime(Math.min(clip.duration - 1e-4, zeit[i])); spender.updateMatrixWorld(true);
      liste.forEach(function (k) {
        S[k].getWorldQuaternion(q).multiply(pi.copy(sg[k].q).invert()).multiply(ausgleich[k]).multiply(zg[NAME[k]].q);
        welt[k].copy(q);
        q.premultiply(pi.copy(eltern[k] ? welt[eltern[k]] : halterQ).invert()).normalize();
        var a = werte[k], o = i * 4;
        if (i && a[o - 4] * q.x + a[o - 3] * q.y + a[o - 2] * q.z + a[o - 1] * q.w < 0) q.set(-q.x, -q.y, -q.z, -q.w);
        q.toArray(a, o);
      });
      S.pelvis.getWorldPosition(v).sub(sg.pelvis.p).multiplyScalar(mass).add(mitte).applyMatrix4(hin).toArray(ort, i * 3);
    }
    lauf.stop(); mixer.uncacheRoot(spender);
    return new THREE.AnimationClip(clip.name, clip.duration, liste.map(function (k) {
      return new THREE.QuaternionKeyframeTrack(NAME[k] + ".quaternion", zeit, werte[k]);
    }).concat(new THREE.VectorKeyframeTrack("Hips.position", zeit, ort)));
  }

  w.Bewegungen = {grundstellung: grundstellung, umrechnen: umrechnen, NAME: NAME};
})(window);
