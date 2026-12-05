#!/usr/bin/env python3
"""Native Windows smoke test of the EXACT runtime extracted from the built mod JAR.
No provider download: versions, bundled JS runtime and generated-tone conversion.
"""
from pathlib import Path
import os
import hashlib
import subprocess
import sys
import tempfile

JAVA = '''import java.nio.file.*;import com.eternalcraft.gripeverde.client.audio.BundledMusicTools;
public class RuntimeSmoke {public static void main(String[] args)throws Exception{
var tools=BundledMusicTools.prepare(Path.of(args[0]));System.out.println(tools.ffmpegDirectory());}}
'''


def main():
    if os.name != 'nt':
        raise SystemExit('This smoke test must run on Windows x86-64')
    jar = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory(prefix='gripeverde runtime 100% ') as tmp:
        work = Path(tmp)
        source = work / 'RuntimeSmoke.java'
        source.write_text(JAVA)
        subprocess.run(['javac', '--release', '17', '-cp', str(jar), str(source)], check=True, timeout=60)
        result = subprocess.run(['java', '-cp', str(jar) + os.pathsep + tmp, 'RuntimeSmoke', tmp],
                                text=True, capture_output=True, check=True, timeout=180)
        tools = Path(result.stdout.strip().splitlines()[-1])
        env = {**os.environ, 'DENO_NO_UPDATE_CHECK': '1', 'PATH': str(tools) + os.pathsep + str(Path(os.environ['SystemRoot']) / 'System32')}
        for name in ('yt-dlp', 'ffmpeg', 'ffprobe', 'deno'):
            flag = '--version' if name in ('yt-dlp', 'deno') else '-version'
            subprocess.run([str(tools / (name + '.exe')), flag], env=env, check=True, timeout=60)
        subprocess.run([str(tools / 'yt-dlp.exe'), '--ignore-config', '--no-plugin-dirs', '--js-runtimes',
                        'deno:' + str(tools / 'deno.exe'), '--newline', '--progress', '--progress-delta', '0.5',
                        '--progress-template', 'download:GV_DOWNLOAD:%(progress._percent_str)s',
                        '--progress-template', 'postprocess:GV_CONVERT', '--no-colors', '--help'], env=env, check=True, timeout=60,
                       stdout=subprocess.DEVNULL)
        output = work / 'tone.ogg'
        subprocess.run([str(tools / 'ffmpeg.exe'), '-hide_banner', '-y', '-f', 'lavfi', '-i',
                        'sine=frequency=440:duration=0.2', '-c:a', 'libvorbis', str(output)],
                       env=env, check=True, timeout=60)
        probe = subprocess.run([str(tools / 'ffprobe.exe'), '-v', 'error', '-show_entries', 'stream=codec_name',
                                '-of', 'default=noprint_wrappers=1:nokey=1', str(output)],
                               env=env, capture_output=True, text=True, check=True, timeout=30)
        if probe.stdout.strip() != 'vorbis':
            raise RuntimeError('Embedded FFmpeg did not produce Vorbis audio')
        javascript = subprocess.run([str(tools / 'deno.exe'), 'eval', '--no-config', 'console.log(6 * 7)'],
                                    env=env, capture_output=True, text=True, check=True, timeout=30)
        if javascript.stdout.strip() != '42':
            raise RuntimeError('Embedded JavaScript runtime did not execute the offline fixture')
        digest = hashlib.sha256()
        with jar.open('rb') as source:
            for chunk in iter(lambda: source.read(1024 * 1024), b''):
                digest.update(chunk)
        print('::notice title=Verified candidate JAR::Size=' + str(jar.stat().st_size)
              + ' bytes; SHA-256=' + digest.hexdigest(), flush=True)
        print('Windows embedded runtime: all executables and Vorbis conversion passed without PATH tools')


if __name__ == '__main__':
    try:
        main()
    except Exception as failure:
        import traceback
        detail = str(failure) + '\n' + str(getattr(failure, 'stderr', '') or '') + '\n' + traceback.format_exc()
        escaped = detail[-3500:].replace('%', '%25').replace('\r', '%0D').replace('\n', '%0A')
        print('::error title=Embedded Windows runtime smoke::' + escaped, flush=True)
        raise
