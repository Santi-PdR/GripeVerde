#!/usr/bin/env python3
"""Execute the real bounded beam cache and compare segments against endpoint geometry."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'src/main/java/com/eternalcraft/gripeverde/client/render/SearchlightGeometry.java'
HARNESS = r'''package com.eternalcraft.gripeverde.client.render;
public class SearchlightHarness {
 static void check(boolean b,String msg){if(!b)throw new AssertionError(msg);}
 static int[] oracle(int angle,int length,int halfWidth,int alpha){
  int[] out=new int[111];int at=1,px=0,py=0,ph=1;
  for(int step=1;step<=22;step++){
   float progress=step/22f;int x=(int)(Math.cos(angle/1024f)*length*progress),y=(int)(Math.sin(angle/1024f)*length*progress);
   int half=1+(int)(halfWidth*progress),opacity=(int)(alpha*(1-progress*0.8f)),span=Math.max(ph,half);
   if(opacity>1){out[at++]=Math.min(px,x);out[at++]=Math.min(py,y)-span;out[at++]=Math.max(px,x)+1;out[at++]=Math.max(py,y)+span;out[at++]=opacity;}
   px=x;py=y;ph=half;
  }
  out[0]=at;return out;
 }
 public static void main(String[] args){
  SearchlightGeometry cache=new SearchlightGeometry();int cases=0;
  java.util.Set<int[]> allocated=java.util.Collections.newSetFromMap(new java.util.IdentityHashMap<>());
  for(int angle=-2900;angle<=-400;angle+=7)for(int length:new int[]{192,211,320,640,1513})for(int alpha:new int[]{0,2,20,26}){
   int half=(length%2==0?8:9);int[] actual=cache.get(angle,length,half,alpha);allocated.add(actual);
   check(java.util.Arrays.equals(actual,oracle(angle,length,half,alpha))||equalValid(actual,oracle(angle,length,half,alpha)),"beam geometry differs from endpoint oracle");
   check(cache.get(angle,length,half,alpha)==actual,"same key failed to reuse storage");
   for(int i=1;i<actual[0];i+=5){
    check(actual[i]<actual[i+2]&&actual[i+1]<actual[i+3],"inverted segment");
    if(i>1)check(actual[i]<=actual[i-5+2]&&actual[i+2]>=actual[i-5]&&actual[i+1]<=actual[i-5+3]&&actual[i+3]>=actual[i-5+1],"visible vertical gap in beam");
   }
   cases++;
  }
  check(allocated.size()<=256,"cache allocates new buffers after its fixed capacity");
  int[] sample=cache.get(-758,320,9,26).clone();
  for(int i=0;i<10000;i++)cache.get(-400-i,250+i,6+i%4,20+i%7);
  check(equalValid(sample,cache.get(-758,320,9,26)),"geometry changed after eviction/regeneration");
  System.out.println("Searchlights: "+cases+" exact-key cases, connected segments, <=256 reusable buffers and eviction/regeneration passed");
 }
 static boolean equalValid(int[] a,int[] b){if(a[0]!=b[0])return false;for(int i=1;i<a[0];i++)if(a[i]!=b[i])return false;return true;}
}'''


class Searchlights(unittest.TestCase):
    def test_wiring(self):
        source = (ROOT / 'src/main/java/com/eternalcraft/gripeverde/client/render/AtmosphereRenderer.java').read_text()
        self.assertIn('BEAM_GEOMETRY.get(', source)
        self.assertNotIn('BEAM_MEMO', source)

    @unittest.skipUnless(shutil.which('java') and shutil.which('javac'), 'Java 17 required')
    def test_geometry(self):
        with tempfile.TemporaryDirectory() as temp:
            package = Path(temp) / 'com/eternalcraft/gripeverde/client/render'
            package.mkdir(parents=True)
            file = package / 'SearchlightGeometry.java'
            file.write_text(SOURCE.read_text())
            harness = package / 'SearchlightHarness.java'
            harness.write_text(HARNESS)
            subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-d', temp, str(file), str(harness)], check=True, timeout=60)
            subprocess.run(['java', '-cp', temp, 'com.eternalcraft.gripeverde.client.render.SearchlightHarness'], check=True, timeout=30)


if __name__ == '__main__':
    if '--require-java' in sys.argv:
        sys.argv.remove('--require-java')
        if not (shutil.which('java') and shutil.which('javac')):
            raise SystemExit('Java 17 required')
    unittest.main()
