#!/usr/bin/env python3
"""Real library filesystem/process tests with a fake extractor; never contacts providers.

Also compiles the playback owner with a fake Minecraft sound engine. The Forge
stream hook and screen compile in the full mod build; no native audio is tested.
"""
from pathlib import Path
from test_menu_music import STUBS as MENU_STUBS, SOURCE as MENU_SOURCE
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
P = 'com/eternalcraft/gripeverde/client/audio/'
LIBRARY = (ROOT / f'src/main/java/{P}LocalMusicLibrary.java').read_text()
OWNER = (ROOT / f'src/main/java/{P}LocalMenuMusic.java').read_text()
FAKE = r'''#!/usr/bin/env python3
import pathlib, sys, time, subprocess, os
args = sys.argv[1:]
assert args[-2] == '--'
assert '--ignore-config' in args and '--no-plugin-dirs' in args
assert args[args.index('--playlist-items') + 1] == '1'
assert '--cookies' not in args and '--exec' not in args
out = pathlib.Path(args[args.index('--output') + 1].replace('%(ext)s', 'ogg').replace('%%', '%'))
title = pathlib.Path(args[args.index('--print-to-file') + 2].replace('%%', '%'))
assert pathlib.Path.cwd() == out.parent
assert os.environ.get('DENO_NO_UPDATE_CHECK') == '1'
assert os.environ.get('NO_COLOR') == '1'
url = args[-1]
assert '--progress' in args and '--no-progress' not in args
assert 'download:GV_DOWNLOAD:%(progress._percent_str)s' in args
if '/progress' in url:
    print('GV_DOWNLO', end='', flush=True)
    time.sleep(0.4)
    print('AD: 42.9%', flush=True)
    time.sleep(1)
    print('GV_DOWNLOAD:100.0%', flush=True)
    print('GV_CONVERT', flush=True)
    time.sleep(1)
if '/slow' in url:
    # Check cancellation kills the extractor and its child rather than leaving
    # a separate conversion process behind.
    child = subprocess.Popen([sys.executable, '-c', 'import time;time.sleep(60)'])
    (out.parent.parent / 'child.pid').write_text(str(child.pid))
    (out.parent.parent / 'started').write_text('yes')
    time.sleep(60)
if '/empty' in url or '/short' in url:
    out.write_bytes(b'' if '/empty' in url else b'OggS')
    title.write_text('invalid truncated output', encoding='utf-8')
    sys.exit(0)
if '/titlelink' in url:
    out.write_bytes(b'OggS' + bytes(100))
    external = out.parent.parent / 'outside-title.txt'
    external.write_text('external title', encoding='utf-8')
    title.symlink_to(external)
    sys.exit(0)
if '/failure' in url:
    out.write_bytes(b'OggSpartial')
    sys.exit(1)
if '/huge' in url:
    with out.open('wb') as f:
        f.write(b'OggS'); f.truncate(33 * 1024 * 1024)
elif '/invalid' in url:
    out.write_bytes(b'<html>not audio')
else:
    out.write_bytes(b'OggS' + bytes(100))
title.write_text('Test song \u00a7a\nnext line', encoding='utf-8')
'''

