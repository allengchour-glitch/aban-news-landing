import {spielen} from './spiel.mjs?v=e5b23a9f4f6f';
const q=new URLSearchParams(location.search);
if(parent!==window&&q.has('panorama')){
 import('./stadt.mjs').then(m=>m.stadt()).catch(()=>parent.postMessage('stadt-fehler',location.origin));
}else{
 if(q.has('stadt')&&parent!==window)document.documentElement.classList.add('inStadt');
 spielen();
 document.getElementById("spiel").removeAttribute("inert");
}
