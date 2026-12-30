package com.abannews.spiele;
import android.app.*;
import android.content.*;
import android.widget.Toast;
import java.io.*;
import java.net.*;
import java.security.*;
import java.util.*;
import java.util.zip.*;
import org.json.*;

final class Pakete {
 static final String BASIS=Spiele.ORIGIN+"/app-daten/v1/";
 final Spiele app;
 final File ordner;
 final SharedPreferences prefs;
 final Map<String,Long> warten=new HashMap<>();
 final Object[] locks=new Object[16];
 volatile Map<String,String> index=Collections.emptyMap();
 volatile String spiel="Lobby";
 long warnung;
 Pakete(Spiele a){
  app=a;ordner=new File(a.getFilesDir(),"medien");ordner.mkdirs();
  prefs=a.getSharedPreferences("pakete",0);
  for(int i=0;i<locks.length;i++)locks[i]=new Object();
  try(InputStream in=a.getAssets().open("www/pakete.json")){index=parse(in);}catch(Exception ignored){}
  String cached=prefs.getString("index",null);
  if(cached!=null)try{index=parse(new ByteArrayInputStream(cached.getBytes("UTF-8")));}catch(Exception ignored){}
  new Thread(()->{
   try(InputStream in=netz("index.json")){
    Map<String,String> neu=parse(in);
    if(!neu.keySet().containsAll(index.keySet()))return;
    prefs.edit().putString("index",new JSONObject(neu).toString()).apply();
    index=neu;
   }catch(Exception ignored){}
  }).start();
 }
 Map<String,String> parse(InputStream in)throws Exception{
  ByteArrayOutputStream out=new ByteArrayOutputStream();kopie(in,out,1024*1024);
  JSONObject obj=new JSONObject(out.toString("UTF-8"));
  Map<String,String> m=new HashMap<>();
  for(Iterator<String> it=obj.keys();it.hasNext();){
   String p=it.next(),h=obj.getString(p);
   if(!h.matches("[a-f0-9]{64}")||p.contains("..")||!p.matches("(?i)(models|textures|audio|assets)/.+[.](glb|webp|mp3|ogg|jpg|png|hdr|wav)"))throw new IOException();
   m.put(p,h);
  }
  return m;
 }
 static void kopie(InputStream in,OutputStream out,int max)throws IOException{
  byte[] b=new byte[32768];int n;
  while((n=in.read(b))!=-1){if((max-=n)<0)throw new IOException();out.write(b,0,n);}
 }
 InputStream netz(String path)throws IOException{
  HttpURLConnection c=(HttpURLConnection)new URL(BASIS+path).openConnection();
  c.setInstanceFollowRedirects(false);c.setConnectTimeout(7000);c.setReadTimeout(18000);
  c.setUseCaches(false);
  if(c.getResponseCode()!=200){c.disconnect();throw new IOException();}
  return c.getInputStream();
 }
 void laden(File ziel,String hash)throws Exception{
  synchronized(warten){if(warten.getOrDefault(hash,0L)>System.currentTimeMillis())throw new IOException();}
  File temp=File.createTempFile("teil",".tmp",ordner);
  app.ladevorgang(1);
  try{
   MessageDigest md=MessageDigest.getInstance("SHA-256");
   try(InputStream in=new DigestInputStream(netz(hash+".zip"),md);OutputStream out=new FileOutputStream(temp)){
    kopie(in,out,24*1024*1024);
   }
   if(!hash.equals(String.format(Locale.ROOT,"%064x",new java.math.BigInteger(1,md.digest())))||!temp.renameTo(ziel))throw new IOException();
  }catch(Exception e){
   synchronized(warten){warten.put(hash,System.currentTimeMillis()+12000);}
   throw e;
  }finally{temp.delete();app.ladevorgang(-1);}
 }
 InputStream stream(File file,String path)throws IOException{
  ZipFile z=new ZipFile(file);
  try{
   ZipEntry e=z.getEntry(path);
   if(e==null||e.getSize()>64*1024*1024)throw new IOException();
   return new FilterInputStream(z.getInputStream(e)){
    public void close()throws IOException{try{super.close();}finally{z.close();}}
   };
  }catch(IOException e){z.close();throw e;}
 }
 InputStream lesen(String path)throws IOException{
  String hash=index.get(path);if(hash==null)return null;
  String game=spiel;
  synchronized(locks[hash.hashCode()&15]){
   File f=new File(ordner,hash);
   String vorher=prefs.getString("alt/"+path,"");
   try{
    if(!f.exists())laden(f,hash);
    InputStream in=stream(f,path);
    if(!hash.equals(vorher)||!game.equals(prefs.getString(hash,"")))
     prefs.edit().putString("alt/"+path,hash).putString(hash,game).apply();
    return in;
   }catch(Exception e){
    if(!vorher.isEmpty()&&!vorher.equals(hash)&&new File(ordner,vorher).exists())return stream(new File(ordner,vorher),path);
    app.runOnUiThread(()->{if(System.currentTimeMillis()>warnung){warnung=System.currentTimeMillis()+15000;Toast.makeText(app,"Spieldaten fehlen. Prüfe Internet und Speicher und öffne das Spiel erneut.",Toast.LENGTH_LONG).show();}});
    throw new IOException(e);
   }
  }
 }
 void menu(){
  Map<String,List<File>> gruppen=new TreeMap<>();
  File[] alle=ordner.listFiles();
  if(alle!=null)for(File f:alle)if(f.getName().matches("[a-f0-9]{64}"))
   gruppen.computeIfAbsent(prefs.getString(f.getName(),"Weitere"),k->new ArrayList<>()).add(f);
  AlertDialog.Builder d=new AlertDialog.Builder(app).setTitle("Gespeicherte Spieldaten").setNegativeButton("Schließen",null);
  if(gruppen.isEmpty())d.setMessage("Noch keine Downloads. Beim Spielen lädt die App benötigte Medien automatisch.");
  else{
   List<String> namen=new ArrayList<>(gruppen.keySet());
   String[] zeilen=new String[namen.size()];int i=0;
   for(String name:namen){
    long n=0;for(File f:gruppen.get(name))n+=f.length();
    zeilen[i++]=name+"   ·   "+android.text.format.Formatter.formatFileSize(app,n);
   }
   d.setItems(zeilen,(dialog,j)->new AlertDialog.Builder(app).setTitle("Downloads entfernen?")
    .setMessage("Zuletzt verwendet in "+namen.get(j)+". Auch gemeinsam genutzte Medien werden bei Bedarf erneut geladen. Spielstände bleiben erhalten.")
    .setNegativeButton("Abbrechen",null).setPositiveButton("Entfernen",(dd,k)->{
     for(File f:gruppen.get(namen.get(j)))f.delete();
     menu();
    }).show());
  }
  d.show();
 }
}