HARNESS = r'''import java.nio.file.*;import java.util.*;
import com.eternalcraft.gripeverde.client.audio.*;
public class LocalLibraryHarness {
 static void check(boolean ok,String why){if(!ok)throw new AssertionError(why);}
 static void await(LocalMusicLibrary library)throws Exception {
  long until=System.nanoTime()+10_000_000_000L;
  while(library.snapshot().busy()&&System.nanoTime()<until)Thread.sleep(10);
  check(!library.snapshot().busy(),"worker stuck: "+library.snapshot().status());
 }
 static void invalid(String link,String reason){try{LocalMusicLibrary.validateLink(link);throw new AssertionError("accepted "+link);}
  catch(IllegalArgumentException e){check(e.getMessage().equals(reason),"wrong reason "+e.getMessage());}}
 static void links(){
  for(String link:List.of("https://www.youtube.com/watch?v=test", "https://youtu.be/test", "https://music.youtube.com/watch?v=test", "https://soundcloud.com/artist/song", "https://on.soundcloud.com/abc", "https://artist.bandcamp.com/track/song"))LocalMusicLibrary.validateLink(link);
  for(String link:List.of("file:///etc/passwd","http://youtube.com/watch?v=x","https://user:password@youtube.com/watch?v=x","https://youtube.com:443/watch?v=x","https://youtube.com/#bad", "\n"))invalid(link,"invalid_link");
  for(String link:List.of("https://youtube.com.evil.test/", "https://127.0.0.1/x", "https://[::1]/x", "https://localhost/x", "https://evil.test/youtube.com", "https://youtube.com@evil.test/x"))invalid(link,link.contains("@")?"invalid_link":"unsupported");
  invalid("https://open.spotify.com/track/abc","spotify");invalid("https://spotify.link/abc","spotify");
  check(LocalMusicLibrary.cleanTitle("\n\u00a7a song\t").equals("a song"),"title control codes retained");
 }
 public static void main(String[] args)throws Exception{
  links();Path root=Path.of(args[0]);String mode=args[1];
  try(LocalMusicLibrary library=new LocalMusicLibrary(root)){
   await(library);if(!mode.equals("legacy")&&!mode.equals("invalidmode"))check(!library.snapshot().enabled(),"opt-in not default off");
   if(mode.startsWith("recovery")||mode.startsWith("backup")){
    String first="00000000-0000-0000-0000-000000000001";
    if(mode.equals("recoveryfull")){
     check(library.snapshot().tracks().size()==40&&library.recoverableTracks()==1,"full recovery fixture not retained");
     library.recoverMissingTracks();await(library);check(library.snapshot().status().equals("full")&&library.snapshot().tracks().size()==40,"recovery exceeded track cap");
     check(Files.exists(root.resolve("00000000-0000-0000-0000-000000000099.ogg")),"full recovery deleted extra audio");return;
    }
    if(mode.equals("backupblocked")||mode.equals("backupoversized")){
     byte[] original=Files.readAllBytes(root.resolve("library.properties"));var before=library.snapshot().tracks();
     if(mode.equals("backupblocked"))library.rename(first,"must not commit");else library.recoverMissingTracks();await(library);
     check(library.snapshot().status().equals("storage_error")&&library.snapshot().tracks().equals(before),"failed backup changed snapshot");
     check(Arrays.equals(original,Files.readAllBytes(root.resolve("library.properties"))),"failed backup overwrote index");
     check(Files.exists(root.resolve(first+".ogg")),"failed repair deleted audio");
     try(var files=Files.list(root)){check(files.noneMatch(f->f.getFileName().toString().matches("(?:index|backup)-.*\\.tmp")),"backup/index staging leaked");}return;
    }
    boolean damaged=mode.equals("recoverycorrupt")||mode.equals("recoveryempty")||mode.equals("recoverycount");
    Path index=root.resolve("library.properties");byte[] original=Files.exists(index)?Files.readAllBytes(index):null;
    check(library.recoverableTracks()==(mode.equals("recoverypartial")?1:2),"lost index audio not detected");
    check(library.snapshot().status().equals(damaged?"storage_error":mode.equals("recoverypartial")?"ready":"recoverable")
      ||mode.equals("recoverypartial")&&library.snapshot().status().equals("recoverable"),"wrong recovery notice: "+library.snapshot().status());
    check(Files.exists(root.resolve(first+".ogg")),"startup deleted unindexed audio");
    library.recoverMissingTracks();await(library);
    check(library.snapshot().status().equals("recovered")&&library.snapshot().tracks().size()==2,"explicit recovery did not merge valid files");
    check(library.snapshot().mode()==LocalMusicLibrary.Mode.MOD&&library.recoverableTracks()==0,"repair opted in or retained recovered candidates");
    if(original!=null){
     Path backup=root.resolve(damaged?"library.damaged.properties":"library.previous.properties");
     check(Arrays.equals(original,Files.readAllBytes(backup)),"repair did not archive exact index bytes");
    }
    if(damaged)check(Files.readString(root.resolve("library.previous.properties")).equals("last-known-good"),"damaged index overwrote last good backup");
    if(mode.equals("recoverypartial"))check(library.snapshot().tracks().get(0).title().equals("Keep title")&&library.snapshot().tracks().get(0).favorite(),"repair overwrote existing metadata");
    var recovered=library.snapshot().tracks();library.recoverMissingTracks();await(library);
    check(library.snapshot().tracks().equals(recovered)&&library.snapshot().status().equals("nothing_to_recover"),"recovery duplicated tracks");
    try(var reload=new LocalMusicLibrary(root)){await(reload);check(reload.snapshot().tracks().equals(recovered)&&reload.recoverableTracks()==0,"recovered index not durable");}
    return;
   }
   if(mode.equals("invalidmode")||mode.equals("cleanup")){
    check(library.snapshot().tracks().size()==1,"recoverable preference/cleanup error discarded valid library");
    check(library.snapshot().status().equals(mode.equals("cleanup")?"cleanup_error":"storage_error"),"recoverable error not reported");
    check(library.snapshot().mode()==(mode.equals("cleanup")?LocalMusicLibrary.Mode.MOD:LocalMusicLibrary.Mode.LOCAL),"legacy fallback not respected");
    check(Files.readString(root.resolve("library.properties")).contains(mode.equals("cleanup")?"enabled=false":"mode=BROKEN"),"load rewrote damaged index");
    check(Files.exists(library.trackPath(library.snapshot().tracks().get(0).id())),"recovery deleted valid song");return;
   }
   if(mode.equals("symlinkindex")||mode.equals("symlinkroot")){
    check(library.snapshot().status().equals("storage_error")&&library.snapshot().tracks().isEmpty(),"unsafe root/index accepted");return;
   }
   if(mode.equals("filesafety")){
    check(library.snapshot().tracks().size()==1,"bad/truncated/symlink audio loaded or valid song lost");
    check(Files.exists(root.resolve("00000000-0000-0000-0000-000000000002.ogg")),"invalid indexed audio deleted instead of preserved");
    check(Files.exists(root.resolve("------------------------------------.ogg")),"non-UUID user file cleaned");
    check(Files.isDirectory(root.resolve("00000000-0000-0000-0000-000000000099.ogg")),"orphan directory was deleted");
    check(library.usedBytes()>0&&library.usedBytes()<10000,"usage counted symlink/directory instead of regular audio");return;
   }
   if(mode.equals("tailend")){
    library.cancelImport();var flag=LocalMusicLibrary.class.getDeclaredField("cancelled");flag.setAccessible(true);
    check(!((java.util.concurrent.atomic.AtomicBoolean)flag.get(library)).get(),"idle cancel poisoned next progress");
    Path log=root.resolve("tail.log");Files.writeString(log,"GV_DOWNLOAD:67.3%");
    Class<?> type=Arrays.stream(LocalMusicLibrary.class.getDeclaredClasses()).filter(t->t.getSimpleName().equals("ProgressTail")).findFirst().orElseThrow();
    var constructor=type.getDeclaredConstructor(LocalMusicLibrary.class,Path.class);constructor.setAccessible(true);
    var finish=type.getDeclaredMethod("finish");finish.setAccessible(true);
    try(var tail=(AutoCloseable)constructor.newInstance(library,log)){finish.invoke(tail);}
    check(library.progress().percent()==67,"last unterminated progress record lost");
    check(LocalMusicLibrary.cleanTitle(null).equals("Local audio"),"null title crashed");
    check(!LocalMusicLibrary.cleanTitle("bad\ud800title").contains("\ud800"),"unpaired surrogate retained");return;
   }
   if(mode.equals("closequeued")){
    var f=LocalMusicLibrary.class.getDeclaredField("worker");f.setAccessible(true);
    var executor=(java.util.concurrent.ExecutorService)f.get(library);
    var started=new java.util.concurrent.CountDownLatch(1);
    executor.execute(()->{started.countDown();try{Thread.sleep(60000);}catch(InterruptedException expected){Thread.currentThread().interrupt();}});
    check(started.await(2,java.util.concurrent.TimeUnit.SECONDS),"queue blocker missing");
    library.setMode(LocalMusicLibrary.Mode.LOCAL);library.close();
    check(!library.snapshot().busy()&&library.snapshot().status().equals("cancelled"),"discarded save stayed busy forever");return;
   }
   if(mode.equals("titlelink")){
    library.importLink("https://youtu.be/titlelink");await(library);
    check(library.snapshot().status().equals("import_failed")&&library.snapshot().tracks().isEmpty(),"symbolic metadata imported");return;
   }
   if(mode.equals("metadata")){
    library.importLink("https://youtu.be/good");await(library);String id=library.snapshot().tracks().get(0).id();
    library.toggleFavorite(id);await(library);library.rename(id,"  Música del Café  ");await(library);
    library.setPlaybackOptions(true,true);await(library);
    var track=library.snapshot().tracks().get(0);
    check(track.favorite()&&track.title().equals("Música del Café"),"favorite/rename mutation lost");
    check(library.usedBytes()>0,"disk usage not refreshed");
    var extra=List.of(track,new LocalMusicLibrary.Track("b","Zulu"),new LocalMusicLibrary.Track("c","Alpha"));
    check(MusicLibraryView.select(extra,"cafe",MusicLibraryView.Sort.IMPORTED,false).equals(List.of(track)),"accent-insensitive search failed");
    check(MusicLibraryView.select(extra,"MÚSICA",MusicLibraryView.Sort.TITLE,true).equals(List.of(track)),"case search/favorite filter failed");
    check(MusicLibraryView.select(extra,"",MusicLibraryView.Sort.TITLE,false).get(0).id().equals("c"),"title sort failed");
    check(MusicLibraryView.select(extra,"",MusicLibraryView.Sort.RECENT,false).get(0).id().equals("c"),"recent sort failed");
    check(MusicLibraryView.exportTitles(extra).contains("Zulu")&&!MusicLibraryView.exportTitles(extra).contains(id),"export leaked identifiers");
    check(MusicLibraryView.clock(72).equals("1:12")&&MusicLibraryView.clock(-1).equals("0:00"),"elapsed formatter failed");
    check(MusicLibraryView.select(null,null,null,false).isEmpty(),"null source list crashed view");
    check(MusicLibraryView.select(Arrays.asList(null,track),null,null,false).equals(List.of(track)),"null row was not skipped");
    check(MusicLibraryView.exportTitles(null).isEmpty(),"null export source crashed");
    var multiline=new LocalMusicLibrary.Track("q","hello\nworld\tline\u2028next");
    check(MusicLibraryView.exportTitles(Arrays.asList(null,multiline)).equals("hello world line next"),"export broke one-title-per-line contract");
    try(var reloaded=new LocalMusicLibrary(root)){await(reloaded);check(reloaded.shuffle()&&reloaded.repeatOne()&&reloaded.snapshot().tracks().get(0).equals(track),"metadata/options not durable");}
    // Failed index replacement must keep the old title/favorite in memory.
    Files.delete(root.resolve("library.properties"));Files.createDirectory(root.resolve("library.properties"));
    Files.writeString(root.resolve("library.properties/locked"),"keep");library.rename(id,"not committed");await(library);
    check(library.snapshot().status().equals("storage_error")&&library.snapshot().tracks().get(0).equals(track),"failed rename changed in-memory title");return;
   }
   if(mode.equals("corrupt")){check(library.snapshot().status().equals("storage_error"),"corrupt index not reported");return;}
   if(mode.equals("limits")){
    check(library.snapshot().tracks().size()==40,"valid full library did not load");
    library.importLink("https://youtu.be/good");check(library.snapshot().status().equals("full")&&!library.snapshot().busy(),"track cap did not reject before spawn");return;
   }
   if(mode.equals("cache")){
    try(var file=java.nio.channels.FileChannel.open(root.resolve("reserved.ogg"),StandardOpenOption.CREATE,StandardOpenOption.WRITE)){
     file.position(LocalMusicLibrary.MAX_CACHE_BYTES-1);file.write(java.nio.ByteBuffer.wrap(new byte[]{0}));
    }
    library.importLink("https://youtu.be/good");await(library);check(library.snapshot().status().equals("cache_full"),"disk cap not enforced");return;
   }
   if(mode.equals("progress")){
    var parse=LocalMusicLibrary.class.getDeclaredMethod("readProgressLine",String.class);parse.setAccessible(true);
    var diagnostic=LocalMusicLibrary.class.getDeclaredField("downloadFailure");diagnostic.setAccessible(true);
    for(var pair:List.of(new String[]{"ERROR: HTTP Error 429","rate_limited"},new String[]{"Video unavailable","unavailable"},new String[]{"not available in your country","region_blocked"},new String[]{"does not pass filter","duration_limit"})){
     parse.invoke(library,pair[0]);check(diagnostic.get(library).equals(pair[1]),"sanitized diagnostic category failed");
    }
    parse.invoke(library,"GV_DOWNLOAD:101%");check(library.progress().percent()==-1,"out-of-range percentage accepted");
    parse.invoke(library,"GV_DOWNLOAD:NA%");check(library.progress().stage().equals("downloading")&&library.progress().percent()==-1,"unknown total fabricated percentage");
    parse.invoke(library,"GV_DOWNLOAD:NaN%");check(library.progress().percent()==-1,"invalid percentage accepted");
    library.importLink("https://youtu.be/progress");long until=System.nanoTime()+5_000_000_000L;
    while(library.progress().percent()!=42&&System.nanoTime()<until)Thread.sleep(10);
    check(library.snapshot().busy()&&library.progress().stage().equals("downloading")&&library.progress().percent()==42,"real progress record not surfaced");
    until=System.nanoTime()+5_000_000_000L;
    while(!library.progress().stage().equals("converting")&&System.nanoTime()<until)Thread.sleep(10);
    check(library.progress().stage().equals("converting")&&library.progress().percent()==-1,"conversion pretended to be download completion");
    await(library);check(library.snapshot().status().equals("imported")&&library.progress().stage().equals("idle"),"progress did not finish/reset");return;
   }
   if(mode.equals("modes")){
    check(library.snapshot().mode()==LocalMusicLibrary.Mode.MOD,"default mode not Mod");
    library.setMode(LocalMusicLibrary.Mode.MIXED);await(library);library.importLink("https://youtu.be/good");await(library);
    check(library.snapshot().mode()==LocalMusicLibrary.Mode.MIXED,"import overwrote Mixed mode");
    String id=library.snapshot().tracks().get(0).id();library.remove(id);await(library);
    check(library.snapshot().mode()==LocalMusicLibrary.Mode.MIXED,"remove overwrote Mixed mode");
    try(var reload=new LocalMusicLibrary(root)){await(reload);check(reload.snapshot().mode()==LocalMusicLibrary.Mode.MIXED,"Mixed not durable");reload.setMode(LocalMusicLibrary.Mode.MOD);await(reload);}
    try(var reload=new LocalMusicLibrary(root)){await(reload);check(reload.snapshot().mode()==LocalMusicLibrary.Mode.MOD,"Mod not durable");}
    return;
   }
   if(mode.equals("legacy")){
    check(library.snapshot().mode()==LocalMusicLibrary.Mode.LOCAL,"legacy enabled index not migrated");return;
   }
   check(library.snapshot().tracks().isEmpty(),"new library not empty");
   try{library.trackPath("../outside");throw new AssertionError("unsafe track id");}catch(IllegalArgumentException expected){}
   if(mode.equals("earlycancel")){
    Files.createFile(root.resolve("forbid-runtime"));
    var field=LocalMusicLibrary.class.getDeclaredField("cancelled");field.setAccessible(true);
    ((java.util.concurrent.atomic.AtomicBoolean)field.get(library)).set(true);
    var download=LocalMusicLibrary.class.getDeclaredMethod("download",java.net.URI.class);download.setAccessible(true);
    download.invoke(library,java.net.URI.create("https://youtu.be/good"));
    check(library.snapshot().status().equals("cancelled"),"early cancellation not reported");
    try(var files=Files.list(root)){check(files.noneMatch(p->p.getFileName().toString().startsWith("import-")),"cancel created staging");}
    return;
   }
   if(mode.equals("preparecancel")||mode.equals("preparebuttoncancel")){
    Files.createFile(root.resolve("slow-runtime"));library.importLink("https://youtu.be/good");
    long until=System.nanoTime()+5_000_000_000L;
    while(!Files.exists(root.resolve("preparing"))&&System.nanoTime()<until)Thread.sleep(10);
    check(Files.exists(root.resolve("preparing")),"runtime preparation not started");
    check(library.progress().stage().equals("checking_runtime"),"runtime progress not forwarded");
    long cancelledAt=System.nanoTime();
    if(mode.equals("preparebuttoncancel"))library.cancelImport();else library.close();
    await(library);
    check(System.nanoTime()-cancelledAt<3_000_000_000L,"preparation cancellation was not prompt");
    check(library.snapshot().status().equals("cancelled"),"shutdown during preparation reported a runtime error");
    check(library.snapshot().tracks().isEmpty()&&!Files.exists(root.resolve("started")),"shutdown started a download");
    try(var files=Files.list(root)){check(files.noneMatch(p->p.getFileName().toString().startsWith("import-")),"shutdown leaked staging");}
    if(mode.equals("preparebuttoncancel")){
     Files.delete(root.resolve("slow-runtime"));library.importLink("https://youtu.be/good");await(library);
     check(library.snapshot().status().equals("imported"),"preparation interrupt leaked into next import");
    }
    return;
   }
   if(mode.equals("missing")){
    library.importLink("https://youtu.be/good");await(library);check(library.snapshot().status().equals("missing_tools"),"missing tool error not surfaced");return;
   }
   if(mode.equals("cancel")){
    library.importLink("https://youtu.be/slow");long until=System.nanoTime()+5_000_000_000L;
    while(!Files.exists(root.resolve("started"))&&System.nanoTime()<until)Thread.sleep(10);
    check(Files.exists(root.resolve("started")),"extractor not started");library.cancelImport();await(library);
    check(library.snapshot().status().equals("cancelled")&&library.snapshot().tracks().isEmpty(),"cancel committed audio");
    long pid=Long.parseLong(Files.readString(root.resolve("child.pid")));
    Thread.sleep(150);check(ProcessHandle.of(pid).map(h->!h.isAlive()||isZombie(pid)).orElse(true),"conversion child orphaned");
   } else {
    for(String bad:List.of("failure","invalid","huge","empty","short")){
     library.importLink("https://youtu.be/"+bad);await(library);
     check(library.snapshot().tracks().isEmpty(),"partial/invalid download committed");
     check(library.snapshot().status().equals(bad.equals("huge")?"too_large":"import_failed"),"wrong failure "+library.snapshot().status());
    }
    library.importLink("https://youtu.be/good?x=%22%3Btouch%20unwanted");await(library);
    check(library.snapshot().tracks().size()==1&&library.snapshot().status().equals("imported"),"successful import missing");
    var track=library.snapshot().tracks().get(0);check(Files.exists(library.trackPath(track.id())),"index committed without audio");
    check(track.title().equals("Test song a next line"),"untrusted title was not sanitized");
    check(!library.snapshot().enabled(),"import opted player in without action");
    library.setEnabled(true);await(library);check(library.snapshot().enabled(),"mode did not persist");
   }
   try(var files=Files.list(root)){check(files.noneMatch(p->p.getFileName().toString().startsWith("import-")),"staging leak");}
  }
  if(mode.equals("normal"))try(LocalMusicLibrary reloaded=new LocalMusicLibrary(root)){
   await(reloaded);check(reloaded.snapshot().enabled()&&reloaded.snapshot().tracks().size()==1,"library not durable");
   String id=reloaded.snapshot().tracks().get(0).id();reloaded.remove(id);await(reloaded);
   check(reloaded.snapshot().tracks().isEmpty()&&!Files.exists(reloaded.trackPath(id)),"remove left track/index");
  }
 }
 static boolean isZombie(long pid){try{return Files.readString(Path.of("/proc/"+pid+"/stat")).contains(") Z");}catch(Exception ignored){return false;}}
}'''

