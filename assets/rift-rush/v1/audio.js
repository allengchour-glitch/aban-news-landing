// A single decoded stereo loop plus short, independent Web Audio effects.
function musicURL(key){return key==='stahlherz'?'/audio/arcade/aban-11-mix.mp3':'/audio/rift-rush/v1/'+key+'.mp3'}
const AudioFX = (() => {
  let ctx,master,fx,music,noise,current,pending=0,serial=0
  let mode='off',fxLevel=.68,musicLevel=0,stage=0,selection=0,intensity=0
  const tracks=Object.freeze(['Auto','Stormbreak','Overdrive','Crimson Eclipse','Dawn of Rivals','Hikari no Saki e','Stahlherz'])
  const files=['','stormbreak','overdrive','eclipse','dawn','opening','stahlherz']
  const arenaSong=[5,2,3,2,5,3,6,1]
  const songIndex=()=>selection || (mode==='menu'?6:arenaSong[stage])
  function track(n){
    selection=Math.max(0,Math.min(files.length-1,n|0))
    if(ctx)startScore()
  }
  function score(map, level=0){
    const changed=stage!==map
    stage=map
    if(ctx && changed && mode==='fight')startScore()
    if(intensity!==level){
      intensity=level
      balance()
    }
  }
  const last = new Map()
  const boneSounds = new Map()
  let nextCrack = 0
  const clamp = v => Math.max(0, Math.min(1, Number(v) || 0))
  const hz = n => 440 * Math.pow(2, (n - 69) / 12)
  const now = () => ctx.currentTime
  const glide = (node, value, t = now(), speed = .018) =>
    node.gain.setTargetAtTime(value, t, speed)

  function bus(dest, level = 1) {
    const g = ctx.createGain()
    g.gain.value = level
    g.connect(dest)
    return g
  }

  // Die kurzen Impulse beim Freischalten einmal zusammenmischen.
  // Auch im Viererkampf braucht ein Bruch nur eine einzige Audioquelle.
  function boneSound(name, grain) {
    const rate = 24000
    const finish = name === 'shatter', bounce = name === 'crunch'
    const length = finish ? 350 : bounce ? 153 : 218
    const buffer = ctx.createBuffer(1, length * 24, rate)
    const samples = buffer.getChannelData(0)
    // Kurzer harter Anriss, dann zwei unharmonische, absinkende Resonanzen.
    function snap(ms, pitch, decay, gain, roughness = .57) {
      const start = Math.round(ms * 24), frames = Math.round(decay * 24)
      const fade = Math.exp(-7 / frames), step = 2 * Math.PI * pitch / rate
      let phase = 0, env = 1, low = 0
      for (let j = 0; j < frames && j+start < samples.length; j++) {
        const n = grain[start+j]
        low += (n-low)*.42
        const grit = (n-low)*env + low*.65
        phase += step*(.82 + .53*env*env)
        const shell = Math.sin(phase) + Math.sin(phase*2.31)*env*.52
        samples[start+j] += Math.min(1,j/10)*env*gain*(shell*.55 + grit*roughness)
        env *= fade
      }
    }
    if (finish) {
      // Versetzte Bruchfolge, tiefer Nachschlag und auslaufende Splitter.
      snap(0,1180,47,.58)
      snap(12,435,103,.54)
      snap(52,2050,32,.51,.96)
      snap(77,820,95,.78,.85)
      snap(85,187,265,.45,.23)
      ;[96,109,131,160,198,251].forEach((ms,i)=>snap(ms,1690-i*197,41,.43/(1+i*.51),1))
    } else if (bounce) {
      // Enges, raues Knirschen beim Abprall.
      snap(0,365,153,.53,.43)
      ;[2,9,19,27,41,61,74].forEach((ms,i)=>snap(ms,1370-i*155,38,.47/(1+i*.22),1.12))
    } else {
      // Trockener Doppelknack mit einer klaren Pause vor dem zweiten Riss.
      snap(0,1380,42,.63,.92)
      snap(5,490,84,.46)
      snap(19,2020,27,.34)
      snap(48,905,62,.82,.85)
      snap(54,267,164,.41,.25)
      snap(68,1770,33,.39)
      snap(94,748,40,.23,.97)
    }
    // Spitzen vor dem gemeinsamen Limiter weich abfangen.
    for (let i=0; i<samples.length; i++) samples[i] = .69*Math.tanh(samples[i]*1.38)
    return buffer
  }

  function unlock() {
    if (!ctx) {
      const AC = window.AudioContext || window.webkitAudioContext
      if (!AC) return
      try {
        ctx = new AC({ latencyHint: 'interactive' })
      } catch { return }
      const limiter = ctx.createDynamicsCompressor()
      limiter.threshold.value = -9
      limiter.knee.value = 7
      limiter.ratio.value = 12
      limiter.attack.value = .002
      limiter.release.value = .16
      limiter.connect(bus(ctx.destination, .81))
      master = bus(limiter, document.hidden ? 0 : .91)
      fx = bus(master, fxLevel)
      music = bus(master, musicLevel)
      noise = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate)
      const data = noise.getChannelData(0)
      for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1
      for (const name of ['fracture','crunch','shatter']) boneSounds.set(name,boneSound(name,data))
      document.addEventListener('visibilitychange', () => {
        glide(master, document.hidden ? 0 : .91)
        balance()
      })
      startScore()
    }
    if (ctx.state === 'suspended' || ctx.state === 'interrupted') ctx.resume().catch(() => {})
  }

  function set(sfx, song) {
    fxLevel = clamp(sfx)
    const wasMuted = !musicLevel
    musicLevel = clamp(song)
    if (!ctx) return
    glide(fx, fxLevel)
    glide(music, musicLevel)
    if(wasMuted!==!musicLevel)startScore()
    else if(current?.element)balance()
  }

  function scene(name) {
    if (name === mode) return
    mode = name
    if (ctx) startScore()
  }

  // Each voice has its own release. All sources stop, including looping noise.
  function voice(dst, t, wave, from, to, len, level, opts = {}) {
    const { attack = .003, hold = 0, pan = 0, filter, q = .78, knee } = opts
    const source = wave === 'noise' ? ctx.createBufferSource() : ctx.createOscillator()
    let out = source
    const end = t + len
    if (wave === 'noise') {
      source.buffer = noise
      source.loop = true
    } else {
      source.type = wave
      if (opts.vibrato && len > .24) {
        const delay = Math.min(.14,len*.35)
        source.detune.setValueAtTime(0,t+delay)
        for(let u=delay+.044,j=1;u<len;u+=.044,j++) {
          source.detune.linearRampToValueAtTime(Math.sin(j*Math.PI*.5)*opts.vibrato,t+u)
        }
      }
      source.frequency.setValueAtTime(from, t)
      if (knee) source.frequency.exponentialRampToValueAtTime(knee[1], t + knee[0])
      if (to && from !== to) source.frequency.exponentialRampToValueAtTime(to, end)
    }
    if (wave === 'noise' || filter) {
      const f = ctx.createBiquadFilter()
      f.type = wave === 'noise' ? 'bandpass' : 'lowpass'
      f.Q.value = q
      f.frequency.setValueAtTime(filter ? filter[0] : from, t)
      f.frequency.exponentialRampToValueAtTime(filter ? filter[1] : to, end)
      out = out.connect(f)
    }
    if (pan && ctx.createStereoPanner) {
      const p = ctx.createStereoPanner()
      p.pan.value = pan
      out = out.connect(p)
    }
    const env = bus(dst, 0)
    out.connect(env)
    env.gain.setValueAtTime(0, t)
    env.gain.linearRampToValueAtTime(level, t + attack)
    if (hold) env.gain.linearRampToValueAtTime(level * .76, t + attack + hold)
    env.gain.exponentialRampToValueAtTime(.0001, end)
    if (wave === 'noise') source.start(t, Math.random())
    else source.start(t)
    source.stop(end + .004)
  }

  let suppressed=false
  function silent(fn) {
    suppressed=true
    try { return fn() } finally { suppressed=false }
  }

  function play(name) {
    if (suppressed) return
    if (!ctx || !fxLevel || document.hidden) return
    const t = now() + .004
    const crack = boneSounds.get(name)
    if (crack) {
      // Gleichzeitig getroffene Gegner teilen sich den Ton. Ein K. o. hat Vorrang.
      const finish = name === 'shatter'
      if (finish ? t - (last.get(name) ?? -1) < .25 : t < nextCrack) return
      nextCrack = t + (finish ? .18 : .08)
      last.set(name,t)
      const source = ctx.createBufferSource()
      source.buffer = crack
      source.playbackRate.value = .94 + Math.random()*.12
      source.connect(fx)
      source.start(t)
      return
    }
    const gap = name === 'hover' ? .075 : name === 'hit' ? .032 :
      name === 'crusher' ? .076 : name === 'rupture' || name === 'breakout' ? .16 : name === 'overkill' ? .32 : .05
    if (last.has(name) && t - last.get(name) < gap) return
    last.set(name, t)
    const r = .93 + .14 * Math.random()
    const tone = (d, wave, a, b, len, gain, opt) => voice(fx, t+d, wave, a, b, len, gain, opt)
    const air = (d, a, b, len, gain, opt) => tone(d, 'noise', a, b, len, gain, opt)
    const thud = (d, pitch, len, gain) => {
      tone(d, 'sine', pitch*r, 31, len, gain)
      tone(d, 'triangle', pitch*2.5*r, 50, len*.45, gain*.38)
    }
    const bell = (d, note, level, len = .22) => {
      tone(d, 'triangle', hz(note), 0, len, level)
      tone(d, 'sine', hz(note)*2.01, 0, len*.55, level*.45)
    }
    if (['go', 'smash', 'clash', 'ult', 'ko', 'win', 'lose', 'nova', 'counter', 'ascend', 'crusher', 'rupture', 'showdown'].includes(name) && current?.duck) {
      const duck = current.duck
      const short = name === 'smash' || name === 'crusher'
      duck.gain.cancelScheduledValues(t)
      glide(duck, short ? .84 : .72, t, .014)
      glide(duck, 1, t + (short ? .08 : name==='nova' ? .57 : .34), .14)
    }
    switch (name) {
      case 'hover':
        tone(0, 'sine', 790, 950, .057, .115, { hold: .009 })
        air(0, 4800, 2000, .035, .08)
        break
      case 'select':
        bell(0, 74, .15, .115)
        bell(.045, 81, .14)
        thud(0, 156, .13, .17)
        break
      case 'back':
        bell(0, 74, .13, .12)
        bell(.047, 69, .09)
        break
      case 'ready':
        air(0, 280, 4300, .38, .27, { attack: .16 })
        ;[62, 69, 74, 77, 81].forEach((n,i) => bell(i*.045, n, .15, .45))
        thud(.18, 155, .42, .34)
        break
      case 'tick':
        bell(0, 74, .23, .31)
        thud(0, 177, .23, .22)
        break
      case 'go':
        thud(0, 167, .61, .56)
        air(0, 5900, 570, .64, .39)
        ;[62, 69, 74, 86].forEach(n => bell(0, n, .19, .57))
        break
      case 'jump':
        air(0, 330*r, 3300, .22, .39, { attack: .038, hold: .012 })
        tone(0, 'sine', 175*r, 522, .165, .134, { hold: .029 })
        break
      case 'land':
        thud(0, 127, .13, .18)
        air(0, 930*r, 150, .145, .31)
        break
      case 'dash':
        air(0, 5400*r, 175, .3, .45, { attack: .036 })
        tone(0, 'triangle', 820*r, 45, .24, .13, { attack: .018 })
        air(.065, 650, 4700, .19, .21)
        break
      case 'swing':
      case 'heavy': {
        const big = name === 'heavy'
        air(0, 660*r, 6500, big ? .26 : .14, .37, { attack: big ? .08 : .044 })
        air(.043, 2500*r, 127, big ? .32 : .19, .34)
        if (big) thud(.07, 195, .28, .28)
        break
      }
      case 'hit':
        thud(0, 162, .174, .48)
        air(0, 4270*r, 630, .104, .58)
        air(.014, 950*r, 260, .156, .5)
        break
      case 'smash':
        thud(0, 140, .42, .62)
        air(0, 4000*r, 310, .215, .65)
        air(.035, 711, 80, .56, .65)
        tone(.017, 'sawtooth', 255*r, 45, .29, .21, { filter: [1450, 90] })
        break
      case 'crusher':
        // A tight crack leads the body of the hit by a few milliseconds.
        air(0,5400*r,1280,.091,.59,{attack:.0015,hold:.006})
        tone(.003,'triangle',720*r,84,.142,.31,{knee:[.027,186*r]})
        tone(.006,'sine',210*r,45,.37,.6,{knee:[.048,76*r],hold:.047})
        air(.019,1720*r,210,.253,.45,{hold:.017})
        break
      case 'rupture':
        // Low pressure wave followed by two widening trails of falling debris.
        tone(0,'sine',148*r,32,.85,.49,{knee:[.071,59*r],hold:.099})
        tone(.012,'sawtooth',246*r,57,.51,.21,{knee:[.086,114],filter:[1360,118]})
        air(0,3600*r,185,.34,.56,{hold:.012})
        air(.038,555,79,.86,.71,{hold:.078})
        air(.095,4610*r,510,.23,.28,{pan:-.53})
        air(.173,3110*r,390,.32,.24,{pan:.61})
        break
      case 'overkill':
        // The K.O. cue supplies the bass. Add a metallic streak and its echo.
        air(0,7900,2110,.28,.29,{attack:.014})
        tone(.013,'triangle',1530*r,242,.39,.145,{knee:[.041,917],pan:-.32})
        tone(.143,'sine',1170,1046,.89,.168,{knee:[.032,1046],hold:.051,pan:.38})
        tone(.161,'sine',1590,1568,.82,.123,{hold:.042,pan:-.38})
        air(.116,3900,220,.76,.32,{attack:.057})
        break
      case 'charge':
        tone(0, 'triangle', 147, 880, .66, .15, { attack: .42 })
        tone(0, 'sine', 222, 887, .62, .115, { attack: .34 })
        air(0, 150, 4900, .78, .25, { attack: .52 })
        break
      case 'riftOpen':
        // Der Kern zieht Luft ein und rastet mit einem hellen Klirren ein.
        air(0,260,4850,.39,.37,{attack:.24})
        tone(0,'triangle',118,710,.37,.23,{attack:.23,knee:[.26,705]})
        tone(.24,'sine',732,702,.31,.17,{hold:.032})
        tone(.249,'sine',1730,1690,.23,.099)
        break
      case 'riftTake':
        // Schneller Energieschub mit dem Oberton des Kerns.
        tone(0,'sine',215,66,.205,.4,{knee:[.04,93]})
        air(0,930,6100,.18,.34,{attack:.034})
        tone(.008,'triangle',255,1870,.18,.25,{knee:[.084,1610],hold:.078})
        tone(.088,'sine',1675,1700,.25,.15,{hold:.026})
        break
      case 'breakout':
        // Breite Druckwelle mit rauer Mitte für kleine Lautsprecher.
        air(0,5100,380,.25,.61,{hold:.012})
        tone(.004,'sine',192,39,.36,.55,{knee:[.046,81],hold:.039})
        tone(.008,'sawtooth',337,75,.29,.26,{filter:[2050,195],hold:.033})
        air(.052,370,2790,.31,.47,{attack:.049})
        break
      case 'showdown':
        // Zwei gegenläufige Schnitte treffen sich im Schlussakzent.
        air(0,670,7050,.17,.49,{attack:.056,pan:-.58})
        air(.108,6400,310,.35,.55,{hold:.027,pan:.58})
        tone(.112,'sine',178,40,.46,.52,{knee:[.073,67],hold:.081})
        tone(.119,'sawtooth',267,64,.39,.24,{filter:[1510,133],hold:.065})
        tone(.126,'triangle',2330,723,.414,.18,{knee:[.025,910],hold:.046})
        break
      case 'shot':
        tone(0, 'sawtooth', 915*r, 48, .28, .185, { filter: [2400, 181] })
        air(0, 1900, 305, .22, .33)
        thud(0, 142, .24, .24)
        break
      case 'beam':
        thud(0, 178, .37, .42)
        air(0, 3800, 560, .64, .42, { hold: .14 })
        for (const f of [130, 136]) tone(0, 'sawtooth', f, 47, .7, .145,
          { filter: [2230, 180], hold: .18, pan: f === 130 ? -.44 : .44 })
        tone(0, 'sine', 1380, 116, .35, .12)
        break
      case 'nova':
        // Two converging tones, an instant of silence, then a wide detonation.
        for (const side of [-1,1]) {
          tone(0,'triangle',side<0 ? 98 : 1568,392,.34,.19,{attack:.255,pan:side*.67})
          air(0,260,4800,.37,.29,{attack:.26,pan:side*.49})
          tone(.37,'sawtooth',side<0 ? 148 : 222,39,1.08,.19,
            {hold:.12,filter:[2700,102],pan:side*.65})
          air(.37,6200,170,1.2,.42,{pan:side*.7})
        }
        thud(.37,179,.94,.61)
        ;[62,69,81,86].forEach((n,i)=>bell(.37+i*.028,n,.12,1.18))
        break
      case 'counter':
        air(0,3800,170,.089,.53)
        thud(.056,160,.26,.4)
        ;[871,1321,2181,3509].forEach((p,i)=>{
          tone(0,'sine',p*.88,p,.46,.135/(i+1),{knee:[.022,p],pan:i%2 ? .39 : -.39})
        })
        air(.061,4700,440,.22,.34,{attack:.017})
        break
      case 'ascend':
        thud(0,114,.65,.41)
        air(0,181,4600,.75,.3,{attack:.44})
        ;[50,57,62,65,69,74,81].forEach((n,i)=>{
          bell(i*.062,n,.117,1.07)
          tone(i*.05,'triangle',hz(n-13),hz(n-12),1,.113,
            {attack:.11,hold:.26,pan:(i-3)*.21})
        })
        air(.43,9800,7300,1.19,.14)
        break
      case 'ult':
        air(0, 170, 5900, .53, .46, { attack: .29 })
        ;[38, 50, 57, 62].forEach((n, i) => {
          tone(.04*i, 'sawtooth', hz(n)*.74, hz(n)*1.3, .58, .134,
            { attack: .21, filter: [470, 2200], pan: i%2 ? .43 : -.43 })
        })
        thud(.29, 160, .76, .61)
        air(.29, 5500, 154, .81, .52)
        bell(.29, 86, .15, .82)
        break
      case 'block':
      case 'clash': {
        const big = name === 'clash'
        thud(0, big ? 203 : 307, big ? .39 : .14, big ? .48 : .25)
        air(0, 5300, 830, big ? .52 : .14, big ? .64 : .35)
        ;[660, 1041, 1582, 2548].forEach((f, i) =>
          tone(0, 'sine', f*r, f*r*.92, (big ? .92 : .34)/(1+i*.29), .155/(1+i*.48)))
        if (big) air(.08, 752, 3900, .42, .28, { attack: .16 })
        break
      }
      case 'break':
        thud(0, 190, .29, .34)
        for (let i=0; i<7; i++) {
          const d = i*.034 + Math.random()*.035
          air(d, 650+Math.random()*4500, 350, .099, .38/(1+i*.14),
            { pan: Math.random()-.5 })
        }
        break
      case 'ricochet':
        thud(0,240,.32,.53)
        air(.002,4100,260,.13,.47)
        tone(.032,'triangle',1150,310,.26,.19,{knee:[.056,1810]})
        bell(.063,89,.22,.34)
        bell(.117,96,.17,.35)
        break
      case 'slam':
        thud(0,242,.46,.56)
        thud(.056,173,.38,.43)
        air(.009,2300,120,.37,.59)
        for(let j=0;j<4;j++)air(j*.037,5500,550,.08,.17,{pan:j*.3-.5})
        break
      case 'ko':
        thud(0, 168, .83, .65)
        air(0, 2810, 150, .81, .53)
        tone(0, 'sawtooth', 147, 36, .87, .23, { filter: [1550, 80] })
        tone(.076, 'triangle', 442, 56, .72, .19)
        break
      case 'win':
      case 'lose': {
        const win = name === 'win'
        const notes = win ? [62, 69, 74, 76, 81, 86] : [74, 69, 65, 64, 60, 57]
        notes.forEach((n,i) => bell(i*(win ? .085 : .13), n, .18, i===5 ? 1.4 : .66))
        thud(0, 132, .48, .29)
        break
      }
    }
  }


  // Keep at most two decoded tracks, including the currently audible one.
  const buffers=new Map()
  async function load(id,url){
    if(!buffers.has(id)){
      while(buffers.size>=2)buffers.delete(buffers.keys().next().value)
      buffers.set(id,fetch(url).then(r=>{
        if(!r.ok)throw Error(r.status)
        return r.arrayBuffer()
      }).then(data=>ctx.decodeAudioData(data)))
    }
    return buffers.get(id)
  }
  function balance(){
    if(!current)return
    const active=mode==='fight'?intensity:0
    const level=mode==='pause'?.32:mode==='result'?.66:.94+active*.045
    if(current.element){
      current.element.volume=document.hidden?0:clamp(musicLevel*level*.81)
      return
    }
    const {mix,bass,filter}=current
    glide(mix,level,now(),.12)
    bass.gain.setTargetAtTime(active*1.55,now(),.15)
    filter.frequency.setTargetAtTime(mode==='pause'?950:19000,now(),.11)
  }
  function fade(){
    if(!current)return
    const {source,mix,element}=current
    if(element)element.pause()
    else{
      glide(mix,0,now(),.075)
      source.stop(now()+.51)
    }
    current=null
  }
  async function startScore(){
    const id=musicLevel&&mode!=='off'?songIndex():0
    if(id===pending && pending)return
    const token=++serial
    pending=0
    if(!id){fade();return}
    if(current?.id===id){balance();return}
    pending=id
    const url=musicURL(files[id])
    try{
      const buffer=await load(id,url)
      if(serial!==token)return
      const source=ctx.createBufferSource(),bass=ctx.createBiquadFilter(),filter=ctx.createBiquadFilter()
      source.buffer=buffer
      source.loop=true
      bass.type='lowshelf'
      bass.frequency.value=180
      filter.type='lowpass'
      filter.Q.value=-2
      filter.frequency.value=19000
      const mix=bus(music,0),duck=bus(mix,1)
      source.connect(bass).connect(filter).connect(duck)
      source.onended=()=>{source.disconnect();mix.disconnect()}
      source.start()
      fade()
      current={source,id,mix,duck,bass,filter,start:now()}
    }catch(e){
      // Loading index.html from an unpacked source folder can block file fetches.
      buffers.delete(id)
      if(serial!==token)return
      const element=new Audio(url)
      element.loop=true
      fade()
      current={id,element}
      element.play().catch(()=>{if(current?.element===element)current=null})
    }
    pending=0
    balance()
  }
  return {unlock,set,scene,play,silent,track,score,tracks,
    songName:map=>tracks[selection||arenaSong[map]],
    get playing(){return current?.id||0},
    get position(){
      if(!current)return 0
      return current.element?current.element.currentTime:(now()-current.start)%current.source.buffer.duration
    }}
})()
