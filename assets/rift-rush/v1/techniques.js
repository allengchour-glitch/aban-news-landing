// Down + technique 1/2, then airborne technique 1/2. Each entry owns its move
// description and activation. Movement, hit detection and timing live in Cast.
const Techniques=(()=>{
  const move=(name,info,cast)=>({name,info,cast});
  const book={
    kuro:[
      move('Funkenkette','Gleite vor und verbinde drei schnelle Faustschläge.',t=>t.flurry('jab',3,146,7)),
      move('Himmelsriss','Markiere den Boden für einen senkrechten Blitz.',t=>t.column('bolt')),
      move('Blitzsprung','Schieße zum Ziel und pralle nach oben ab.',t=>t.pounce('kick',510,20,-770)),
      move('Lichtbogen','Lass einen Blitz zum nächsten Gegner überspringen.',t=>t.chain(560,2,17))
    ],
    ryujin:[
      move('Nachglut','Ein verzögerter Schnitt folgt dem ersten Hieb.',t=>t.quickdraw(228,2)),
      move('Feuerpfad','Entfache vor dir eine Feuerwand aus vier Säulen.',t=>t.ridge('fire')),
      move('Aschespirale','Wirble schräg abwärts und reiße Ziele zum Boden.',t=>t.whirl('down',540)),
      move('Glutregen','Lass fünf Feuersplitter schräg nach unten fliegen.',t=>t.shower('flame',5,7,280))
    ],
    sora:[
      move('Löwenpranke','Ziehe Gegner heran und treibe sie mit der Faust zurück.',t=>t.vortex('push',174)),
      move('Sonnenkranz','Zwei Lichtscheiben schließen dein Ziel von beiden Seiten ein.',t=>t.pincer('ring',235,10)),
      move('Wolkentritt','Tritt dein Ziel nach unten und springe erneut ab.',t=>t.pounce('kick',332,22,-940)),
      move('Goldener Bogen','Ein gebündelter Lichtstoß trägt dich rückwärts.',t=>t.volley('orb',1,990,21,670))
    ],
    vex:[
      move('Spiegelfluch','Ein Schatten greift von der anderen Seite des Ziels an.',t=>t.echo('punch',false)),
      move('Ereignishorizont','Ein Sog am Zielort explodiert nach drei Pulsen.',t=>t.well('pull')),
      move('Raumbruch','Falle durch ein Portal und schleudere dein Ziel hoch.',t=>t.fold('below')),
      move('Dunkelnetz','Drei Schattenkerne kreisen von außen auf dein Ziel zu.',t=>t.orbit('orb',3,6))
    ],
    ren:[
      move('Klingenflucht','Springe rückwärts und wirf zwei Klingen nach vorn.',t=>t.retreat('wave',2,10)),
      move('Scherenwind','Zwei Windklingen schneiden von beiden Seiten ins Ziel.',t=>t.pincer('wave',320,11)),
      move('Schwalbenflug','Schneide quer durch die Luft. Ein Treffer erneuert den Luftdash.',t=>t.flyby(480,'refresh')),
      move('Laubschauer','Lass Windklingen über der Zielposition regnen.',t=>t.rain('wave',5,9))
    ],
    yuki:[
      move('Wintermantel','Zerbrich Geschosse um dich und friere nahe Gegner ein.',t=>t.mirror('frost')),
      move('Eisgrat','Treib eine Kette aus Eiszacken vor dir in die Höhe.',t=>t.ridge('ice')),
      move('Schneestufe','Stoße einen Frostring aus und gewinne erneut Höhe.',t=>t.spring('ice')),
      move('Polarspeer','Schleudere einen Eisspeer geradlinig durch dein Ziel.',t=>t.lance('ice',720,16))
    ],
    onyx:[
      move('Bruchlinie','Schmettere beide Fäuste auf den Boden und sprenge Plattformen.',t=>t.quake(207,2,20)),
      move('Magmaquelle','Lava bricht dreimal an der markierten Stelle aus.',t=>t.well('fire')),
      move('Erdrutsch','Stürze durch Plattformen und zerschlage den Boden darunter.',t=>t.plunge('crush')),
      move('Lavabrocken','Schleudere einen glühenden Brocken nach unten.',t=>t.volley('flame',1,690,20,160))
    ],
    mika:[
      move('Rosentango','Vier steigende Tritte beenden die Folge mit einem hohen Kick.',t=>t.flurry('kick',4,128,5)),
      move('Dornenfalle','Hinterlasse eine Blüte, die bei Berührung explodiert.',t=>t.trap('bloom')),
      move('Lotosfeder','Federe vom Gegner ab und erneuere deinen Luftdash.',t=>t.pounce('spin',412,18,-620,true)),
      move('Blütenkarussell','Blütensterne fliegen auf das Zentrum des Rings zu.',t=>t.orbit('star',5,4))
    ],
    raiko:[
      move('Doppelimpuls','Lade beim Vorstoß zwei schwere Plasmaschläge auf.',t=>t.flurry('punch',2,186,11)),
      move('Stromschiene','Durchbohre eine gerade Linie mit einem Plasmablitz.',t=>t.lance('rail',930,21)),
      move('Kurzschluss','Sause durch das Ziel und jage einen Funken hinterher.',t=>t.flyby(390,'echo')),
      move('Dreiphasenstoß','Feuere drei Blitze im Fächer und weiche zurück.',t=>t.volley('bolt',3,1220,8,510))
    ],
    nami:[
      move('Strudel','Sammle nahe Gegner und wirble sie nach oben.',t=>t.vortex('lift',211)),
      move('Gezeitenring','Ein breiter Ring spaltet sich am Ziel in zwei Wellen.',t=>t.bloom('wave')),
      move('Rückstrom','Hebe mit einer Fontäne ab und stoße Gegner fort.',t=>t.spring('wave')),
      move('Wasserfall','Lass die Flut senkrecht auf den Boden prallen.',t=>t.column('water'))
    ],
    akari:[
      move('Fuchstanz','Täusche einen Rückzug vor und zünde drei Feuerfunken.',t=>t.retreat('flame',3,7)),
      move('Glutfalle','Lege einen Feuerring, der beim Betreten hochschlägt.',t=>t.trap('fire')),
      move('Glutsturz','Krach auf die nächste Plattform und verteile Feuerfunken.',t=>t.plunge('fire')),
      move('Seelenfeuer','Ein Flammenkern platzt in zwei suchende Irrlichter.',t=>t.bloom('flame'))
    ],
    zero:[
      move('Rücksprung','Schneide zweimal blitzschnell durch dieselbe Linie.',t=>t.dashReturn(304)),
      move('Sperrzone','Platziere ein Energiefeld, das Gegner festhält.',t=>t.well('bind')),
      move('Phasensprung','Ziehe eine Schnittlinie quer durch dein Ziel.',t=>t.flyby(565,'slice')),
      move('Rasterbruch','Ein schräger Laser trifft alle Gegner in seiner Bahn.',t=>t.lance('diagonal',860,21))
    ],
    wukong:[
      move('Stabkarussell','Wirble den Stab im weiten Kreis um dich herum.',t=>t.whirl('circle',244)),
      move('Trugbild','Eine Kopie deines Stabs schleudert das Ziel in die Luft.',t=>t.echo('heavy',true)),
      move('Wolkensprung','Stoße dich am Boden ab und erhalte einen Luftsprung.',t=>t.plunge('bounce')),
      move('Himmelsfrucht','Lass abwechselnd goldene Sterne auf das Ziel fallen.',t=>t.rain('star',4,9))
    ],
    anubis:[
      move('Opfergabe','Eine Berührung heilt dich und entzieht dem Ziel Kraft.',t=>t.siphon(163)),
      move('Seelensiegel','Markiere alle Gegner für eine verzögerte Explosion.',t=>t.markAll('soul')),
      move('Totenschritt','Gleite durch dein Ziel und heile dich bei einem Treffer.',t=>t.flyby(320,'drain')),
      move('Wüstenstrahl','Schieße einen Seelenstrahl in Richtung deines Ziels.',t=>t.lance('soul',680,18))
    ],
    thor:[
      move('Kettenblitz','Lass Strom auf bis zu drei nahe Gegner überspringen.',t=>t.chain(345,3,18)),
      move('Donnerfront','Zwei Blitzkugeln treffen sich am Ziel und fliegen weiter.',t=>t.pincer('bolt',362,10)),
      move('Donnerfall','Rase nach unten und entfessle einen senkrechten Blitz.',t=>t.plunge('thunder')),
      move('Sturmfaust','Entlade einen breiten Fächer aus Donnerkeilen.',t=>t.shower('bolt',3,7,185))
    ],
    medusa:[
      move('Schlangenkranz','Schlage ringsum zu und binde nahe Gegner.',t=>t.whirl('bind',155)),
      move('Natternnest','Eine Falle hält den ersten Angreifer kurz fest.',t=>t.trap('bind')),
      move('Schlangensprung','Springe auf dein Ziel und lähme es mit einem Biss.',t=>t.pounce('rush',344,15,-480,false,true)),
      move('Giftfächer','Spucke vier Geschosse, die das Ziel verfolgen.',t=>t.volley('orb',4,580,5,270,840))
    ],
    hades:[
      move('Schattenketten','Ziehe Gegner heran und halte sie kurz fest.',t=>t.vortex('bind',242)),
      move('Höllenpfad','Die Erde öffnet sich in drei gewaltigen Ausbrüchen.',t=>t.ridge('void')),
      move('Schattenfall','Erscheine hinter dem Ziel und schmettere es nach unten.',t=>t.fold('behind')),
      move('Seelenbrand','Ein brennendes Siegel folgt auf einen Schattenblitz.',t=>t.markAll('fire'))
    ],
    athena:[
      move('Schildwende','Schlage Geschosse zurück und stoße Gegner von dir.',t=>t.mirror('shield')),
      move('Kriegsrat','Lichtlanzen schlagen von drei Seiten am Ziel ein.',t=>t.orbit('bolt',3,7)),
      move('Siegeskranz','Steige mit einem geschützten Rundschlag auf.',t=>t.whirl('up',244)),
      move('Himmelsspeer','Ein zielsuchender Speer schiebt dich zurück.',t=>t.volley('bolt',1,880,18,520,1100))
    ],
    susanoo:[
      move('Sturmauge','Treibe einen Wirbel vorwärts und schleudere Gegner hoch.',t=>t.whirl('advance',582)),
      move('Wolkenbruch','Ein Blitz trifft, dann strömen Windklingen nach außen.',t=>t.bloom('bolt')),
      move('Luftwirbel','Kreise durch die Luft und trage Gegner mit dir.',t=>t.whirl('glide',690)),
      move('Sturmfächer','Wirf drei breite Klingen im absteigenden Bogen.',t=>t.shower('wave',3,8,340))
    ],
    amaterasu:[
      move('Sonnenspiegel','Fange Geschosse ab und schleudere sie als Licht zurück.',t=>t.mirror('sun')),
      move('Mittagssonne','Brenne einen Lichtpfeiler durch alle Plattformen.',t=>t.column('sun')),
      move('Lichtfeder','Schwinge dich mit einem Strahlenkranz nach oben.',t=>t.spring('sun')),
      move('Lichtertanz','Schicke Sonnenfunken aus einem Kreis nach innen.',t=>t.orbit('flame',4,5))
    ],
    merlin:[
      move('Zauberkreis','Versiegle den Boden um dich und lähme nahe Gegner.',t=>t.quake(218,0,15,true)),
      move('Sternentor','Zwei Portale schleudern Sterne aufeinander zu.',t=>t.pincer('star',252,10)),
      move('Wurmloch','Öffne ein Tor über deinem Ziel und stoße es zurück.',t=>t.fold('above')),
      move('Zauberregen','Fünf Sterne breiten sich beim Fallen aus.',t=>t.shower('star',5,7,420))
    ],
    arthur:[
      move('Ritterschlag','Führe drei rasche Hiebe über die Breite deines Schwerts.',t=>t.quickdraw(184,3)),
      move('Königsbann','Rufe eine Lichtklinge über allen Gegnern herab.',t=>t.markAll('blade')),
      move('Königsfall','Stürze schräg vorwärts mit der Klinge zu Boden.',t=>t.plunge('sword')),
      move('Strahlenfächer','Schleudere zwei Bögen aus Licht in die Tiefe.',t=>t.volley('wave',2,790,10,345))
    ],
    loki:[
      move('Rabenfeder','Eine Kopie greift von hinten an, während du ausweichst.',t=>t.echo('kick',true)),
      move('Köder','Ein Trugbild sprengt Gegner in seiner Nähe fort.',t=>t.trap('clone')),
      move('Flügelwechsel','Sause vor und zurück und triff in beide Richtungen.',t=>t.dashReturn(379)),
      move('Hinterhalt','Rabenfedern fallen über dem nächsten Gegner herab.',t=>t.rain('ring',6,7))
    ],
    ra:[
      move('Falkenschwinge','Schwinge dich steil nach oben und reiße dein Ziel mit.',t=>t.whirl('up',424)),
      move('Sonnenauge','Ein Lichtfeld pulsiert dreimal und stößt Gegner zurück.',t=>t.well('sun')),
      move('Krallensturz','Rase auf die Beute zu und steige mit ihr wieder auf.',t=>t.pounce('heavy',436,20,-720)),
      move('Wüstensonne','Feuerbälle regnen in einer Reihe zu Boden.',t=>t.rain('flame',5,8))
    ],
    hayate:[
      move('Scharfe Schwingen','Stoße viermal mit den beiden Klingen zu.',t=>t.flurry('jab',4,162,5)),
      move('Krähenhorst','Lege eine Windfalle, die Gegner hochschleudert.',t=>t.trap('bloom')),
      move('Nachtflug','Falle über dein Ziel her und springe zurück.',t=>t.pounce('rush',479,19,-735,true)),
      move('Federlanze','Eine scharfe Feder durchschneidet die Luft bis zum Horizont.',t=>t.lance('diagonal',925,19))
    ],
    hikari:[
      move('Heiliger Kreis','Banne Geschosse und schicke Lichtsterne zurück.',t=>t.mirror('sun')),
      move('Wegweiser','Zwei Lichtpfeile treffen sich am Zielort.',t=>t.pincer('bolt',204,11)),
      move('Tempelsprung','Beschwöre eine Lichtsäule, die dich nach oben trägt.',t=>t.spring('wave')),
      move('Segensregen','Verteile drei Lichtsterne im Sturzflug.',t=>t.shower('star',3,9,238))
    ],
    shin:[
      move('Blutmond','Ein Rundschlag erfasst Gegner auf beiden Seiten.',t=>t.whirl('circle',186)),
      move('Oni-Fluch','Stelle den Gegner mit einem pulsierenden Siegel.',t=>t.well('bind')),
      move('Roter Abgrund','Durchbrich beim Aufprall die nächste Plattform.',t=>t.plunge('sword')),
      move('Blutklingen','Schleudere rote Klingen von vier Seiten ins Ziel.',t=>t.orbit('wave',4,5))
    ],
    hotaru:[
      move('Flügelschlag','Ein kurzer Wirbel stößt Gegner in die Höhe.',t=>t.vortex('lift',168)),
      move('Schmetterlingskuss','Ein magisches Zeichen explodiert an jedem Gegner.',t=>t.markAll('soul')),
      move('Schwebeflug','Flattere durch dein Ziel und frische den Luftdash auf.',t=>t.flyby(380,'refresh')),
      move('Falterstern','Entfessle zwei lenkbare Sterne aus der Luft.',t=>t.volley('star',2,720,10,250,1520))
    ],
    rei:[
      move('Gletscherhieb','Verbinde zwei Schnitte zu einer langen Eisklinge.',t=>t.quickdraw(268,2)),
      move('Frostfalle','Sperre den ersten Gegner im Eiskreis ein.',t=>t.trap('bind')),
      move('Fuchsbiss','Ein eiskalter Sprung hält das Ziel kurz fest.',t=>t.pounce('kick',435,14,-812,true,true)),
      move('Eisblüte','Sechs Kristalle treffen sich am Mittelpunkt der Blüte.',t=>t.orbit('ice',6,4))
    ],
    daichi:[
      move('Dreifachstoß','Stoße dreimal mit der Handfläche zu.',t=>t.flurry('punch',3,142,7)),
      move('Spaltentritt','Stoße eine Feuerwalze über den Boden.',t=>t.ridge('fire')),
      move('Gipfelsturm','Stürze durch alle Plattformen auf den Arenaboden.',t=>t.plunge('crush')),
      move('Glutstoß','Entlasse glühende Steine im weiten Fächer.',t=>t.shower('flame',4,7,390))
    ],
    tsubaki:[
      move('Fächerflucht','Springe aus der Reichweite und wirf Stahlblätter.',t=>t.retreat('star',3,7)),
      move('Schnittrose','Eine Blüte zerplatzt in zwei scharfe Scheiben.',t=>t.bloom('ring')),
      move('Blütenflug','Trage Gegner in einem Strudel durch die Luft.',t=>t.whirl('glide',495)),
      move('Frühlingsregen','Lass scharfe Blütenblätter über dem Ziel fallen.',t=>t.rain('wave',4,8))
    ],
    riku:[
      move('Drachentritt','Ein Stampfer am Boden schleudert Gegner hoch.',t=>t.quake(169,1,21)),
      move('Zwillingsflut','Zwei Wellen laufen auf den nächsten Gegner zu.',t=>t.pincer('wave',247,11)),
      move('Drachensturz','Springe auf das Ziel und reiße es nach oben mit.',t=>t.pounce('heavy',521,20,-797)),
      move('Wolkenmeer','Eine Flut rollt vom Himmel auf die Arena herab.',t=>t.column('water'))
    ],
    kaede:[
      move('Herbstwirbel','Schneide im Sprint vor und zurück.',t=>t.dashReturn(266)),
      move('Klingenblatt','Ein Windstoß schleudert Glut aus der Zielmitte.',t=>t.bloom('flame')),
      move('Laubfall','Spinne dich mit beiden Klingen nach unten.',t=>t.whirl('down',319)),
      move('Blattspiegel','Wirf zwei rotierende Blätter und gleite rückwärts.',t=>t.volley('ring',2,1060,11,558))
    ],
    shiro:[
      move('Druckpunkt','Halte Gegner in einem Ring um dich fest.',t=>t.quake(174,0,16,true)),
      move('Sturmbann','Rufe Blitze herab und verteile zwei Windbögen.',t=>t.bloom('bolt')),
      move('Schwerelos','Halte dich mit einem Lichtimpuls in der Luft.',t=>t.spring('sun')),
      move('Blitzgebet','Ein Funke springt auf bis zu drei Gegner über.',t=>t.chain(432,3,16))
    ],
    aoi:[
      move('Bambustanz','Ein Wirbel trägt dich und deine Gegner nach vorn.',t=>t.whirl('advance',671)),
      move('Schattenhain','Beschwöre einen Doppelgänger für einen Überraschungshieb.',t=>t.echo('punch',true)),
      move('Grüner Horizont','Durchtrenne im Vorbeiflug die Bahn deines Gegners.',t=>t.flyby(423,'slice')),
      move('Smaragdregen','Feuere eine breite Salve grüner Splitter.',t=>t.shower('bolt',5,7,357))
    ],
    yoru:[
      move('Flüstern','Ein dunkler Sog fesselt Gegner in deiner Nähe.',t=>t.vortex('bind',184)),
      move('Nachtlicht','Öffne drei dunkle Säulen vor dir.',t=>t.ridge('void')),
      move('Leerenschritt','Erscheine unter dem Ziel und hebe es aus dem Stand.',t=>t.fold('below')),
      move('Mondstrahl','Ein Strahl entzieht beim Treffer Lebenskraft.',t=>t.lance('soul',791,17))
    ],
    rin:[
      move('Kettenhaken','Zwei Ketten schließen dein Ziel von beiden Seiten ein.',t=>t.pincer('ring',255,14)),
      move('Lichtkette','Lass einen Blitz zu bis zu drei Gegnern überspringen.',t=>t.chain(520,3,18)),
      move('Wirbelfall','Drehe dich am Gegner herab und federe nach oben ab.',t=>t.pounce('spin',430,19,-700)),
      move('Kettenregen','Lass sieben Kettenglieder schräg nach unten fliegen.',t=>t.shower('bolt',7,7,280))
    ]
  };

  const TAU=Math.PI*2;
  class Cast{
    constructor(game,f,g){
      this.game=game;
      this.f=f;
      this.g=g;
      this.d=f.dir;
      this.c=f.color;
      this.air=!f.ground;
    }
    fx(style,x,y,size,duration,extra={}){
      this.game.effect('tech',x,y,this.c,duration,{style,size,dir:this.d,hero:this.f.hero,...extra});
    }
    // A dash or successful parry cancels the rest of a physical sequence.
    // Once released, projectiles, marks and traps keep their own timers.
    wind(pose='cast',duration=.36,vx=0,vy=0,hover=this.air){
      const {game,f}=this;
      f.vx=vx;
      f.vy=vy;
      if(vy<0)f.ground=false;
      game.act(f,pose,duration,Infinity,null,{lock:true,hover});
      this.fx('wake',f.x,f.y-48,67,.24);
      AudioFX.play(pose==='cast'?'charge':pose==='dash'?'dash':'swing');
      const action=f.action;
      return (delay,fn)=>game.later(delay,()=>{
        if(f.hp>0&&action===f.action)fn();
      });
    }
    seal(x,y,r,delay,fn){
      this.fx('seal',x,y,r,delay);
      this.game.later(delay,()=>{
        this.fx('wake',x,y,r*1.27,.32);
        AudioFX.play('shot');
        fn();
      });
    }
    heal(amount){
      const f=this.f,delta=Math.min(amount,f.maxHP-f.hp);
      if(delta>0&&f.hp>0){
        f.hp+=delta;
        this.game.word(f,'+'+delta,'#8dffc5');
      }
    }
    foes(){
      return this.game.units.filter(o=>o.hp>0&&o.team!==this.f.team);
    }
    // Test against a segment, rather than an axis-aligned box. Used for dashes
    // across platforms and diagonal light beams.
    line(x,y,x2,y2,width,damage,kx,ky,opts={}){
      const dx=x2-x,dy=y2-y;
      let count=0;
      for(const o of this.foes()){
        const ox=o.x-x,oy=o.y-52-y;
        const p=clamp((ox*dx+oy*dy)/(dx*dx+dy*dy||1),0,1);
        if(CombatMath.hypot(dx*p-ox,dy*p-oy)<=width+30){
          if(this.game.hit(this.f,o,damage,kx,ky,{dir:Math.sign(dx)||this.d,...opts}))count++;
        }
      }
      return count;
    }
    flurry(pose,n,reach,damage){
      const {game,f,d}=this;
      const on=this.wind(pose,.14+n*.1,d*248);
      for(let i=0;i<n;i++)on(.085+i*.1,()=>{
        const final=i===n-1;
        f.action.pose=final&&pose==='jab'?'punch':pose;
        this.fx('cut',f.x+d*37,f.y-48,reach*.75,.16,{angle:(i%2?.42:-.42)*d});
        game.area(f,f.x+d*reach/2,f.y-51,reach/2,46,damage,final?620:210,
          final?(pose==='kick'?-700:-255):-100,{dir:d,fast:!final,hard:final});
        if(final)f.vx=0;
      });
    }
    quickdraw(reach,n){
      const {game,f,d}=this;
      const on=this.wind('heavy',.49,d*87);
      for(let i=0;i<n;i++)on(.12+.21*i/(n-1),()=>{
        const end=i===n-1;
        this.fx('cut',f.x+d*reach*.3,f.y-53,reach*.82,.22,{angle:(i%2?.62:-.62)*d});
        game.area(f,f.x+d*reach*.5,f.y-53,reach*.5,72,n===3?7:11,
          end?610:38,end?-320:-155,{dir:d,fast:!end,hard:end,stun:end?.29:.26});
      });
    }
    vortex(type,r){
      const {game,f,c}=this;
      const on=this.wind(type==='push'?'heavy':'cast',.49);
      on(.064,()=>{
        this.fx('cyclone',f.x,f.y-44,r,.365,{inward:true});
        game.effect('pull',f.x,f.y-45,c,.23,{size:r});
        for(const o of this.foes()){
          if(CombatMath.hypot(o.x-f.x,o.y-f.y)>r)continue;
          if(game.hit(f,o,6,0,-147,{fast:true,stun:.3})&&!o.action?.super&&o.hp>0){
            o.vx=(f.x+Math.sign(o.x-f.x)*42-o.x)*5.4;
            o.vy=clamp((f.y-o.y)*3-275,-740,190);
          }
        }
      });
      on(.29,()=>{
        this.fx('wake',f.x,f.y-52,162,.35);
        game.area(f,f.x,f.y-54,129,102,type==='bind'?10:15,
          type==='push'?960:120,type==='lift'?-975:-90,{hard:true,freeze:type==='bind'});
      });
    }
    echo(pose,evade){
      const {game,f,g,d}=this;
      const on=this.wind('cast',.37,evade?-420:0);
      on(.09,()=>{
        const x=g.x,y=g.y;
        this.fx('double',x+d*88,y,82,.51,{dir:-d,pose});
        this.seal(x,y-50,96,.22,()=>{
          this.fx('cut',x,y-46,124,.2,{dir:-d,angle:-.5*d});
          game.area(f,x,y-48,113,65,evade?18:21,pose==='kick'?850:415,pose==='heavy'?-831:-265,{dir:-d,ranged:true});
        });
      });
    }
    retreat(kind,n,damage){
      const {game,f,d}=this;
      const on=this.wind('spin',.42,-d*586,-625,false);
      f.inv=.13;
      for(let i=0;i<n;i++)on(.05+.072*i,()=>{
        this.fx('cut',f.x,f.y-52,76,.18,{angle:.27*d});
        AudioFX.play('shot');
        game.projectile(f,kind,d*925,122+i*74,kind==='wave'?32:22,damage,
          {home:kind==='flame'?1350:0,kx:195,ky:-82});
      });
    }
    mirror(kind){
      const {game,f,c}=this;
      const on=this.wind('guard',.39);
      this.fx('shield',f.x,f.y-51,110,.39);
      f.inv=.32;
      let reflected=0;
      for(let i=0;i<16;i++)on(.008+i*.02,()=>{
        for(const s of game.shots){
          if(s.owner.team===f.team||s.ult||s.life<=0||s.kind==='beam'||CombatMath.hypot(s.x-f.x,s.y-f.y+49)>112+s.r)continue;
          s.life=0;
          game.burst(s.x,s.y,c,.75);
          AudioFX.play('clash');
          if(kind==='frost'||reflected>=2)continue;
          const [dx,dy]=CombatMath.direction(s.owner.x-s.x,s.owner.y-51-s.y);
          reflected++;
          game.projectile(f,kind==='sun'?'star':s.kind,1080*dx,1080*dy,
            Math.min(s.r,36),Math.min(13,s.damage),{x:s.x,y:s.y});
        }
      });
      on(.25,()=>{
        const frost=kind==='frost';
        game.explode(f,f.x,f.y-50,frost?150:132,frost?14:17,
          {freeze:frost,kx:kind==='shield'?840:410,chip:0});
      });
    }
    quake(r,chip,damage,freeze=false){
      const {game,f,c}=this;
      const on=this.wind(freeze?'cast':'heavy',.49);
      this.fx('seal',f.x,f.y-5,r,.19,{flat:true});
      on(.19,()=>{
        game.effect('puff',f.x,f.y,c,.4,{size:r});
        if(!freeze)this.fx('fracture',f.x,f.y,r,.46);
        this.fx('wake',f.x,f.y-15,r,.41);
        game.explode(f,f.x,f.y-8,r,damage,{chip,freeze,kx:321,ky:freeze?-60:-865});
      });
    }
    siphon(r){
      const {game,f,d,c}=this;
      const on=this.wind('punch',.4,d*286);
      on(.135,()=>{
        this.fx('cut',f.x,f.y-47,r,.32,{angle:0});
        let drained=false;
        for(const o of this.foes()){
          if((o.x-f.x)*d < -20||Math.abs(o.x-f.x)>r||Math.abs(o.y-f.y)>95)continue;
          if(game.hit(f,o,15,360,-250)){
            game.effect('pull',f.x,f.y-49,c,.36,{size:r});
            drained=true;
          }
        }
        if(drained)this.heal(13);
      });
    }
    chain(range,count,damage){
      const {game,f,c}=this;
      const on=this.wind(this.air?'cast':'punch',.36);
      on(.117,()=>{
        let x=f.x,y=f.y-53;
        const targets=this.foes();
        for(let i=0;i<count&&targets.length;i++){
          const distance=o=>CombatMath.hypot(o.x-x,o.y-53-y);
          targets.sort((a,b)=>distance(a)-distance(b));
          const g=targets.shift();
          if(distance(g)>range){
            if(i===0){
              const scale=range/distance(g);
              game.effect('bolt',x,y,c,.18,{x2:x+(g.x-x)*scale,y2:y+(g.y-y-53)*scale});
            }
            break;
          }
          game.effect('bolt',x,y,c,.32,{x2:g.x,y2:g.y-53});
          this.fx('wake',g.x,g.y-53,95,.29);
          game.hit(f,g,damage-i*2,280,-336,{ranged:true});
          x=g.x;y=g.y-53;
        }
        AudioFX.play('beam');
      });
    }
    column(kind){
      const {game,f,g,c}=this;
      const on=this.wind('cast',.43);
      on(.09,()=>{
        const x=g.x,w=kind==='sun'?85:61;
        this.seal(x,g.y-30,w,kind==='water'?.21:.31,()=>{
          if(kind==='bolt')game.effect('bolt',x-60,0,c,.27,{x2:x,y2:FLOOR});
          game.effect('pillar',x,FLOOR,c,.36,{height:FLOOR,size:w});
          game.area(f,x,FLOOR/2,w,FLOOR/2,kind==='sun'?18:21,270,kind==='water'?1050:-578,
            {ranged:true,chip:kind==='sun'?2:1});
          game.rumble(5);
        });
      });
    }
    ridge(kind){
      const {game,f,d,c}=this;
      const on=this.wind('heavy',.47);
      on(.148,()=>{
        const y=f.y;
        const n=kind==='void'?3:4,w=kind==='ice'?65:84;
        const touched=new Set();
        for(let i=0;i<n;i++){
          const x=f.x+d*(i*1.71+.86)*w;
          if(x<0||x>1280)break;
          this.seal(x,y-5,w,.08+i*.085,()=>{
            const h=128+i*43;
            game.effect('puff',x,y,c,.25,{size:w*1.4});
            this.fx('spires',x,y,w,.37,{height:h,kind});
            game.chip(x,y,w,16);
            for(const o of this.foes()){
              if(touched.has(o)||Math.abs(o.x-x)>w+21||o.y<y-h||o.y>y+71)continue;
              touched.add(o);
              game.hit(f,o,kind==='ice'?15:21,420,kind==='void'?-850:-212,
                {dir:d,ranged:true,freeze:kind==='ice'});
            }
          });
        }
      });
    }
    well(kind){
      const {game,f,g,c}=this;
      const on=this.wind('cast',.4);
      on(.122,()=>{
        const x=g.x,y=g.y-49,r=kind==='pull'?160:104;
        this.fx('seal',x,y,r,.8);
        if(kind==='pull')this.fx('cyclone',x,y,r,.74,{inward:true});
        for(let i=0;i<3;i++)game.later(.21+i*.224,()=>{
          const end=i===2;
          if(kind==='fire')game.effect('pillar',x,y+52,c,.21,{size:r,height:155});
          else game.effect(kind==='pull'?'pull':'ring',x,y,c,.24,{size:r});
          if(end){
            game.explode(f,x,y,r,kind==='bind'?8:12,
              {freeze:kind==='bind',kx:kind==='sun'?915:526,ky:kind==='fire'?-710:-188});
          }else for(const o of this.foes()){
            if(CombatMath.hypot(o.x-x,o.y-y-52)>r+15)continue;
            const hit=game.hit(f,o,5,11,-206,{stun:.206,ranged:true,fast:true});
            if(hit&&kind==='pull'&&!o.action?.super&&o.hp>0)o.vx=(x-o.x)*5.2;
          }
        });
      });
    }
    trap(kind){
      const {game,f,d,c}=this;
      const on=this.wind('cast',.42);
      on(.095,()=>{
        const x=clamp(f.x+d*109,45,1235),y=f.y-39;
        const mark={active:true};
        this.fx('seal',x,y,83,1.91,{mark});
        if(kind==='clone')this.fx('double',x,y+39,85,1.91,{pose:'idle',mark});
        const check=(n)=>{
          if(this.foes().some(o=>CombatMath.hypot(o.x-x,o.y-y-42)<102)){
            mark.active=false;
            if(kind==='fire')game.effect('pillar',x,y+40,c,.36,{size:88,height:226});
            game.explode(f,x,y,127,kind==='bind'?14:22,
              {freeze:kind==='bind',ky:kind==='bloom'?-850:-185,kx:kind==='clone'?920:466});
            this.fx('wake',x,y,148,.35);
          }else if(n>0)game.later(.042,()=>check(n-1));
        };
        game.later(.147,()=>check(36));
      });
    }
    markAll(kind){
      const {game,f,c}=this;
      const on=this.wind('cast',.36);
      on(.105,()=>{
        const points=this.foes().map(o=>({x:o.x,y:o.y-53}));
        const hit=new Set();
        for(const {x,y} of points){
          const r=kind==='blade'?72:94;
          if(kind==='fire')game.effect('bolt',f.x,f.y-47,c,.19,{x2:x,y2:y});
          this.seal(x,y,r,.343,()=>{
            if(kind==='blade')this.fx('line',x,5,33,.22,{x2:x,y2:y+60});
            for(const o of this.foes()){
              if(hit.has(o)||CombatMath.hypot(o.x-x,o.y-53-y)>r+24)continue;
              hit.add(o);
              game.hit(f,o,points.length>1?16:21,440,kind==='blade'?810:-452,{ranged:true});
            }
          });
        }
      });
    }
    volley(kind,n,speed,damage,kick,home=0){
      const {game,f,g}=this;
      const on=this.wind('cast',.319);
      on(.094,()=>{
        const [vx,vy]=CombatMath.direction(g.x-f.x,g.y-f.y);
        f.vx=-Math.sign(g.x-f.x||f.dir)*kick;
        for(let i=0;i<n;i++){
          const a=(i-(n-1)/2)*.152,c=CombatMath.cos(a),s=CombatMath.sin(a);
          const dx=vx*c-vy*s,dy=vy*c+vx*s;
          game.projectile(f,kind,dx*speed,dy*speed,n===1?33:21,damage,
            {x:f.x+dx*33,y:f.y-50+dy*33,home,kx:n>1?205:612,ky:-151});
        }
        AudioFX.play('shot');
      });
    }
    shower(kind,n,damage,spread){
      const {game,f,g}=this;
      const on=this.wind('cast',.362);
      on(.11,()=>{
        // Shards in the same arc share contacts. The center of the fan should
        // be strong, but not hit the same opponent more than three times.
        const contacts=[new Set(),new Set(),new Set()];
        for(let i=0;i<n;i++){
          const dx=clamp(g.x-f.x,-350,350)+(i-(n-1)/2)*spread/n;
          const [vx,vy]=CombatMath.direction(dx,Math.max(112,g.y-f.y));
          game.projectile(f,kind,vx*873,vy*873,kind==='wave'?32:16,damage,
            {x:f.x,y:f.y-17,kx:241,ky:345,hit:contacts[i%contacts.length]});
        }
        AudioFX.play('shot');
      });
    }
    orbit(kind,n,damage){
      const {game,f,g}=this;
      const on=this.wind('cast',.422);
      on(.133,()=>{
        const x=g.x,y=g.y-52;
        this.fx('seal',x,y,134,.324);
        for(let i=0;i<n;i++){
          const a=Math.PI*1.5+TAU*i/n,dx=CombatMath.cos(a),dy=CombatMath.sin(a);
          const sx=clamp(x+dx*168,2,1278),sy=clamp(y+dy*168,26,679);
          this.seal(sx,sy,28,.242,()=>{
            game.projectile(f,kind,(x-sx)*5,(y-sy)*5,18,damage,
              {x:sx,y:sy,kx:110,ky:-170,life:.83});
          });
        }
      });
    }
    pincer(kind,distance,damage){
      const {game,f,g}=this;
      const on=this.wind('cast',.357);
      on(.084,()=>{
        const x=g.x,y=g.y-52;
        for(const sign of [-1,1]){
          const sx=clamp(x+sign*distance,0,1280);
          const speed=kind==='bolt'?1260:836;
          this.seal(sx,y,52,.22,()=>{
            game.projectile(f,kind,-sign*speed,0,kind==='wave'?44:23,damage,
              {x:sx,y,pierce:true,kx:193,ky:-124});
          });
        }
      });
    }
    rain(kind,n,damage){
      const {game,f,g}=this;
      const on=this.wind('cast',.36);
      on(.088,()=>{
        const x=g.x,y=g.y;
        const step=kind==='ring'?45:kind==='wave'?56:42;
        for(let i=0;i<n;i++){
          const offset=(i-(n-1)/2)*step;
          const sx=x+offset;
          if(sx<0||sx>1280)continue;
          const dt=kind==='star'?(i%2)*.18:i*.044;
          this.seal(sx,Math.max(y-340,0),37,.136+dt,()=>{
            game.projectile(f,kind,0,1080,kind==='wave'?41:25,damage,
              {x:sx,y:Math.max(y-340,-75),kx:158,ky:351,pierce:true});
          });
        }
      });
    }
    bloom(kind){
      const {game,f,g}=this;
      const on=this.wind('cast',.401);
      on(.151,()=>{
        const x=g.x,y=g.y-52;
        if(kind==='bolt')game.effect('bolt',x-64,0,f.color,.19,{x2:x,y2:y});
        this.seal(x,y,82,.188,()=>{
          game.area(f,x,y,95,84,9,105,-106,{fast:true,ranged:true});
          for(const sign of [-1,1]){
            game.projectile(f,kind==='bolt'?'wave':kind,sign*740,0,44,7,
              {x:x+sign*12,y,home:kind==='flame'?800:0,pierce:true});
          }
        });
      });
    }
    lance(kind,r,damage){
      const {game,f,g,d}=this;
      const on=this.wind('cast',.385);
      on(.132,()=>{
        const x=f.x,y=f.y-52;
        const [dx,dy]=kind==='rail'?[d,0]:CombatMath.direction(g.x-f.x,g.y-f.y);
        const x2=x+r*dx,y2=y+r*dy;
        this.fx('line',x,y,23,.264,{x2,y2});
        AudioFX.play('beam');
        const count=this.line(x,y,x2,y2,18,damage,618,-260,{ranged:true,freeze:kind==='ice'});
        if(count&&kind==='soul')this.heal(6);
        game.rumble(4);
      });
    }
    pounce(pose,r,damage,bounce,refresh=false,freeze=false){
      const {game,f,g,c}=this;
      const x=f.x,y=f.y;
      const [dx,dy,len]=CombatMath.direction(g.x-x,g.y-y);
      const distance=Math.min(r,len);
      const vx=dx*distance/.207,vy=dy*distance/.207;
      const on=this.wind('dash',.419,vx,vy,false);
      f.dir=Math.sign(g.x-x)||this.d;f.inv=.101;
      if(vy>0)f.drop=.21;
      on(.099,()=>{f.action.pose=pose});
      on(.208,()=>{
        f.vx=0;f.vy=0;
        this.fx('cut',f.x,f.y-44,117,.23,{dir:f.dir,angle:1.25});
        this.fx('line',x,y-55,11,.175,{x2:f.x,y2:f.y-55});
        const lift=pose==='heavy';
        const count=this.line(f.x,f.y-55,f.x+f.dir*35,f.y-51,64,damage,246,lift?-860:884,{freeze});
        if(count>0&&f.action){
          f.vx=lift?135*f.dir:-f.dir*307;f.vy=bounce;
          f.ground=false;
          if(refresh)f.airDash=1;
          game.effect('puff',f.x,f.y,c,.19,{size:56});
        }
      });
    }
    flyby(r,kind){
      const {f,g}=this,x=f.x,y=f.y;
      const [dx,dy,len]=CombatMath.direction(g.x-x,g.y-y);
      const distance=Math.min(r,len+121);
      const vx=dx*distance/.225,vy=dy*distance/.225;
      const on=this.wind('dash',.323,vx,vy,false);
      f.dir=Math.sign(g.x-x)||this.d;
      f.drop=.22;f.inv=.205;
      on(.219,()=>{
        f.vx=0;f.vy=0;f.action.pose='rush';
        this.fx('line',x,y-52,kind==='slice'?25:15,.22,{x2:f.x,y2:f.y-52});
        const hit=this.line(x,y-52,f.x,f.y-52,49,kind==='echo'?12:18,439,-221);
        if(hit&&kind==='refresh')f.airDash=1;
        if(hit&&kind==='drain')this.heal(8);
      });
      if(kind==='echo')on(.297,()=>{
        this.fx('line',f.x,f.y-52,12,.165,{x2:x,y2:y-52});
        this.line(f.x,f.y-52,x,y-52,53,8,410,-320);
      });
    }
    dashReturn(r){
      const {f,d}=this,x=f.x,y=f.y;
      const on=this.wind('dash',.384,d*r/.173,0,true);
      f.inv=.18;
      on(.17,()=>{
        this.fx('line',x,y-54,20,.16,{x2:f.x,y2:y-44});
        const dx=f.x-x;
        f.vx=-dx/.17;f.dir=-d;
        this.line(x,y-54,f.x,y-44,45,10,76,-120,{fast:true});
      });
      on(.341,()=>{
        f.dir=d;f.vx=0;
        this.fx('line',x+d*r,y-32,20,.21,{x2:f.x,y2:y-69});
        this.line(x+d*r,y-32,f.x,y-69,63,12,536,-280,{hard:true});
      });
    }
    whirl(kind,speed){
      const {f,game,d}=this;
      const small=kind==='circle'||kind==='bind';
      const up=kind==='up',down=kind==='down';
      const on=this.wind('spin',.427,small?0:speed*d,up?-874:down?535:0,!up&&!down);
      if(up)f.inv=.214;
      if(down)f.drop=.31;
      if(!small)on(.05,()=>this.fx('cyclone',f.x,f.y-40,134,.38,{owner:f,action:f.action}));
      for(let i=0;i<3;i++)on(.058+i*.123,()=>{
        const r=small?speed:106,last=i===2;
        this.fx('cut',f.x,f.y-50,r,.189,{angle:i*1.96,full:true});
        if(small&&i!==2)return;
        const height=up?125:kind==='glide'?89:62;
        game.area(f,f.x,f.y-50,r,small?65:height,small?(kind==='bind'?15:19):7,
          small?517:last?532:speed*1.14,up?-700:down?720:last?-754:-103,
          {dir:small?undefined:d,fast:!last,hard:last,freeze:kind==='bind'});
      });
    }
    spring(kind){
      const {game,f,c,d}=this;
      const on=this.wind('spin',.385,-d*148,-148,false);
      on(.136,()=>{
        this.fx('wake',f.x,f.y,164,.333);
        if(kind==='wave')game.effect('pillar',f.x,f.y+48,c,.28,{size:124,height:176});
        game.explode(f,f.x,f.y-15,kind==='sun'?196:150,kind==='ice'?15:18,
          {freeze:kind==='ice',ky:kind==='wave'?-627:-137,kx:534});
        f.air=1;f.vy=-901;f.ground=false;
      });
    }
    plunge(kind){
      const {game,f,d,c}=this;
      const on=this.wind('heavy',.65,kind==='sword'?d*629:0,1122,false);
      if(kind==='crush')f.drop=.58;
      const check=()=>{
        if(!f.ground){on(.014,check);return}
        f.action.duration=f.action.t+.174;
        f.vx=0;
        const x=f.x,y=f.y;
        const r=kind==='crush'?196:154;
        this.fx('fracture',x,y,r,.45);
        this.fx('wake',x,y-48,r,.29);
        if(kind==='thunder')game.effect('bolt',x+48,0,c,.253,{x2:x,y2:y});
        if(kind==='fire')for(const sign of [-1,1]){
          game.projectile(f,'flame',sign*719,0,23,6,{x:x+sign*128,y:y-53});
        }
        game.explode(f,x,y-14,r,kind==='fire'?15:20,
          {chip:kind==='crush'?3:1,ky:-671,kx:426});
        if(kind==='bounce'){f.vy=-971;f.air=1;f.ground=false}
      };
      on(.018,check);
    }
    fold(kind){
      const {game,f,g,c,d}=this;
      const on=this.wind('cast',.364);
      const x=f.x,y=f.y;
      f.inv=.224;
      on(.136,()=>{
        f.x=clamp(g.x+d*(kind==='behind'?74:-35),WALL,1280-WALL);
        f.y=clamp(g.y+(kind==='below'?39:-101),139,FLOOR);
        f.dir=Math.sign(g.x-f.x)||d;
        f.action.pose='heavy';
        game.effect('pull',x,y-52,c,.27,{size:128});
        this.fx('wake',f.x,f.y-54,121,.323);
        AudioFX.play('dash');
      });
      on(.205,()=>{
        const y=f.y+(kind==='below'?-75:21);
        this.fx('cut',f.x,y,125,.255,{angle:1.5});
        game.area(f,f.x,y,137,94,19,kind==='above'?782:284,kind==='below'?-895:kind==='behind'?986:-214);
      });
    }
  }

  // Ink silhouettes for each hero's seal, shards and launch trail. Paths are
  // normalized to a 20 × 20 box and compiled only on first use.
  const sigils={
    kuro:'M2-10L-8 2H-2L-4 10L8-3H2L5-10Z',
    ryujin:'M-9 7Q5 2 9-10Q10 2-2 10L-1 6Z',
    sora:'M0-10L3-5L9-5L6 0L9 5L3 5L0 10L-3 5L-9 5L-6 0L-9-5L-3-5Z',
    vex:'M8-8A10 10 0 1 0 9 5Q-6 7 8-8',
    ren:'M-9 9Q-8-6 9-9Q9 4-6 8L2-2Z',
    yuki:'M0-10L6 0L0 10L-6 0ZM0-6L-2 0L0 6Z',
    onyx:'M-8 8L-9-1L-2-10L1-5L-1 2L5-7L9 3L3 9Z',
    mika:'M0 10Q-14-3-4-10L0-6L4-10Q14-3 0 10',
    raiko:'M-10 4L-2-7H10L1 4H-3L2-3H0L-7 8Z',
    nami:'M-10 4Q2-15 10-2Q2-7 1 1Q4 6 10 3Q3 11-4 5Z',
    akari:'M-3-10Q7-2 5 1L9-3Q11 5 1 10L4 3L-3 10Q-12 3-4-5L-5 2Q1-1-3-10',
    zero:'M-9-6H1V0H-9ZM-2 1H9V6H-2ZM4-9H9V-4H4Z',
    wukong:'M-10 6Q-5 1-8-5Q-2-1 1-9Q4-2 10-3Q4 1 5 7Q-2 4-6 9Z',
    anubis:'M-1 10V4L-7 5V0L-3 1C-13-14 13-14 3 1L7 0V5L2 4L2 10ZM0-6Q-5-6 0 0Q5-6 0-6',
    thor:'M0-10L8-3L3 0L7 4L0 10L-8 3L-3 0L-7-4ZM0-6L-2-4L0-1L2-4Z',
    medusa:'M0-10Q14-3 1 2Q-6 5 5 9Q-10 8-6 1L3-4L0-5L-3-2L-8-5Z',
    hades:'M-5-10Q-3 0 2-4L4-9Q16 2 1 10L4 2L-4 9Q-11 3-5-10',
    athena:'M0 10L-9 2L-10-5L0-10L10-5L9 2ZM0 5L5 0L5-4L0-6Z',
    susanoo:'M-8 8Q-1 6-3 1A6 6 0 1 1 6-3Q6 7-8 8M0-4A2 2 0 1 0 0-3.9',
    amaterasu:'M0-10L3-3L10 0L3 3L0 10L-3 3L-10 0L-3-3Z',
    merlin:'M0-10L2-3L10-3L4 1L6 9L0 4L-6 9L-4 1L-10-3L-2-3Z',
    arthur:'M-7 7L-10-6L-4-1L0-10L4-1L10-6L7 7Z',
    loki:'M-8 9Q-10-6 9-9L8-3L2 0H7L3 4L-3 5Z',
    ra:'M-10-1Q-2-9 10-1L3 3L7 8L1 4L-2 10L-3 3ZM3-1A3 3 0 1 0 3 0',
    hayate:'M-10 9L-7-1L9-10L4-3L-1 0L6-2L-4 7Z',
    hikari:'M-10-9Q0-6 10-9L9-5H5V-2H9V1H5V10H2V1H-2V10H-5V1H-9V-2H-5V-5H-9Z',
    shin:'M0-10L7-3L0 10L-7-3ZM0-3L3-1L0 4Z',
    hotaru:'M0-4Q-13-14-10-2L-5 2Q-11 8-5 9L0 3L5 9Q11 8 5 2L10-2Q13-14 0-4',
    rei:'M-9-10L-2-4L3-4L9-10L7 3L0 10L-7 3ZM-6-1L-2 3L-2 0ZM6-1L2 3L2 0Z',
    daichi:'M-9 7L-6-6L-1-10L6-6L9 6L2 3L-2 10L-3 4Z',
    tsubaki:'M0 9L-10-3Q0-14 10-3ZM0 3L2-5L-2-5Z',
    riku:'M0-10Q14 1 0 10Q-14 1 0-10M0-5L-3 2L0 6Z',
    kaede:'M0-10L3-4L8-7L6-1L10 0L3 5L4 8L0 7L-5 9L-3 4L-10 0L-6-1L-8-7L-3-4Z',
    shiro:'M9 0A9 9 0 1 1 8-4L3 0A4 4 0 1 0 2 4Z',
    aoi:'M-10 10Q-7-9 9-9Q6 3-10 10Z',
    yoru:'M0-10Q-9-1 3-2L6-7L8 5L2 10L3 5L-3 9Q-14 5 0-10'
  };
  const symbols=new Map();
  function draw(ctx,e,p){
    if(e.mark&&!e.mark.active)return;
    if(e.owner&&e.owner.action!==e.action)return;
    const id=e.hero.id;
    if(!symbols.has(id))symbols.set(id,new Path2D(sigils[id]||sigils.sora));
    const symbol=symbols.get(id),r=e.size,c=e.color,fade=1-p;
    const sprite=(x,y,size,a)=>{
      ctx.save();
      ctx.translate(x,y);
      ctx.rotate(a);ctx.scale(size/10,size/10);
      ctx.strokeStyle='#151123';ctx.fillStyle=c;
      ctx.lineJoin='round';ctx.lineWidth=2.3;
      ctx.stroke(symbol);ctx.fill(symbol,'evenodd');
      ctx.restore();
    };
    const ring=(size,width,color)=>{
      ctx.strokeStyle=color;ctx.lineWidth=width;
      ctx.beginPath();ctx.arc(0,0,size,0,TAU);ctx.stroke();
    };
    ctx.save();
    if(e.owner)ctx.translate(e.owner.x,e.owner.y-44);
    else ctx.translate(e.x,e.y);
    ctx.globalAlpha*=Math.min(1,fade*3.7);
    switch(e.style){
      case 'spires':{
        const height=e.height*(1-fade**8);
        const ice=e.kind==='ice';
        ctx.scale(e.dir,1);
        for(let i=-2;i<=2;i++){
          const x=i*r*.38,dx=(ice?1:.5)*(25+23*i),h=height*(1-.19*Math.abs(i));
          ctx.fillStyle=ice?'#395bc8':'#2e1437';
          ctx.strokeStyle=c;ctx.lineWidth=2;
          ctx.beginPath();ctx.moveTo(x-22,0);ctx.lineTo(x-16+dx*.4,-h*.46);
          ctx.lineTo(x+dx,-h);ctx.lineTo(x+10+dx*.53,-h*.52);ctx.lineTo(x+19,0);ctx.closePath();
          ctx.fill();ctx.stroke();
          ctx.fillStyle=c;
          ctx.beginPath();ctx.moveTo(x+14,0);ctx.lineTo(x+dx,-h);
          ctx.lineTo(x-12+dx*.44,-h*.46);ctx.fill();
          ctx.fillStyle='#fff';
          ctx.beginPath();ctx.moveTo(x-13,0);ctx.lineTo(x+dx,-h);ctx.lineTo(x-9,0);ctx.fill();
        }
        break;
      }
      case 'fracture':{
        const span=r*(1-fade**9);
        for(let i=0;i<7;i++){
          const a=i*TAU/7;
          ctx.save();
          ctx.scale(1,.24);ctx.rotate(a);
          for(const [size,col] of [[27,'#090817'],[12,c],[4,'#fff']]){
            ctx.beginPath();ctx.lineJoin='bevel';ctx.lineWidth=size*fade;
            ctx.moveTo(0,0);ctx.lineTo(span*.48,span*.14);
            ctx.lineTo(span*.53,-span*.01);ctx.lineTo(span,-span*.03);
            ctx.strokeStyle=col;ctx.stroke();
          }
          ctx.restore();
        }
        for(let i=0;i<11;i++){
          const height=(73+42*Math.sin(i*9))*Math.sin(p*Math.PI);
          const x=(i-5)*span*.19;
          sprite(x,-height,6+4*Math.sin(i*8),p*12+i);
        }
        break;
      }
      case 'cyclone':{
        ctx.scale(e.dir,1);
        for(let i=0;i<4;i++){
          const radius=r*(.56+i*.147)*(e.inward?1-p*.6:.76+.24*p);
          const a=p*TAU*1.6+i*1.64;
          ctx.save();
          ctx.translate(0,(1.5-i)*46);
          ctx.rotate(-.14);
          ctx.scale(1,.215);
          for(const [size,col] of [[36,'#16172dab'],[25,c],[10,'#fff']]){
            ctx.beginPath();ctx.lineWidth=size*fade;
            ctx.arc(0,0,radius,a,a+Math.PI+size*.013);
            ctx.strokeStyle=col;ctx.stroke();
          }
          ctx.restore();
        }
        break;
      }
      case 'double':{
        ctx.globalAlpha*=.69;
        drawFighter(ctx,{x:0,y:0,ground:true,hero:e.hero,pose:e.pose,dir:e.dir,progress:p},p*.5,true);
        break;
      }
      case 'wake':{
        const radius=(1-fade**2)*r;
        for(let i=0;i<7;i++){
          const a=(i+p*.28*e.dir)*TAU/7;
          const x=Math.cos(a)*radius,y=Math.sin(a)*radius*.79;
          ctx.strokeStyle=i%3?c:'#fff';ctx.lineWidth=2*fade+.6;
          ctx.beginPath();ctx.moveTo(x*.73,y*.73);ctx.lineTo(x,y);ctx.stroke();
          sprite(x,y,(5+i%4)*fade+1,a+2*p);
        }
        break;
      }
      case 'shield':case 'seal':{
        const shield=e.style==='shield';
        if(e.flat)ctx.scale(1,.28);
        const R=r*(shield?.85+.15*p:1-.23*p);
        ring(R,5,'#14102999');ring(R,2.4,c);ring(.91*R,1.25,'#fff');
        ctx.fillStyle=c+'25';
        ctx.fill();
        if(!shield)sprite(0,0,Math.min(R*.31,22),0);
        ctx.rotate(p*3*e.dir);
        for(let i=0;i<6;i++){
          ctx.rotate(TAU/6);
          ctx.fillStyle=c;
          ctx.beginPath();ctx.moveTo(R*.84,0);ctx.lineTo(R*.54,R*.07);
          ctx.lineTo(R*.69,0);ctx.lineTo(R*.54,-R*.07);ctx.fill();
          sprite(R,0,Math.min(10,R*.18),i*TAU/6);
        }
        break;
      }
      case 'line':{
        const dx=e.x2-e.x,dy=e.y2-e.y,l=Math.hypot(dx,dy);
        ctx.rotate(Math.atan2(dy,dx));
        for(const [size,color] of [[1.28,'#0b0d1db0'],[1,c],[.37,'#fff']]){
          const w=r*size*fade;
          ctx.fillStyle=color;
          ctx.beginPath();ctx.moveTo(0,0);
          ctx.lineTo(l*.17,-w);ctx.lineTo(l*.66,-.44*w);ctx.lineTo(l,0);
          ctx.lineTo(l*.31,w*.86);ctx.fill();
        }
        for(let i=0;i<8;i++){
          const sign=i%2?1:-1;
          const q=(i+p*.45)/8*l;
          const y=(1+p)*r*sign;
          ctx.fillStyle=i%3?c:'#fff';
          ctx.beginPath();ctx.moveTo(q,y);
          ctx.lineTo(q+(i%4+1)*13,y+sign*2);
          ctx.lineTo(q+7,y+sign*fade*5);ctx.fill();
          sprite(l*(i+p*.45)/8,(1+p)*r*sign,7-p*5,p*5+i);
        }
        break;
      }
      case 'cut':{
        ctx.scale(e.dir,1);
        ctx.rotate(e.angle+.9*(p-.5));
        const radius=r*(.78+.3*p);
        for(const [w,col] of [[1.21,'#101020bb'],[1,c],[.37,'#fff']]){
          ctx.fillStyle=col;
          ctx.beginPath();ctx.arc(0,0,radius,-1.38,1.34);
          ctx.quadraticCurveTo(radius*(1.81-.46*w*fade),0,radius*.19,-radius*.98);
          ctx.fill();
        }
        for(let i=0;i<6;i++){
          const a=-1.35+.41*i;
          ctx.strokeStyle=i%2?'#fff':c;ctx.lineWidth=i%2?1.3:2.8;
          ctx.beginPath();ctx.arc(0,0,radius*(1.04+i%3*.03),a,a+.21+fade*.25);ctx.stroke();
        }
        if(e.full){ring(radius*.92,6*fade,c);ring(radius*.87,1.6,'#fff')}
        for(let i=0;i<4;i++)sprite(radius*Math.cos(i*.75-1),radius*Math.sin(i*.75-1),fade*9,p*4+i);
        break;
      }
    }
    ctx.restore();
  }
  const list=hero=>book[hero.id];
  function use(game,f,g,index){
    const entry=list(f.hero)[index];
    entry.cast(new Cast(game,f,g));
  }
  return {list,use,draw};
})();