OWNER_STUBS = {
 P+'BundledMusicTools.java': '''package com.eternalcraft.gripeverde.client.audio;public class BundledMusicTools{public record Tools(java.nio.file.Path extractor,java.nio.file.Path ffmpegDirectory,java.nio.file.Path deno){}public record PreparationProgress(String stage,int percent){}public static Tools prepare(java.nio.file.Path root,java.util.function.Consumer<PreparationProgress> observer)throws java.io.IOException{observer.accept(new PreparationProgress("checking_runtime",0));if(java.nio.file.Files.exists(root.resolve("forbid-runtime")))throw new AssertionError("cancelled import prepared runtime");if(java.nio.file.Files.exists(root.resolve("slow-runtime"))){java.nio.file.Files.createFile(root.resolve("preparing"));try{Thread.sleep(60000);}catch(InterruptedException e){Thread.currentThread().interrupt();throw new java.io.IOException("runtime_error",e);}}return new Tools(root.resolve("tools/yt-dlp"),root.resolve("tools"),root.resolve("tools/deno"));}}''',
 'net/minecraft/sounds/SoundSource.java': 'package net.minecraft.sounds;public enum SoundSource{MASTER}',
 'net/minecraftforge/fml/loading/FMLPaths.java': '''package net.minecraftforge.fml.loading;public class FMLPaths {public static final Entry GAMEDIR=new Entry();public static class Entry {public java.nio.file.Path get(){return java.nio.file.Path.of(".");}}}''',
 'net/minecraft/client/Minecraft.java': 'package net.minecraft.client;\nimport com.eternalcraft.gripeverde.client.audio.FadingMusicInstance;\npublic class Minecraft {\n    public static Minecraft instance = new Minecraft();\n    public Object level;\n    public Options options=new Options();public static class Options{public float master=1;public float getSoundSourceVolume(net.minecraft.sounds.SoundSource s){return master;}}\n\n    public SoundManager sounds = new SoundManager();public SoundManager engine=sounds;\n    public MusicManager music = new MusicManager();\n    public static Minecraft getInstance() { return instance; }\n    public SoundManager getSoundManager() { return sounds; }\n    public MusicManager getMusicManager() { return music; }\n    public Object getSituationalMusic() { return new Object(); }\n    public static class MusicManager {\n        public boolean isPlayingMusic(Object music) { return false; }\n        public void stopPlaying() {}\n    }\n    public static class SoundManager {\n        public java.util.Set<FadingMusicInstance> active = java.util.Collections.newSetFromMap(new java.util.IdentityHashMap<>());\n        public int plays, stops;\n        public boolean failNext, failNextStop;\n        public void play(FadingMusicInstance sound) {\n            if (failNext) { failNext = false; throw new IllegalStateException("play failed"); }\n            active.add(sound); plays++;\n        }\n        public void stop(FadingMusicInstance sound) {\n            stops++;\n            if (failNextStop) { failNextStop=false; throw new IllegalStateException("stop failed"); }\n            active.remove(sound);\n        }\n        public boolean isActive(FadingMusicInstance sound) { return active.contains(sound); }\n    }\n}',
 P+'FadingMusicInstance.java': '''package com.eternalcraft.gripeverde.client.audio;public class FadingMusicInstance {public long elapsed;public float volume;public boolean done;public long duration;
 public FadingMusicInstance(net.minecraft.sounds.SoundEvent sound,float v,long d){volume=v;duration=d;}public boolean isStopped(){return done;}public void markDone(){done=true;}public void setDynamicVolume(float v){volume=v;}public long getElapsedMs(){return elapsed;}public long getRemainingMs(){return Math.max(0,duration-elapsed);}}''',
 P+'LocalMusicInstance.java': '''package com.eternalcraft.gripeverde.client.audio;public class LocalMusicInstance extends FadingMusicInstance {public static LocalMusicInstance last;
 public LocalMusicInstance(java.nio.file.Path p,float v){super(null,v,1202000);last=this;}public boolean decodeFailed(){return elapsed==2000;}}''',

}
OWNER_HARNESS = r'''import java.nio.file.*;import java.lang.reflect.*;import java.util.*;
import com.eternalcraft.gripeverde.client.audio.*;import net.minecraft.client.Minecraft;
public class LocalPlaybackHarness {
 static void check(boolean ok,String why){if(!ok)throw new AssertionError(why);}
 public static void main(String[] args)throws Exception{
  try(var lib=new LocalMusicLibrary(Path.of(args[0]))){
   while(lib.snapshot().busy())Thread.sleep(10);
   var snapshot=new LocalMusicLibrary.Snapshot(List.of(new LocalMusicLibrary.Track("00000000-0000-0000-0000-000000000001","one"),new LocalMusicLibrary.Track("00000000-0000-0000-0000-000000000002","two"),new LocalMusicLibrary.Track("00000000-0000-0000-0000-000000000003","three")),true,false,"ready");
   Field state=LocalMusicLibrary.class.getDeclaredField("snapshot");state.setAccessible(true);state.set(lib,snapshot);
   Field library=LocalMenuMusic.class.getDeclaredField("library");library.setAccessible(true);library.set(null,lib);
   Minecraft mc=Minecraft.instance;
   LocalMenuMusic.skip(-1);Field requested=LocalMenuMusic.class.getDeclaredField("requestedId");requested.setAccessible(true);
   check(requested.get(null).equals(snapshot.tracks().get(2).id()),"previous before first playback did not select last");
   LocalMenuMusic.skip(1);check(requested.get(null).equals(snapshot.tracks().get(0).id()),"queued skip did not wrap to first");
   LocalMenuMusic.tick(true,0);check(mc.engine.plays==0,"zero mod gain attempted playback");
   LocalMenuMusic.tick(true,Float.NaN);LocalMenuMusic.tick(true,Float.POSITIVE_INFINITY);
   check(mc.engine.plays==0,"nonfinite mod gain attempted playback");
   mc.options.master=0;LocalMenuMusic.tick(true,1);check(mc.engine.plays==0,"zero master gain attempted playback");
   mc.options.master=Float.NaN;LocalMenuMusic.tick(true,1);check(mc.engine.plays==0,"NaN master gain attempted playback");
   mc.options.master=Float.POSITIVE_INFINITY;LocalMenuMusic.tick(true,1);check(mc.engine.plays==0,"infinite master gain attempted playback");
   mc.options.master=1;LocalMenuMusic.tick(true,0.3f);var first=LocalMusicInstance.last;
   check(LocalMenuMusic.isPlaying()&&mc.engine.active.size()==1&&LocalMenuMusic.trackNumber()==1,"initial local playback");
   LocalMenuMusic.tick(true,0.1f);check(first.volume==0.1f&&mc.engine.plays==1,"volume update restarted or duplicated sound");
   LocalMenuMusic.skip(0);check(LocalMenuMusic.isPlaying()&&mc.engine.active.size()==1,"zero skip stopped playback");
   LocalMenuMusic.play("not a track");check(LocalMenuMusic.trackNumber()==1&&mc.engine.active.size()==1,"invalid track interrupted playback");
   state.set(lib,new LocalMusicLibrary.Snapshot(snapshot.tracks(),true,true,"saving"));
   LocalMenuMusic.play(snapshot.tracks().get(2).id());check(LocalMenuMusic.trackNumber()==1,"stale click during save changed track");state.set(lib,snapshot);
   LocalMenuMusic.skip(1);LocalMenuMusic.skip(1);LocalMenuMusic.tick(true,0.5f);check(LocalMenuMusic.trackNumber()==3,"rapid next clicks were lost");
   LocalMenuMusic.skip(-1);LocalMenuMusic.skip(-1);LocalMenuMusic.tick(true,0.5f);check(LocalMenuMusic.trackNumber()==1,"rapid previous clicks were lost");
   LocalMenuMusic.play(snapshot.tracks().get(2).id());LocalMenuMusic.togglePause();LocalMenuMusic.tick(true,1);check(mc.engine.active.isEmpty(),"queued pause started audio");
   LocalMenuMusic.togglePause();LocalMenuMusic.tick(true,1);check(LocalMenuMusic.trackNumber()==3,"pause overwrote pending selected track");
   LocalMenuMusic.play(snapshot.tracks().get(0).id());LocalMenuMusic.tick(true,1);
   LocalMenuMusic.skip(1);check(mc.engine.active.isEmpty(),"skip left previous track");LocalMenuMusic.tick(true,0.5f);
   check(LocalMenuMusic.trackNumber()==2&&mc.engine.active.size()==1,"skip failed to select next");
   LocalMenuMusic.skip(-1);LocalMenuMusic.tick(true,0.5f);check(LocalMenuMusic.trackNumber()==1,"previous direction wrong");
   LocalMenuMusic.togglePause();LocalMenuMusic.tick(true,1);check(mc.engine.active.isEmpty(),"pause did not silence");
   LocalMenuMusic.togglePause();LocalMenuMusic.tick(true,1);check(mc.engine.active.size()==1,"resume did not play");
   mc.level=new Object();LocalMenuMusic.tick(true,1);check(mc.engine.active.isEmpty(),"menu sound in world");
   mc.level=null;LocalMenuMusic.tick(true,1);LocalMenuMusic.tick(false,1);check(mc.engine.active.isEmpty(),"menu toggle ignored");
   LocalMenuMusic.tick(true,1);LocalMusicInstance.last.elapsed=5000;mc.engine.active.clear();LocalMenuMusic.tick(true,1);
   check(mc.engine.active.size()==1,"natural completion failed to advance");
   for(int i=0;i<5;i++){LocalMusicInstance.last.elapsed=2000;mc.engine.active.clear();LocalMenuMusic.tick(true,1);}
   check(mc.engine.active.isEmpty()&&LocalMenuMusic.playbackStatus().equals("playback_error"),"broken tracks retried forever");
   LocalMenuMusic.togglePause();LocalMenuMusic.togglePause();LocalMenuMusic.tick(true,1);
   check(mc.engine.active.size()==1&&LocalMenuMusic.playbackStatus().isEmpty(),"repeat did not recover after all tracks failed");
   LocalMusicInstance.last.elapsed=2000;mc.engine.active.clear();LocalMenuMusic.tick(true,1);
   check(LocalMenuMusic.playbackStatus().equals("playback_error"),"decode failure not surfaced");
   LocalMenuMusic.tick(true,1);check(LocalMenuMusic.playbackStatus().isEmpty(),"healthy active audio retained stale error");
   LocalMusicInstance.last.elapsed=2000;mc.engine.active.clear();LocalMenuMusic.tick(true,1);LocalMenuMusic.skip(1);
   check(LocalMenuMusic.playbackStatus().isEmpty(),"explicit skip retained stale playback error");
   LocalMenuMusic.play(snapshot.tracks().get(0).id());LocalMenuMusic.tick(true,1);check(mc.engine.active.size()==1,"explicit retry did not clear failures");
   // A decoder failure can arrive before SoundManager retires its channel.
   var broken=LocalMusicInstance.last;String brokenId=LocalMenuMusic.currentId();broken.elapsed=2000;
   LocalMenuMusic.tick(true,1);
   check(!mc.engine.active.contains(broken)&&mc.engine.active.size()==1&&!LocalMenuMusic.currentId().equals(brokenId),"active decoder failure blocked the queue");
   // Library changes must retire a removed channel even while master/mod muted.
   for(boolean masterMute:List.of(false,true)){
    state.set(lib,snapshot);LocalMenuMusic.play(snapshot.tracks().get(0).id());LocalMenuMusic.tick(true,1);
    check(mc.engine.active.size()==1,"mute regression fixture did not start");
    state.set(lib,new LocalMusicLibrary.Snapshot(List.of(),true,false,"removed"));
    mc.options.master=masterMute?0:1;LocalMenuMusic.tick(true,masterMute?1:0);
    check(mc.engine.active.isEmpty(),"removed track survived muted library change");mc.options.master=1;
   }
   LocalMenuMusic.stop();check(mc.engine.active.isEmpty()&&LocalMenuMusic.trackNumber()==0,"stop orphaned audio or reported a playing track");
  }
 }
}'''


