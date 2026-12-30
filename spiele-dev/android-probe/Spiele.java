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
  view=new WebView(this);view.setBackgroundColor(0xff101529);
  view.setOnApplyWindowInsetsListener((v,i)->{
   v.setPadding(i.getSystemWindowInsetLeft(),i.getSystemWindowInsetTop(),i.getSystemWindowInsetRight(),i.getSystemWindowInsetBottom());
   return i.consumeSystemWindowInsets();
  });
  setContentView(view);
  WebSettings s=view.getSettings();
  s.setJavaScriptEnabled(true);s.setDomStorageEnabled(true);s.setAllowFileAccess(false);s.setAllowContentAccess(false);
  s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);s.setMediaPlaybackRequiresUserGesture(false);
  s.setUserAgentString(s.getUserAgentString()+" AbanSpiele/1");
  view.setWebViewClient(new WebViewClient(){
   public boolean shouldOverrideUrlLoading(WebView w,WebResourceRequest r){
    Uri u=r.getUrl();
    if(seite(u))return false;
    if(!r.isForMainFrame())return true;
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
   public WebResourceResponse shouldInterceptRequest(WebView w,WebResourceRequest r){
    Uri u=r.getUrl();
    if(!r.isForMainFrame()&&"https".equals(u.getScheme())&&
       (intern(u)&&u.getPath().startsWith("/api/")||Arrays.asList("0.peerjs.com","peerjs.92k.de","menschheit-inseln.allengchour.workers.dev").contains(u.getHost())))return null;
    String f=datei(u);
    if(f!=null)try{
     ZipEntry e=apk.getEntry(f);
     if(e!=null&&!e.isDirectory()){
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
      return new WebResourceResponse(typ,typ.startsWith("text/")||typ.contains("javascript")||typ.contains("json")?"UTF-8":null,200,"OK",Collections.singletonMap("Cache-Control","no-store"),apk.getInputStream(e));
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
  view.loadUrl(url!=null&&seite(Uri.parse(url))?url:HOME);
  if(b==null&&url==null&&Intent.ACTION_SEND.equals(getIntent().getAction()))hinweis();
 }
 void hinweis(){Toast.makeText(this,"Kein gültiger Spielelink",Toast.LENGTH_SHORT).show();}
 public void onRequestPermissionsResult(int id,String[] p,int[] g){
  super.onRequestPermissionsResult(id,p,g);
  if(id==1&&mic!=null){if(g.length>0&&g[0]==0)mic.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE});else mic.deny();mic=null;}
 }
 protected void onNewIntent(Intent i){super.onNewIntent(i);String u=link(i);if(u==null){if(Intent.ACTION_SEND.equals(i.getAction()))hinweis();return;}
  new AlertDialog.Builder(this).setTitle("Einladung öffnen?").setMessage("Du verlässt dein aktuelles Spiel.").setNegativeButton("Bleiben",null).setPositiveButton("Öffnen",(d,n)->view.loadUrl(u)).show();}
 public void onBackPressed(){
  String u=view.getUrl();
  if(u==null||"/spiele".equals(Uri.parse(u).getPath())||"/spiele.html".equals(Uri.parse(u).getPath())){
   view.evaluateJavascript("(()=>{let d=document.querySelector('dialog[open]');if(d){d.close();return true}return false})()",v->{if(!"true".equals(v))moveTaskToBack(true);});return;}
  new AlertDialog.Builder(this).setTitle("Zur Spielauswahl?").setNegativeButton("Weiterspielen",null).setPositiveButton("Zurück",(d,n)->view.loadUrl(HOME)).show();
 }
 protected void onPause(){if(view!=null)view.onPause();super.onPause();}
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
  view.onResume();
  if(hintergrund){
   hintergrund=false;
   view.postDelayed(()->{
    if(!isDestroyed()&&!hintergrund)view.evaluateJavascript("window.dispatchEvent(new Event('abanRueckkehr'))",null);
   },450);
  }
 }
 protected void onDestroy(){if(view!=null)view.destroy();try{if(apk!=null)apk.close();}catch(Exception ignored){}super.onDestroy();}
}
