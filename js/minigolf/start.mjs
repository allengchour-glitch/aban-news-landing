import {spielen} from './spiel.mjs?v=dbd2e1d1355b';
const q=new URLSearchParams(location.search);
if(parent!==window&&q.has('panorama')){
 import('./stadt.mjs').then(m=>m.stadt()).catch(()=>parent.postMessage('stadt-fehler',location.origin));
}else{
 if(q.has('stadt')&&parent!==window)document.documentElement.classList.add('inStadt');
 spielen();
 document.getElementById("spiel").removeAttribute("inert");
}