MIXED_HARNESS = r'''import java.nio.file.*;import java.lang.reflect.*;import java.util.*;
import com.eternalcraft.gripeverde.client.audio.*;import net.minecraft.client.Minecraft;
public class MixedHarness {
 static void check(boolean ok,String why){if(!ok)throw new AssertionError(why);}
 static FadingMusicInstance current()throws Exception{var f=LocalMenuMusic.class.getDeclaredField("current");f.setAccessible(true);return (FadingMusicInstance)f.get(null);}
 public static void main(String[] args)throws Exception{
  try(var lib=new LocalMusicLibrary(Path.of(args[0]))){
   while(lib.snapshot().busy())Thread.sleep(10);
   var tracks=List.of(new LocalMusicLibrary.Track("00000000-0000-0000-0000-000000000001","one"),new LocalMusicLibrary.Track("00000000-0000-0000-0000-000000000002","two"),new LocalMusicLibrary.Track("00000000-0000-0000-0000-000000000003","three"));
   var field=LocalMenuMusic.class.getDeclaredField("library");field.setAccessible(true);field.set(null,lib);
   var state=LocalMusicLibrary.class.getDeclaredField("snapshot");state.setAccessible(true);
   state.set(lib,new LocalMusicLibrary.Snapshot(tracks,LocalMusicLibrary.Mode.MOD,false,"ready"));
   Minecraft mc=Minecraft.instance;MenuMusic.start();check(mc.engine.active.size()==1&&current()==null,"Mod mode did not use native playlist");
   state.set(lib,new LocalMusicLibrary.Snapshot(tracks,LocalMusicLibrary.Mode.MIXED,false,"ready"));MenuMusic.tick();
   check(LocalMenuMusic.trackCount()==7&&mc.engine.active.size()==1,"mixed switch overlapped owners or lost songs");
   var queueMethod=LocalMenuMusic.class.getDeclaredMethod("playlist");queueMethod.setAccessible(true);
   Object stableQueue=queueMethod.invoke(null);check(stableQueue==queueMethod.invoke(null),"unchanged queue allocated another playlist");
   try{((List<?>)stableQueue).clear();throw new AssertionError("mutable cached queue");}catch(UnsupportedOperationException expected){}

   Set<String> ids=new HashSet<>();
   for(int i=0;i<7;i++){
    MenuMusic.tick();check(mc.engine.active.size()==1,"mixed playback overlaps songs");
    check(ids.add(LocalMenuMusic.currentId()),"mixed cycle repeats/skips tracks");
    var active=current();active.elapsed=5000;active.markDone();mc.engine.active.remove(active);MenuMusic.tick();
   }
   check(ids.size()==7&&ids.stream().filter(id->id.startsWith("mod:")).count()==4,"mixed cycle missing bundled/local entries");
   lib.setPlaybackOptions(true,false);while(lib.snapshot().busy())Thread.sleep(10);
   check(stableQueue!=queueMethod.invoke(null),"shuffle preference did not invalidate cached playlist");

   LocalMenuMusic.stop();var idField=LocalMenuMusic.class.getDeclaredField("currentId");idField.setAccessible(true);idField.set(null,null);
   MenuMusic.tick();Set<String> shuffled=new HashSet<>();
   for(int i=0;i<7;i++){
    MenuMusic.tick();check(shuffled.add(LocalMenuMusic.currentId()),"shuffled cycle repeated before exhausting queue");
    var active=current();active.elapsed=5000;active.markDone();mc.engine.active.remove(active);MenuMusic.tick();
   }
   check(shuffled.size()==7&&mc.engine.active.size()==1,"shuffle lost/overlapped entries");
   lib.setPlaybackOptions(true,true);while(lib.snapshot().busy())Thread.sleep(10);
   MenuMusic.tick();String repeating=LocalMenuMusic.currentId();var repeatingSound=current();repeatingSound.elapsed=5000;
   repeatingSound.markDone();mc.engine.active.remove(repeatingSound);MenuMusic.tick();
   check(repeating.equals(LocalMenuMusic.currentId()),"repeat-one advanced to another song");
   LocalMenuMusic.skip(1);MenuMusic.tick();check(!repeating.equals(LocalMenuMusic.currentId()),"repeat-one blocked explicit skip");
   lib.setPlaybackOptions(false,false);while(lib.snapshot().busy())Thread.sleep(10);
   LocalMenuMusic.togglePause();MenuMusic.tick();check(mc.engine.active.isEmpty(),"mixed pause left audio");LocalMenuMusic.togglePause();MenuMusic.tick();
   mc.level=new Object();MenuMusic.tick();check(mc.engine.active.isEmpty(),"mixed menu music in world");mc.level=null;MenuMusic.tick();
   state.set(lib,new LocalMusicLibrary.Snapshot(tracks,LocalMusicLibrary.Mode.MOD,false,"ready"));MenuMusic.tick();check(mc.engine.active.size()==1&&current()==null,"return to Mod overlapped players");
   state.set(lib,new LocalMusicLibrary.Snapshot(List.of(),LocalMusicLibrary.Mode.LOCAL,false,"ready"));MenuMusic.tick();check(mc.engine.active.isEmpty(),"empty Local-only leaked Mod music");
   state.set(lib,new LocalMusicLibrary.Snapshot(List.of(),LocalMusicLibrary.Mode.MIXED,false,"ready"));MenuMusic.tick();
   check(LocalMenuMusic.selected()&&LocalMenuMusic.trackCount()==4&&MenuMusic.getTrackCount()==4,"empty Mixed lost queue ownership or bundled tracks");
   check(mc.engine.active.size()==1&&current()!=null&&LocalMenuMusic.currentIsBundled(),"bundled-only Mixed bypassed controlled player");
   String bundled=LocalMenuMusic.currentId();
   LocalMenuMusic.togglePause();MenuMusic.tick();check(mc.engine.active.isEmpty()&&LocalMenuMusic.isPaused(),"empty Mixed ignored Pause");
   LocalMenuMusic.togglePause();MenuMusic.tick();check(mc.engine.active.size()==1&&LocalMenuMusic.currentId().equals(bundled),"empty Mixed did not resume selected bundled track");
   LocalMenuMusic.skip(1);MenuMusic.tick();check(mc.engine.active.size()==1&&!LocalMenuMusic.currentId().equals(bundled),"empty Mixed ignored Next or overlapped players");
   bundled=LocalMenuMusic.currentId();LocalMenuMusic.skip(-1);MenuMusic.tick();check(mc.engine.active.size()==1&&!LocalMenuMusic.currentId().equals(bundled),"empty Mixed ignored Previous");
   bundled=LocalMenuMusic.currentId();MenuMusic.skipToNext();MenuMusic.tick();check(mc.engine.active.size()==1&&!LocalMenuMusic.currentId().equals(bundled),"global skip bypassed empty Mixed owner");
   LocalMenuMusic.togglePause();MenuMusic.tick();LocalMenuMusic.retryPlayback();MenuMusic.tick();
   check(mc.engine.active.size()==1&&!LocalMenuMusic.isPaused(),"empty Mixed Retry failed");
   state.set(lib,new LocalMusicLibrary.Snapshot(tracks,LocalMusicLibrary.Mode.MIXED,false,"ready"));
   LocalMenuMusic.play(tracks.get(0).id());MenuMusic.tick();check(mc.engine.active.size()==1&&!LocalMenuMusic.currentIsBundled(),"fixture could not start last local track");
   state.set(lib,new LocalMusicLibrary.Snapshot(List.of(),LocalMusicLibrary.Mode.MIXED,false,"removed"));MenuMusic.tick();
   check(mc.engine.active.size()==1&&LocalMenuMusic.currentIsBundled()&&LocalMenuMusic.selected(),"last-local removal switched owner or left dead selection");
   mc.level=new Object();MenuMusic.tick();check(mc.engine.active.isEmpty(),"bundled-only Mixed played in world");mc.level=null;MenuMusic.tick();
   check(mc.engine.active.size()==1,"bundled-only Mixed did not recover on menu return");
   state.set(lib,new LocalMusicLibrary.Snapshot(List.of(),LocalMusicLibrary.Mode.MOD,false,"ready"));MenuMusic.tick();
   check(mc.engine.active.size()==1&&current()==null&&!LocalMenuMusic.selected(),"return from bundled-only Mixed overlapped Mod owner");
   MenuMusic.stop();check(mc.engine.active.isEmpty(),"stop leaked mixed/bundled audio");
  }
 }
}'''


