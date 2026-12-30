package com.abannews.spiele;
import android.app.*;
import android.content.*;
import android.os.*;
import java.util.*;
import java.net.*;
import java.io.*;
import org.json.*;

public final class Hinweise extends Service {
 static final String STATUS="bereitschaft",POST="einladungen";
 static SharedPreferences daten(Context c){return c.getSharedPreferences("hinweise",0);}
 static void aus(Context c){
  daten(c).edit().clear().apply();
  c.stopService(new Intent(c,Hinweise.class));
  c.getSystemService(NotificationManager.class).cancelAll();
 }
 static void kanaele(Context c){
  NotificationManager nm=c.getSystemService(NotificationManager.class);
  nm.createNotificationChannel(new NotificationChannel(STATUS,"Bereitschaft",NotificationManager.IMPORTANCE_LOW));
  nm.createNotificationChannel(new NotificationChannel(POST,"Freunde und Einladungen",NotificationManager.IMPORTANCE_HIGH));
 }
 static Notification.Builder basis(Context c,String kanal,String titel,String text){
  int icon=c.getResources().getIdentifier("einladung","drawable",c.getPackageName());
  return new Notification.Builder(c,kanal).setColor(0xff18aa95).setSmallIcon(icon==0?c.getApplicationInfo().icon:icon)
   .setContentTitle(titel).setContentText(text).setVisibility(Notification.VISIBILITY_PRIVATE);
 }
 static void test(Context c){
  kanaele(c);
  c.getSystemService(NotificationManager.class).notify(2,basis(c,POST,"Aban News Spiele","Test erfolgreich. Hier erscheinen deine Einladungen.").setTimeoutAfter(15000).build());
 }
 Thread thread;
 volatile boolean ende;
 public IBinder onBind(Intent i){return null;}
 public int onStartCommand(Intent i,int flags,int id){
  if(i!=null&&"aus".equals(i.getAction())){aus(this);return START_NOT_STICKY;}
  kanaele(this);
  PendingIntent stop=PendingIntent.getService(this,0,new Intent(this,Hinweise.class).setAction("aus"),PendingIntent.FLAG_IMMUTABLE);
  startForeground(1,basis(this,STATUS,"Für Freunde erreichbar","Einladungen werden im Hintergrund geprüft.")
   .setOngoing(true).addAction(new Notification.Action.Builder((android.graphics.drawable.Icon)null,"Ausschalten",stop).build()).build());
  if(thread==null){thread=new Thread(this::lauf);thread.start();}
  return START_STICKY;
 }
 public void onDestroy(){ende=true;if(thread!=null)thread.interrupt();super.onDestroy();}
 void lauf(){
  SharedPreferences p=daten(this);
  int zeit=25;
  while(!ende){
   String token=p.getString("token","");
   if(token.isEmpty()){stopSelf();return;}
   try{
    if(!Spiele.aktiv){
     JSONArray briefe=holen(token);
     android.util.Log.i("PostTest","ServerOK");
     briefe.put(new JSONObject().put("id","12345678-abcd").put("zeit",System.currentTimeMillis()).put("art","einladung").put("spiel","spielraum").put("freund",true));
     if(!ende&&!Spiele.aktiv&&token.equals(p.getString("token","")))anzeigen(briefe);
    }
    zeit=25;
   }catch(Exception e){android.util.Log.i("PostTest",e.getClass().getSimpleName());zeit=Math.min(120,zeit*2);}
   try{Thread.sleep(zeit*1000);}catch(InterruptedException e){return;}
  }
 }
 JSONArray holen(String token)throws Exception{
  HttpURLConnection c=(HttpURLConnection)new URL(Spiele.ORIGIN+"/api/arcade-online").openConnection();
  try{
   c.setConnectTimeout(8000);c.setReadTimeout(10000);c.setInstanceFollowRedirects(false);
   c.setRequestMethod("POST");c.setDoOutput(true);c.setUseCaches(false);
   c.setRequestProperty("Origin",Spiele.ORIGIN);c.setRequestProperty("Sec-Fetch-Site","same-origin");
   c.setRequestProperty("User-Agent","Android AbanSpiele/1");c.setRequestProperty("X-Aban-App","android-1");
   c.setRequestProperty("Content-Type","application/json");
   byte[] body=new JSONObject().put("action","holen").put("token",token).toString().getBytes("UTF-8");
   c.setFixedLengthStreamingMode(body.length);
   try(OutputStream out=c.getOutputStream()){out.write(body);}
   ByteArrayOutputStream buf=new ByteArrayOutputStream();
   try(InputStream in=c.getInputStream()){Pakete.kopie(in,buf,256*1024);}
   return new JSONObject(buf.toString("UTF-8")).getJSONArray("post");
  }finally{c.disconnect();}
 }
 void anzeigen(JSONArray post)throws Exception{
  SharedPreferences p=daten(this);
  long jetzt=System.currentTimeMillis();
  for(String key:p.getAll().keySet())if(key.startsWith("bis/")&&p.getLong(key,0)<=jetzt)
   p.edit().remove(key).remove("tipp/"+key.substring(4)).apply();
  for(int j=0;j<post.length();j++){
   JSONObject b=post.getJSONObject(j);
   String id=b.optString("id"),art=b.optString("art");
   boolean raum="einladung".equals(art)&&b.optBoolean("freund")&&"spielraum".equals(b.optString("spiel"));
   if(!raum&&!"freund".equals(art)&&!"chatfrage".equals(art)&&!"ja".equals(art)&&!"einladung".equals(art))continue;
   long bis=b.optLong("zeit")+180000;
   if(!id.matches("[a-f0-9]{8}-[a-f0-9]{4}")||bis<=jetzt||bis>jetzt+210000||p.contains("bis/"+id)
    ||p.getStringSet("stumm",Collections.emptySet()).contains(b.optString("von"))
    ||p.getStringSet("gelesen",Collections.emptySet()).contains(id))continue;
   String code=UUID.randomUUID().toString();
   String titel="freund".equals(art)?"Freundschaftsanfrage":"chatfrage".equals(art)?"Neue Chatanfrage":"ja".equals(art)?"Einladung angenommen":"Spieleinladung";
   Intent i=new Intent(this,Spiele.class).setAction("post."+id).putExtra("schluessel",code);
   PendingIntent tap=PendingIntent.getActivity(this,0,i,PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT);
   p.edit().putLong("bis/"+id,bis).putString("tipp/"+id,code+(raum?"+":"chatfrage".equals(art)?"c":"freund".equals(art)?"f":"-")).apply();
   getSystemService(NotificationManager.class).notify(id,3,basis(this,POST,titel,raum?"Tippen und dem Freundesraum beitreten":"chatfrage".equals(art)?"Tippen und im Chat ansehen":"Tippen und in der Lobby ansehen")
    .setContentIntent(tap).setAutoCancel(true).setTimeoutAfter(bis-jetzt).build());
  }
 }
}
