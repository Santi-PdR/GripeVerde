#!/usr/bin/env python3
"""Real bundle packager/extractor with tiny inert native fixtures (never executed).
Native Windows versions and Vorbis conversion run separately against the built JAR.
"""
from pathlib import Path
import hashlib
import json
import io
import lzma
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
import package_music_runtime as package

ROOT = Path(__file__).resolve().parents[1]
P = 'com/eternalcraft/gripeverde/client/audio/'
SOURCE = (ROOT / f'src/main/java/{P}BundledMusicTools.java').read_text()


def fixture(work):
    cache = work / 'cache'
    cache.mkdir()
    assets = []
    for name, content in [('yt-dlp.exe', b'MZ fixture yt-dlp')]:
        digest = hashlib.sha256(content).hexdigest()
        (cache / digest).write_bytes(content)
        assets.append(dict(name=name, kind='raw', sha256=digest, url='https://github.com/test/test/releases/download/v1/' + name))
    for name, files in [('ffmpeg.zip', {'bundle/bin/ffmpeg.exe': b'MZ fixture ffmpeg',
                                      'bundle/bin/ffprobe.exe': b'MZ fixture ffprobe',
                                      'bundle/bin/avcodec.dll': b'MZ fixture DLL' + bytes(range(256)) * 8192,
                                      'bundle/LICENSE.txt': b'original upstream license',
                                      '../../outside.txt': b'not installed'}),
                        ('deno.zip', {'deno.exe': b'MZ fixture deno'})]:
        archive = work / name
        with zipfile.ZipFile(archive, 'w') as output:
            for path, data in files.items():
                output.writestr(path, data)
        digest = package.sha256(archive)
        archive.replace(cache / digest)
        assets.append(dict(name=name, kind='zip', sha256=digest, url='https://github.com/test/test/releases/download/v1/' + name))
    lock = dict(platform='windows-x86_64', assets=assets)
    output = work / 'gripeverde/music-runtime'
    package.package(lock, output, cache)
    return lock, output, cache