class Wiring(unittest.TestCase):
    def test_no_shell_or_automatic_tools(self):
        self.assertIn('new ProcessBuilder(args)', LIBRARY)
        for forbidden in ('"cmd"', '"powershell"', '"bash"', '--cookies', '--exec', 'Runtime.getRuntime().exec'):
            self.assertNotIn(forbidden, LIBRARY)
        self.assertIn('StandardCopyOption.ATOMIC_MOVE', LIBRARY)
        self.assertIn('child.descendants()', LIBRARY)
        self.assertIn('catch (IOException unreadable) { indexDamaged = true; loadStatus = "storage_error"; }', LIBRARY)
        self.assertIn('Files.newInputStream(index, LinkOption.NOFOLLOW_LINKS)', LIBRARY)
        self.assertIn('Files.newInputStream(titleFile, LinkOption.NOFOLLOW_LINKS)', LIBRARY)
        self.assertIn('Files.newInputStream(file, LinkOption.NOFOLLOW_LINKS)', (ROOT / f'src/main/java/{P}LocalMusicInstance.java').read_text())

    def test_ci_and_menu_access(self):
        for path in ('.github/workflows/build.yml', 'tools/ci/build.yml'):
            self.assertIn('python3 tools/test_local_music.py --require-java', (ROOT / path).read_text())
        self.assertIn('new DiaryMusicLibraryScreen(this)', (ROOT / 'src/main/java/com/eternalcraft/gripeverde/client/screens/DiaryHouseScreen.java').read_text())
        stream = (ROOT / f'src/main/java/{P}LocalMusicInstance.java').read_text()
        self.assertIn('CompletableFuture<AudioStream> getStream', stream)
        self.assertIn('new OggAudioStream(input)', stream)
        self.assertIn('ConstantFloat.of(1)', stream)


