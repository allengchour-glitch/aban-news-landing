/* Die Begleitung folgt dem Akkord des Liedes. Die zweite Taktvariante
   antwortet der ersten, der Schlussgriff lässt der letzten Note Platz. */
(function(g){
  'use strict';
  // Grundbass, Wechselbass, G, H, e. Daneben die Greiffinger und das
  // Stimmenpaar aus Grundton und Terz bzw. Septime und Terz.
  const griffe={
    C:  ['53 42 30 21 10','32010','ma'],
    D:  ['40 50 32 23 12','00132','ma'],
    Dm: ['40 50 32 23 11','00231','ma'],
    D7: ['40 50 32 21 12','00213','ma'],
    E:  ['60 52 31 20 10','02100','ia'],
    E7: ['60 52 31 23 10','02140','im'],
    Em: ['60 52 30 20 10','02000','ia'],
    F:  ['43 50 32 21 11','40321','ia'],
    G:  ['63 40 30 20 13','30004','im'],
    G7: ['63 40 30 20 11','30001','ma'],
    Am: ['50 42 32 21 10','02310','im'],
    A7: ['50 42 30 22 10','02030','im'],
    B7: ['52 62 32 24 12','22341','im']
  };
  // Zweite Lage auf den drei hohen Saiten. Bei G kommt in der ersten
  // Lage das D dazu, da der Dreiklang hier ohne Bass gespielt wird.
  const oben={
    C:['35 25 13','231'], D:['37 27 15','231'], Dm:['37 26 15','321'],
    D7:['37 27 18','123'], E:['34 25 14','132'], E7:['37 25 14','421'],
    Em:['34 25 13','231'], F:['35 26 15','132'], G:['37 28 17','132'],
    G7:['34 26 13','241'], Am:['35 25 15','123'], A7:['36 25 13','421'],
    B7:['38 27 15','421']
  };
  const unten=k=>k==='G'?['34 23 13','312']:[griffe[k][0].split(' ').slice(2).join(' '),griffe[k][1].slice(2)];
  const paar=tab=>[+tab[0],+tab.slice(1)];
  const bass=k=>paar(griffe[k][0].split(' ')[0]);
  const diskant=k=>unten(k)[0].split(' ').map(paar);

  const tipps={
    'finger-blaue-stunde':'Der Daumen zählt vier Viertel. Zupfe die hohe Stimme auf Eins, Zwei-e, Drei-und und Vier-e.',
    'finger-suedbahnhof':'Dämpfe die Bassachtel am Steg kurz ab. Lass die hohen Saiten im Zweiklang nachklingen.',
    'finger-zwei-ufer':'Folge zuerst nur den beiden Bassnoten. Steigt der Bass, geht der obere Finger auf eine tiefere Saite und umgekehrt.',
    'finger-nordlicht':'Zupfe die hohe e-Saite einmal auf Eins. Lass sie über alle vier Bassnoten klingen.',
    'finger-glasperlen':'Wechsle zwischen den drei hohen Saiten. Lass die Töne in dieser tiefen Lage wie kleine Glocken ineinanderklingen.',
    'finger-schattentanz':'Betone oben die Gruppen 3 + 3 + 2. Der Daumen spielt weiter gerade Viertel.',
    'harmonie-anker':'Halte die hohe Stimme über den zweiten Bassanschlag hinweg. Höre beim nächsten Akkord, wohin der obere Ton wandert.',
    'harmonie-dreiklang':'Spiele nur G, H und e. Wechsle auf Drei in die andere Lage und höre, welcher Ton jetzt unten liegt.',
    'harmonie-leittoene':'Höre die Terz über dem Bass. Beim Septakkord erklingt sie zusammen mit der kleinen Septime.',
    'harmonie-innenstimme':'Lass Bass und hohe e-Saite klingen. Hebe die Bewegung zwischen H und G leicht hervor.',
    'harmonie-nachtzug':'Ziehe den zweiten vollen Griff auf Zwei-a vor. Lass ihn über die Drei klingen.',
    'harmonie-bossa':'Halte den Bass auf Eins und Drei ruhig. Spiele die kurzen Akkordantworten leiser als den Daumen.'
  };
  const tipp=u=>tipps[u.id];

  // b und w spielt der Daumen. i, m und a liegen auf G, H und e.
  function form([tab,links],rollen){
    return Object.fromEntries(tab.split(' ').map((ton,i)=>{
      const finger=rollen[i];
      return [finger,{ton,paar:links[i]+('bw'.includes(finger)?'p':finger)}];
    }));
  }
  function takt(u,k,index,schluss=false){
    const anschlaege=[],antwort=index%2===1;
    const dreiklang=u.id==='harmonie-dreiklang',paarstimme=griffe[k][2];
    const grund=dreiklang?form(unten(k),'ima'):form(griffe[k],'bwima');
    const wechsel=dreiklang&&form(oben[k],'ima');
    function zupf(i,stimmen,pegel,dauer){
      const griff=wechsel&&((i>=8)!==antwort)?wechsel:grund;
      const toene=Array.from(stimmen,s=>griff[s]);
      const noten=[i,toene.map(t=>t.ton).join(' '),pegel,dauer];
      anschlaege.push({noten,satz:toene.map(t=>t.paar).join('')});
    }
    if(schluss)zupf(0,dreiklang?'ima':'bima',.84,16);
    else switch(u.id){
      case 'finger-blaue-stunde':
        for(const i of [0,4,8,12])zupf(i,i%8?'w':'b',.67,3);
        zupf(0,'a',.92,5);zupf(2,'i',.44,2);zupf(3,'m',.53,3);
        zupf(5,'a',.88,5);zupf(6,'m',.51,2);zupf(7,'i',.46,2);
        zupf(10,'a',.92,3);zupf(11,antwort?'i':'m',.52,3);
        zupf(13,'a',.89,3);zupf(14,antwort?'m':'i',.45,2);
        break;
      case 'finger-suedbahnhof':
        for(const i of [0,4,8,12])zupf(i,i%8?'w':'b',.8,2);
        zupf(0,'ma',.79,4);zupf(2,'i',.56,2);zupf(antwort?4:5,'ma',.74,4);
        zupf(7,'i',.52,2);zupf(antwort?9:10,'ia',.8,3);zupf(13,'ma',.74,2);
        break;
      case 'finger-zwei-ufer':{
        const hoch=antwort?'m':'a',tief=antwort?'i':'m';
        const steigt=+grund.w.ton[0]<+grund.b.ton[0];
        for(const i of [0,4,8,12]){
          zupf(i,i%8?'w':'b',.8,3);
          zupf(i,steigt===(i%8===0)?hoch:tief,.86,3);
          zupf(i+2,antwort?'a':'i',.43,2);
        }
        break;
      }
      case 'finger-nordlicht':
        zupf(0,'a',.97,16);
        for(const i of [0,4,8,12]){
          zupf(i,i%8?'w':'b',.72,3);
          zupf(i+2,antwort?'m':'i',.52,i===12?2:3);
          if(i<12)zupf(i+3,antwort?'i':'m',.45,3);
        }
        break;
      case 'finger-glasperlen':{
        const [von,nach]=antwort?['a','i']:['i','a'];
        zupf(0,'b',.74,7);zupf(0,von,.82,5);zupf(2,'m',.58,4);zupf(3,nach,.74,5);
        zupf(5,von,.68,5);zupf(6,'m',.54,5);zupf(8,'w',.68,7);zupf(8,nach,.83,5);
        zupf(10,von,.64,4);zupf(11,'m',.58,5);zupf(13,nach,.77,3);zupf(14,von,.6,2);
        break;
      }
      case 'finger-schattentanz':
        for(const i of [0,8]){
          zupf(i,'b',.73,3);zupf(i,antwort?'m':'a',.94,3);zupf(i+2,'i',.4,1);
          zupf(i+3,antwort?'a':'m',.9,3);zupf(i+4,'w',.67,3);zupf(i+5,'i',.4,1);
          zupf(i+6,antwort?'m':'a',.88,2);
        }
        break;
      case 'harmonie-anker':
        for(const i of [0,8]){
          zupf(i,'b',.91,4);zupf(i+2,'ima',.76,4);zupf(i+4,'w',.64,3);
          zupf(i+6,antwort?'m':'i',.53,1);
        }
        break;
      case 'harmonie-dreiklang':
        for(const i of [0,8]){
          const folge=i===0?'ima':'ami';
          zupf(i,'ima',.91,3);
          for(let j=0;j<3;j++)zupf(i+4+j,folge[j],j===0?.79:.64,3-j);
        }
        break;
      case 'harmonie-leittoene':
        for(const i of [0,8]){
          zupf(i,'b'+paarstimme,.9,4);zupf(i+4,paarstimme,.73,3);
          zupf(i+6,antwort?'w':'b',.59,1);
        }
        break;
      case 'harmonie-innenstimme':
        for(const i of [0,8]){
          zupf(i,'ba',.65,7);zupf(i,antwort?'i':'m',.88,5);
          zupf(i+4,antwort?'m':'i',.82,4);
        }
        break;
      case 'harmonie-nachtzug':
        zupf(0,'bima',.92,3);zupf(4,'ima',.62,2);zupf(7,'wima',.95,antwort?2:4);
        if(antwort)zupf(9,'i',.48,2);
        zupf(12,'im',.68,3);zupf(14,'a',.53,2);
        break;
      case 'harmonie-bossa':
        zupf(0,'b',.88,7);zupf(2,'ima',.68,2);zupf(6,'ima',.61,1);
        zupf(8,'w',.84,7);zupf(9,'ima',.71,2);zupf(antwort?13:12,'ima',.65,3);
        break;
      default:throw Error('Unbekannte Begleitung '+u.id);
    }
    anschlaege.sort((a,b)=>a.noten[0]-b.noten[0]);
    return {noten:anschlaege.map(a=>a.noten),satz:anschlaege.map(a=>a.satz)};
  }
  g.StudienBegleitung=Object.freeze({takt,bass,diskant,tipp});
})(globalThis);