HARNESS = r'''import java.nio.file.*;import java.util.*;import com.eternalcraft.gripeverde.client.audio.BundledMusicTools;
public class BundleHarness {static void check(boolean b,String why){if(!b)throw new AssertionError(why);}public static void main(String[] args)throws Exception{
 System.setProperty("os.name","Linux");System.setProperty("os.arch","amd64");
 try{BundledMusicTools.prepare(Path.of(args[0]));throw new AssertionError("unsupported platform accepted");}catch(java.io.IOException e){check(e.getMessage().equals("unsupported_platform"),"wrong platform message");}
 System.setProperty("os.name","Windows 11");
 Path root=Path.of(args[0]);var events=new ArrayList<BundledMusicTools.PreparationProgress>();
 var tools=BundledMusicTools.prepare(root,events::add);
 for(String stage:List.of("extracting_runtime","verifying_runtime")){
  var values=events.stream().filter(e->e.stage().equals(stage)).map(e->e.percent()).toList();
  check(!values.isEmpty()&&values.get(0)==0&&values.get(values.size()-1)==100,"incomplete progress: "+stage);
  check(values.size()<=101&&values.size()>2,"progress not bounded/measured: "+stage);
  for(int i=1;i<values.size();i++)check(values.get(i)>values.get(i-1),"progress regressed");
 }
 events.clear();BundledMusicTools.prepare(root,events::add);
 check(events.stream().allMatch(e->e.stage().equals("checking_runtime")),"cache extracted again");
 check(events.get(events.size()-1).percent()==100,"cache check did not finish");
 BundledMusicTools.prepare(root,e->{throw new IllegalStateException("broken UI observer");});
 check(Files.readString(tools.extractor()).equals("MZ fixture yt-dlp"),"wrong embedded extractor");
 check(Files.exists(tools.ffmpegDirectory().resolve("ffmpeg.exe"))&&Files.exists(tools.ffmpegDirectory().resolve("ffprobe.exe"))&&Files.exists(tools.deno()),"not self-contained");
 check(Files.exists(tools.ffmpegDirectory().resolve("avcodec.dll")),"shared runtime DLL omitted");
 check(!Files.exists(root.resolve("outside.txt")),"ZIP path escaped runtime");
 if(args.length>2){System.out.println("Legacy ZIP compatibility passed");return;}
 Path decoder=Path.of(args[1]).resolve("gripeverde/music-runtime/xz-decoder.jar");byte[] decoderOriginal=Files.readAllBytes(decoder);
 Files.writeString(decoder,"tampered decoder");
 try{BundledMusicTools.prepare(root.resolve("bad-decoder"));throw new AssertionError("tampered decoder loaded");}catch(java.io.IOException expected){}
 Files.write(decoder,decoderOriginal);
 var second=BundledMusicTools.prepare(root);check(tools.equals(second),"verified cache not reused");
 Files.writeString(tools.ffmpegDirectory().resolve("injected.dll"),"unverified DLL");
 var safe=BundledMusicTools.prepare(root);check(!Files.exists(safe.ffmpegDirectory().resolve("injected.dll")),"unlisted adjacent DLL was trusted");
 Thread.currentThread().interrupt();
 try{BundledMusicTools.prepare(root);throw new AssertionError("interrupted cache hashing continued");}
 catch(java.io.IOException expected){}finally{Thread.interrupted();}
 Path manifest=Path.of(args[1]).resolve("gripeverde/music-runtime/bundle.properties");byte[] original=Files.readAllBytes(manifest);
 for(String[] change:List.of(new String[]{"file.0.name","CON.exe"},new String[]{"file.0.name","bad."},new String[]{"file.1.name","YT-DLP.EXE"},new String[]{"file.0.archive","9"},new String[]{"archive.0.kind","unknown"})){
  var props=new Properties();try(var input=Files.newInputStream(manifest)){props.load(input);}props.setProperty(change[0],change[1]);
  try(var output=Files.newOutputStream(manifest)){props.store(output,"");}
  try{BundledMusicTools.prepare(root);throw new AssertionError("bad manifest accepted: "+Arrays.toString(change));}catch(java.io.IOException expected){}
  Files.write(manifest,original);
 }
 Path unsafe=root.resolve("unsafe"),external=root.resolve("external");Files.createDirectories(unsafe);Files.createDirectories(external);Files.createSymbolicLink(unsafe.resolve("runtime"),external);
 try{BundledMusicTools.prepare(unsafe);throw new AssertionError("linked runtime directory accepted");}catch(java.io.IOException expected){}
 Files.writeString(tools.extractor(),"MZ fixture CORRUPT");var repaired=BundledMusicTools.prepare(root);
 check(Files.readString(repaired.extractor()).equals("MZ fixture yt-dlp"),"tampered executable reused");
 Path interrupted=root.resolve("cancel-extract");
 try{
  BundledMusicTools.prepare(interrupted,e->{if(e.stage().equals("extracting_runtime")&&e.percent()>0)Thread.currentThread().interrupt();});
  throw new AssertionError("interrupted extraction continued");
 }catch(java.io.IOException expected){}finally{Thread.interrupted();}
 try(var children=Files.list(interrupted.resolve("runtime"))){check(children.noneMatch(p->p.getFileName().toString().startsWith("extract-")),"cancelled extraction leaked staging");}
 BundledMusicTools.prepare(interrupted);
 Path resource=Path.of(args[1]).resolve("gripeverde/music-runtime/yt-dlp.exe");Files.writeString(resource,"corrupt payload");
 try{BundledMusicTools.prepare(root.resolve("fresh"));throw new AssertionError("bad embedded checksum accepted");}catch(java.io.IOException expected){}
 try(var children=Files.list(root.resolve("fresh/runtime"))){check(children.noneMatch(p->p.getFileName().toString().startsWith("extract-")),"failed extraction leaked staging");}
 System.out.println("Embedded runtime: platform, complete offline extraction, hash/cache repair and ZIP containment passed");
}}'''