class Executable(unittest.TestCase):
    def test_library_and_playback_owner(self):
        if not shutil.which('java') or not shutil.which('javac'):
            if '--require-java' in sys.argv:
                self.fail('JDK 17 required')
            self.skipTest('JDK unavailable; CI requires executable tests')
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp)
            sources = {**MENU_STUBS, **OWNER_STUBS, P+'MenuMusic.java': MENU_SOURCE, P+'LocalMusicLibrary.java': LIBRARY, P+'LocalMenuMusic.java': OWNER, P+'MusicLibraryView.java': (ROOT / f'src/main/java/{P}MusicLibraryView.java').read_text(),
                       'LocalLibraryHarness.java': HARNESS, 'LocalPlaybackHarness.java': OWNER_HARNESS, 'MixedHarness.java': MIXED_HARNESS}
            paths = []
            for name, content in sources.items():
                path = work / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content)
                paths.append(str(path))
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', temp, *paths], check=True, timeout=60)
            for case in ('normal', 'cancel', 'earlycancel', 'preparecancel', 'preparebuttoncancel', 'missing', 'corrupt', 'limits', 'cache', 'modes', 'legacy', 'progress', 'invalidmode', 'cleanup', 'filesafety', 'symlinkindex', 'symlinkroot', 'tailend', 'closequeued', 'titlelink', 'metadata', 'recoverymissing', 'recoverycorrupt', 'recoverypartial', 'recoveryfull', 'recoveryempty', 'recoverycount', 'backupblocked', 'backupoversized'):
                with self.subTest(case=case):
                    root = work / ('music with spaces 100% ' + case)
                    (root / 'tools').mkdir(parents=True)
                    if case != 'missing':
                        tool = root / 'tools/yt-dlp'
                        tool.write_text(FAKE.replace('#!/usr/bin/env python3', '#!' + sys.executable))
                        tool.chmod(0o755)
                    if case in ('limits', 'recoveryfull'):
                        entries = ['count=40', 'enabled=false']
                        for number in range(40):
                            track_id = '00000000-0000-0000-0000-' + f'{number:012d}'
                            entries.extend([f'{number}.id={track_id}', f'{number}.title=track {number}'])
                            (root / (track_id + '.ogg')).write_bytes(b'OggS' + bytes(100))
                        (root / 'library.properties').write_text('\n'.join(entries))
                    if case.startswith(('recovery', 'backup')):
                        first = '00000000-0000-0000-0000-000000000001'
                        (root / (first + '.ogg')).write_bytes(b'OggSvalid1')
                        if case == 'recoveryfull':
                            (root / '00000000-0000-0000-0000-000000000099.ogg').write_bytes(b'OggSvalid extra')
                        else:
                            second = '00000000-0000-0000-0000-000000000002'
                            (root / (second + '.ogg')).write_bytes(b'OggSvalid2')
                            (root / '00000000-0000-0000-0000-000000000003.ogg').write_bytes(b'not ogg')
                            (root / '00000000-0000-0000-0000-000000000004.ogg').symlink_to(root / (first + '.ogg'))
                            (root / 'manual-name.ogg').write_bytes(b'OggSnot a uuid')
                        if case in ('recoverypartial', 'backupblocked'):
                            (root / 'library.properties').write_text(f'count=1\n0.id={first}\n0.title=Keep title\n0.favorite=true\n')
                        if case == 'backupblocked':
                            target = root / 'library.previous.properties'; target.mkdir(); (target / 'locked').write_text('not disposable')
                        if case in ('recoverycorrupt', 'recoveryempty', 'recoverycount', 'backupoversized'):
                            (root / 'library.properties').write_text({'recoverycorrupt': 'count=broken\n', 'recoveryempty': '',
                                'recoverycount': f'0.id={first}\n0.title=Partial index\n', 'backupoversized': 'x' * 65537}[case])
                            (root / 'library.previous.properties').write_text('last-known-good')
                    if case in ('invalidmode', 'cleanup'):
                        track_id = '00000000-0000-0000-0000-000000000001'
                        (root / (track_id + '.ogg')).write_bytes(b'OggS' + bytes(100))
                        (root / 'library.properties').write_text(
                            'count=1\n0.id=' + track_id + '\n0.title=preserved\n' +
                            ('enabled=true\nmode=BROKEN\n' if case == 'invalidmode' else 'enabled=false\n'))
                        if case == 'cleanup':
                            orphan = root / '00000000-0000-0000-0000-000000000099.ogg'
                            orphan.mkdir()
                            (orphan / 'do-not-remove').write_text('not a regular audio file')
                    if case == 'legacy':
                        (root / 'library.properties').write_text('count=0\nenabled=true\n')
                    if case == 'filesafety':
                        entries = ['count=5']
                        for number, data in enumerate((b'OggSvalid', b'', b'Ogg', b'notogg', b'OggSlinked'), 1):
                            track_id = '00000000-0000-0000-0000-' + f'{number:012d}'
                            entries.append(f'{number-1}.id={track_id}')
                            path = root / (track_id + '.ogg')
                            if number == 5:
                                outside = work / 'linked-audio'; outside.write_bytes(data); path.symlink_to(outside)
                            else:
                                path.write_bytes(data)
                        (root / '------------------------------------.ogg').write_text('user file')
                        (root / '00000000-0000-0000-0000-000000000099.ogg').mkdir()
                        (root / 'dangling.ogg').symlink_to(work / 'no-such-audio')
                        (root / 'library.properties').write_text('\n'.join(entries))
                    if case == 'symlinkindex':
                        target = work / 'external-index'; target.write_text('count=0\nenabled=true\n')
                        (root / 'library.properties').symlink_to(target)
                    if case == 'symlinkroot':
                        target = work / 'external-root'; root.rename(target); root.symlink_to(target, target_is_directory=True)
                    if case == 'corrupt':
                        (root / 'library.properties').write_text('count=not a number\n')
                    subprocess.run([shutil.which('java'), '-cp', temp, 'LocalLibraryHarness', str(root), case], check=True, timeout=30,
                                   env={**os.environ, **({'PATH': '/nonexistent'} if case == 'missing' else {})})
            subprocess.run(['java', '-cp', temp, 'LocalPlaybackHarness', str(work / 'playback')], check=True, timeout=20)
            subprocess.run(['java', '-cp', temp, 'MixedHarness', str(work / 'mixed')], check=True, timeout=20)


if __name__ == '__main__':
    unittest.main(argv=[arg for arg in sys.argv if arg != '--require-java'])
