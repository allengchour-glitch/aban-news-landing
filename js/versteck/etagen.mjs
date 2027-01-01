// Die beiden Treppen liegen punktsymmetrisch. Positive Tiefe führt nach oben.
export const hoehe=3.2;
export function lauf(x,z){
  const u=Math.abs(x),t=z*Math.sign(x);
  return u>5.5 && u<7.5 && t>1.5 && t<5.5 ? Math.sign(x) : 0;
}
export function stufe(p){
  return lauf(p.x,p.z) ? (Math.abs(p.z)-1.5)/4 : p.og||0;
}
export function gleich(a,b){
  return (a.og||0)===(b.og||0) || !!(lauf(a.x,a.z) && lauf(a.x,a.z)===lauf(b.x,b.z));
}
export function treppenhaus(x,z){
  const u=Math.abs(x),t=z*Math.sign(x);
  return u>=4 && u<=9 && t>=1 && t<=6;
}
export function geländer(x,z){
  return treppenhaus(x,z) && [5,8].includes(Math.abs(x)) && Math.abs(z)>=2 && Math.abs(z)<=5;
}
// Nur vom jeweiligen Absatz einsteigen. Auf der Treppe jederzeit umdrehen.
export function eintritt(p,x,z){
  if(!lauf(x,z)||lauf(p.x,p.z))return true;
  return p.og ? Math.abs(z)>3.5 : Math.abs(z)<3.5;
}
