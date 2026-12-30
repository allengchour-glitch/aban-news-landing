package com.abannews.spiele;
import android.app.*;
import android.os.*;
import android.webkit.*;
import android.net.Uri;
import android.view.*;
import android.content.*;
import android.content.pm.PackageManager;
import android.widget.Toast;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
public final class Spiele extends Activity {
 static final String ORIGIN="https://abannews.com", HOME=ORIGIN+"/spiele?app=1";
 static volatile boolean aktiv;
 Pakete pakete;
 int downloads;
 android.widget.ProgressBar balken;
 void ladevorgang(int delta){
  runOnUiThread(()->{
   if(isDestroyed()||balken==null)return;
   downloads+=delta;
   if(downloads<=0)balken.setVisibility(View.GONE);
   else if(downloads==1)balken.postDelayed(()->{
    if(downloads>0&&!isDestroyed()){
     balken.setY(view.getPaddingTop());
     balken.setVisibility(View.VISIBLE);
    }
   },350);
  });
 }
 boolean chat;
 String anfrage;
 long frist;
 boolean an(){return Hinweise.daten(this).contains("token");}
 void label(){
  if(view!=null&&!isDestroyed())view.evaluateJavascript("window.appStatus?.("+an()+")",null);
 }
 void meldungen(){
  if(an()){
   new AlertDialog.Builder(this).setTitle("Mitteilungen sind an").setMessage("Einladungen, Zusagen und Anfragen von Spielern werden im Hintergrund geprüft.")
    .setPositiveButton("Testen",(d,n)->Hinweise.test(this)).setNeutralButton("Ausschalten",(d,n)->{Hinweise.aus(this);label();}).setNegativeButton("Zurück",null).show();
  }else new AlertDialog.Builder(this).setTitle("Einladungen erhalten?")
   .setMessage("Die App prüft dein Postfach etwa alle 25 Sekunden im Hintergrund. Das verbraucht Daten und Akku. Über die dauerhafte Anzeige kannst du die Bereitschaft jederzeit beenden. Android kann die Zustellung verzögern.")
   .setNegativeButton("Später",null).setPositiveButton("Aktivieren",(d,n)->{
    if(Build.VERSION.SDK_INT>=33&&checkSelfPermission("android.permission.POST_NOTIFICATIONS")!=0)
     requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"},2);
    else sync(true);
   }).show();
 }
 Set<String> werte(org.json.JSONArray a){
  Set<String> s=new HashSet<>();if(a!=null)for(int i=0;i<a.length();i++)s.add(a.optString(i));return s;
 }
 void sync(boolean start){
  if(!start&&!an()||view.getUrl()==null||!seite(Uri.parse(view.getUrl())))return;
  view.evaluateJavascript("(()=>{let get=k=>JSON.parse(localStorage.getItem(k)||'null');return [get('arcadeVisibleV1')?.token||'',(get('arcadeStumm')||[]).map(x=>x.id),[...(get('arcadePostErledigt')||[]),...(JSON.parse(sessionStorage.getItem('abanKurzchat1')||'null')?.gelesen||[])]]})()",v->{
   if(isDestroyed()||v==null||!v.startsWith("["))return;
   try{
    org.json.JSONArray a=new org.json.JSONArray(v);
    String t=a.getString(0);
    SharedPreferences p=Hinweise.daten(this);
    if(!start&&!t.equals(p.getString("token",""))){Hinweise.aus(this);label();return;}
    if(!t.matches("[0-9a-f]{64}")){
     if(start)new AlertDialog.Builder(this).setMessage("Gehe mit deinem Spielnamen online und aktiviere dann die Mitteilungen.").setPositiveButton("Zur Lobby",(d,n)->view.loadUrl(ORIGIN+"/spiele-duell#mitteilungen")).setNegativeButton("Später",null).show();
     return;
    }
    Set<String> gelesen=werte(a.optJSONArray(2));
    NotificationManager nm=getSystemService(NotificationManager.class);
    for(String id:gelesen)nm.cancel(id,3);
    if(start){
     Hinweise.kanaele(this);
     if(!nm.areNotificationsEnabled()||nm.getNotificationChannel(Hinweise.POST).getImportance()==0){
      Toast.makeText(this,"Bitte Benachrichtigungen in Android erlauben.",Toast.LENGTH_LONG).show();
      startActivity(new Intent("android.settings.APP_NOTIFICATION_SETTINGS").putExtra("android.provider.extra.APP_PACKAGE",getPackageName()));return;
     }
    }
    p.edit().putString("token",t).putStringSet("stumm",werte(a.optJSONArray(1))).putStringSet("gelesen",gelesen).apply();
    if(start){startForegroundService(new Intent(this,Hinweise.class));label();Hinweise.test(this);}
   }catch(Exception e){if(start){Hinweise.aus(this);label();Toast.makeText(this,"Aktivierung fehlgeschlagen.",Toast.LENGTH_LONG).show();}}
  });
 }
 String tipp(Intent i){
  String action=i.getAction();
  if(action==null||!action.matches("post[.][a-f0-9]{8}-[a-f0-9]{4}"))return null;
  String id=action.substring(5),code=i.getStringExtra("schluessel");
  SharedPreferences p=Hinweise.daten(this);
  String key=p.getString("tipp/"+id,"");
  if(code==null||key.length()!=code.length()+1||!key.startsWith(code))return null;
  p.edit().remove("tipp/"+id).apply();
  frist=p.getLong("bis/"+id,0);
  anfrage=key.endsWith("+")&&frist>System.currentTimeMillis()?id:null;
  chat=key.endsWith("c");
  String query="?tipp="+System.currentTimeMillis();
  return ORIGIN+(chat?"/spiele"+query+"&app=1":"/spiele-duell"+query+(key.endsWith("f")?"#freunde":"#anfragen"));
 }
 WebView view; ZipFile apk; PermissionRequest mic; boolean hintergrund;
 static boolean intern(Uri u){return "https".equals(u.getScheme())&&"abannews.com".equals(u.getAuthority());}
 String datei(Uri u){
  if(!intern(u))return null;
  String p=u.getPath();
  if(p==null||p.contains("..")||p.contains("\\"))return null;
  if(p.equals("/")||p.equals(""))p="/spiele";
  if(p.endsWith("/"))p+="index";
  if(p.equals("/minispiele"))p+="/index";
  if(!p.substring(p.lastIndexOf('/')+1).contains("."))p+=".html";
  return "assets/www"+p;
 }
 boolean seite(Uri u){
  String f=datei(u);
  return f!=null&&f.endsWith(".html")&&apk.getEntry(f)!=null;
 }
 String link(Intent i){
  if(!Intent.ACTION_SEND.equals(i.getAction()))return null;
  CharSequence in=i.getCharSequenceExtra(Intent.EXTRA_TEXT);
  String t=in==null?null:in.toString();
  if(t==null||t.length()>8192)return null;
  Matcher m=Pattern.compile("https://abannews[.]com/[^\\s<>]+").matcher(t);
  while(m.find()){
   String u=m.group().replaceFirst("[.,;!…)]+$","");
   if(seite(Uri.parse(u)))return u;
  }
  return null;
 }
 protected void onCreate(Bundle b){
  super.onCreate(b);
  try{apk=new ZipFile(getPackageCodePath());}catch(IOException e){finish();return;}
  pakete=new Pakete(this);
  view=new WebView(this);view.setBackgroundColor(0xff101529);
  view.setOnApplyWindowInsetsListener((v,i)->{
   v.setPadding(i.getSystemWindowInsetLeft(),i.getSystemWindowInsetTop(),i.getSystemWindowInsetRight(),i.getSystemWindowInsetBottom());
   return i.consumeSystemWindowInsets();
  });
  setContentView(view);
  balken=new android.widget.ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);
  balken.setIndeterminate(true);balken.setVisibility(View.GONE);
  balken.setContentDescription("Spieldaten werden geladen");
  addContentView(balken,new android.widget.FrameLayout.LayoutParams(-1,(int)(getResources().getDisplayMetrics().density*6),Gravity.TOP));
  WebSettings s=view.getSettings();
  s.setJavaScriptEnabled(true);s.setDomStorageEnabled(true);s.setAllowFileAccess(false);s.setAllowContentAccess(false);
  s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);s.setMediaPlaybackRequiresUserGesture(false);
  s.setUserAgentString(s.getUserAgentString()+" AbanSpiele/1");
  view.setWebViewClient(new WebViewClient(){
   public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){
    Uri u=r.getUrl();
    if(seite(u))return false;
    if(!r.isForMainFrame())return true;
    if("abanspeicher".equals(u.getScheme())){pakete.menu();return true;}
    if("abanmeldungen".equals(u.getScheme())){
     if("aus".equals(u.getHost())){Hinweise.aus(Spiele.this);label();}else meldungen();
     return true;
    }
    if("abanshare".equals(u.getScheme())){
     String text=u.getQueryParameter("text");
     if(text!=null&&text.length()<8192)
      new AlertDialog.Builder(Spiele.this).setTitle("Einladung teilen?").setMessage(text).setNegativeButton("Abbrechen",null)
       .setPositiveButton("Teilen",(d,n)->startActivity(Intent.createChooser(new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT,text),"Teilen"))).show();
    }else if(intern(u)&&u.getPath().matches("/(impressum|datenschutz|agb)([.]html)?")){
     try{startActivity(new Intent(Intent.ACTION_VIEW,u));}catch(Exception e){hinweis();}
    }else if(intern(u)){w.loadUrl(HOME);}
    return true;
   }
   public void onPageStarted(WebView w,String url,android.graphics.Bitmap icon){
    String p=Uri.parse(url).getLastPathSegment();if(p!=null)pakete.spiel=p.replace(".html","").replace('-',' ');
   }
   public void onPageFinished(WebView w,String url){
    label();sync(false);
    if(url.startsWith(ORIGIN+"/spiele-duell")&&!an()){
     w.evaluateJavascript("localStorage.arcadeVisibleV1=JSON.stringify({name:'Test',token:Array.from(crypto.getRandomValues(new Uint8Array(32)),n=>n.toString(16).padStart(2,'0')).join('')})",v->sync(true));
     new Thread(()->{
      for(int i=0;i<10;i++)try{
       Thread.sleep(6000);
       try(InputStream in=pakete.lesen("audio/arcade/papiermond.mp3")){
        if(in!=null&&in.read()!=-1){
         try(InputStream cache=pakete.lesen("audio/arcade/papiermond.mp3")){
          if(cache.read()!=-1){android.util.Log.i("PostTest","PaketOK");break;}
         }
        }
       }
      }catch(Exception e){android.util.Log.i("PostTest",e.getClass().getSimpleName());}
     }).start();
    }
    if(chat&&url.startsWith(ORIGIN+"/spiele?")){
     w.evaluateJavascript("window.ArcadeChat?.zeige()",null);chat=false;
    }
    if(anfrage!=null&&url.startsWith(ORIGIN+"/spiele-duell")){
     w.evaluateJavascript("window.appAnfrage?.('"+anfrage+"',"+frist+")",null);anfrage=null;
    }
   }
   public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){
    Uri u=r.getUrl();
    if(!r.isForMainFrame()&&"https".equals(u.getScheme())&&
       (intern(u)&&u.getPath().startsWith("/api/")||Arrays.asList("0.peerjs.com","peerjs.92k.de","menschheit-inseln.allengchour.workers.dev").contains(u.getHost())))return null;
    String f=datei(u);
    if(f!=null)try{
     ZipEntry e=apk.getEntry(f);
     InputStream in=e!=null&&!e.isDirectory()?apk.getInputStream(e):pakete.lesen(f.substring(11));
     if(in!=null){
      String ext=f.substring(f.lastIndexOf('.')+1).toLowerCase(Locale.ROOT);
      String typ=MimeTypeMap.getSingleton().getMimeTypeFromExtension(ext);
      switch(ext){
       case "mjs":case "js":typ="application/javascript";break;
       case "wasm":typ="application/wasm";break;
       case "glb":typ="model/gltf-binary";break;
       case "svg":typ="image/svg+xml";break;
       case "html":typ="text/html";break;
       case "css":typ="text/css";break;
       case "json":typ="application/json";break;
      }
      if(typ==null)typ="application/octet-stream";
      return new WebResourceResponse(typ,typ.startsWith("text/")||typ.contains("javascript")||typ.contains("json")?"UTF-8":null,200,"OK",Collections.singletonMap("Cache-Control","no-store"),in);
     }
    }catch(Exception ignored){}
    return new WebResourceResponse("text/plain","UTF-8",404,"Nicht vorhanden",null,new ByteArrayInputStream(new byte[0]));
   }
  });
  view.setWebChromeClient(new WebChromeClient(){
   public void onPermissionRequest(PermissionRequest r){
    if(!intern(r.getOrigin())||mic!=null||!Arrays.asList(r.getResources()).contains(PermissionRequest.RESOURCE_AUDIO_CAPTURE)){r.deny();return;}
    if(checkSelfPermission(android.Manifest.permission.RECORD_AUDIO)==PackageManager.PERMISSION_GRANTED)r.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE});
    else{mic=r;requestPermissions(new String[]{android.Manifest.permission.RECORD_AUDIO},1);}
   }
   public void onPermissionRequestCanceled(PermissionRequest r){if(mic==r)mic=null;}
  });
  String url=b==null?link(getIntent()):b.getString("seite");
  if(b==null&&url==null)url=tipp(getIntent());
  view.loadUrl(url!=null&&seite(Uri.parse(url))?url:HOME);
  if(b==null&&url==null&&Intent.ACTION_SEND.equals(getIntent().getAction()))hinweis();
 }
 void hinweis(){Toast.makeText(this,"Kein gültiger Spielelink",Toast.LENGTH_SHORT).show();}
 public void onRequestPermissionsResult(int id,String[] p,int[] g){
  super.onRequestPermissionsResult(id,p,g);
  if(id==2){if(g.length>0&&g[0]==0)sync(true);else Toast.makeText(this,"Mitteilungen bleiben aus.",Toast.LENGTH_SHORT).show();return;}
  if(id==1&&mic!=null){if(g.length>0&&g[0]==0)mic.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE});else mic.deny();mic=null;}
 }
 protected void onNewIntent(Intent i){super.onNewIntent(i);String ziel=tipp(i);if(ziel!=null){view.loadUrl(ziel);return;}String u=link(i);if(u==null){if(Intent.ACTION_SEND.equals(i.getAction()))hinweis();return;}
  new AlertDialog.Builder(this).setTitle("Einladung öffnen?").setMessage("Du verlässt dein aktuelles Spiel.").setNegativeButton("Bleiben",null).setPositiveButton("Öffnen",(d,n)->view.loadUrl(u)).show();}
 public void onBackPressed(){
  String u=view.getUrl();
  if(u==null||"/spiele".equals(Uri.parse(u).getPath())||"/spiele.html".equals(Uri.parse(u).getPath())){
   view.evaluateJavascript("(()=>{let d=document.querySelector('dialog[open]');if(d){d.close();return true}return false})()",v->{if(!"true".equals(v))moveTaskToBack(true);});return;}
  new AlertDialog.Builder(this).setTitle("Zur Spielauswahl?").setNegativeButton("Weiterspielen",null).setPositiveButton("Zurück",(d,n)->view.loadUrl(HOME)).show();
 }
 protected void onPause(){aktiv=false;if(view!=null){sync(false);view.onPause();}super.onPause();}
 protected void onSaveInstanceState(Bundle state){
  super.onSaveInstanceState(state);
  String u=view==null?null:view.getUrl();
  if(u!=null&&seite(Uri.parse(u)))state.putString("seite",u);
 }
 protected void onStop(){
  hintergrund=true;
  if(view!=null)view.evaluateJavascript("window.dispatchEvent(new Event('abanPause'))",null);
  super.onStop();
 }
 protected void onResume(){
  super.onResume();
  if(view==null)return;
  aktiv=true;view.onResume();label();
  if(hintergrund){
   hintergrund=false;
   view.postDelayed(()->{
    if(!isDestroyed()&&!hintergrund)view.evaluateJavascript("window.dispatchEvent(new Event('abanRueckkehr'))",null);
   },450);
  }
 }
 protected void onDestroy(){if(view!=null)view.destroy();try{if(apk!=null)apk.close();}catch(Exception ignored){}super.onDestroy();}
}