class Packaging(unittest.TestCase):
    def test_pinned_payload_and_original_notices(self):
        with tempfile.TemporaryDirectory() as temp:
            lock, output, cache = fixture(Path(temp))
            self.assertIn('file.count=5', (output / 'bundle.properties').read_text())
            with zipfile.ZipFile(io.BytesIO(lzma.decompress((output / 'ffmpeg.zip.xz').read_bytes()))) as archive:
                self.assertEqual(archive.read('bundle/LICENSE.txt'), b'original upstream license')
                self.assertEqual(archive.read('../../outside.txt'), b'not installed')
                self.assertTrue(all(e.compress_type == zipfile.ZIP_STORED for e in archive.infolist()))
            self.assertEqual(package.sha256(cache / lock['assets'][1]['sha256']), lock['assets'][1]['sha256'])
            self.assertTrue((output / 'xz-decoder.jar').is_file())
            self.assertTrue((output / 'licenses/yt-dlp-THIRD_PARTY_LICENSES.txt').is_file())
            self.assertTrue((output / 'provenance.json').is_file())

    def test_incremental_build_drops_old_archives_and_preserves_contents(self):
        with tempfile.TemporaryDirectory() as temp:
            lock, output, cache = fixture(Path(temp))
            (output / 'ffmpeg.zip').write_bytes(b'stale original distribution')
            package.package(lock, output, cache)
            self.assertFalse((output / 'ffmpeg.zip').exists())
            self.assertFalse(list(output.glob('*.part')))
            for asset in lock['assets']:
                if asset['kind'] != 'zip':
                    continue
                with zipfile.ZipFile(cache / asset['sha256']) as original, zipfile.ZipFile(
                        io.BytesIO(lzma.decompress((output / (asset['name'] + '.xz')).read_bytes()))) as packed:
                    self.assertEqual(original.namelist(), packed.namelist())
                    for name in original.namelist():
                        self.assertEqual(original.read(name), packed.read(name))

    def test_compaction_reduces_representative_redundant_binary_data(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            # Synthetic PE-like repeated instruction/data sections, NOT a real size benchmark.
            data = bytes(range(256)) * 4096
            with zipfile.ZipFile(root / 'input.zip', 'w', zipfile.ZIP_DEFLATED) as archive:
                for name in ('first.dll', 'second.dll', 'LICENSE'):
                    archive.writestr(name, data)
            package.compact_zip(root / 'input.zip', root / 'output.xz')
            self.assertLess((root / 'output.xz').stat().st_size, (root / 'input.zip').stat().st_size)

    def test_lock_and_build_gate(self):
        lock = json.loads((ROOT / 'tools/music-runtime.lock.json').read_text())
        for asset in lock['assets']:
            self.assertRegex(asset['sha256'], r'^[a-f0-9]{64}$')
            self.assertNotIn('/latest/', asset['url'])
        self.assertIn("dependsOn tasks.named('prepareEmbeddedMusicRuntime')", (ROOT / 'build.gradle').read_text())
        self.assertIn('getResourceAsStream', SOURCE)
        self.assertNotIn('http', SOURCE)
        for workflow in ('.github/workflows/build.yml', 'tools/ci/build.yml'):
            self.assertIn('python3 tools/test_bundled_music_tools.py --require-java', (ROOT / workflow).read_text())


class Executable(unittest.TestCase):
    def test_real_offline_extractor(self):
        if not shutil.which('java') or not shutil.which('javac'):
            if '--require-java' in sys.argv:
                self.fail('JDK 17 required')
            self.skipTest('JDK unavailable; CI requires execution')
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp)
            fixture(work)
            source = work / P / 'BundledMusicTools.java'
            source.parent.mkdir(parents=True, exist_ok=True)
            source.write_text(SOURCE)
            harness = work / 'BundleHarness.java'
            harness.write_text(HARNESS)
            subprocess.run(['javac', '--release', '17', '-d', temp, str(source), str(harness)], check=True, timeout=60)
            subprocess.run(['java', '-cp', temp, 'BundleHarness', str(work / 'music cache 100%'), temp], check=True, timeout=30)
            output = work / 'gripeverde/music-runtime'
            props = dict(line.split('=', 1) for line in (output / 'bundle.properties').read_text().splitlines())
            for index in range(int(props['archive.count'])):
                prefix = f'archive.{index}.'
                if props[prefix + 'kind'] == 'zip.xz':
                    name = props[prefix + 'name'][:-3]
                    payload = lzma.decompress((output / props[prefix + 'name']).read_bytes())
                    (output / name).write_bytes(payload)
                    props.update({prefix + 'name': name, prefix + 'kind': 'zip',
                                  prefix + 'size': str(len(payload)), prefix + 'sha256': hashlib.sha256(payload).hexdigest()})
            (output / 'yt-dlp.exe').write_bytes(b'MZ fixture yt-dlp')
            (output / 'bundle.properties').write_text('\n'.join(k + '=' + v for k, v in props.items()) + '\n')
            subprocess.run(['java', '-cp', temp, 'BundleHarness', str(work / 'legacy cache'), temp, 'legacy'], check=True, timeout=30)


if __name__ == '__main__':
    unittest.main(argv=[arg for arg in sys.argv if arg != '--require-java'])
