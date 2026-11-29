#!/usr/bin/env python3
"""把开屏视频的音轨按「静音开头 + 稳态噪声门控」处理一遍，输出新文件。

素材（intro.mp4）按 CC BY-NC-ND 4.0 授权，**不能修改后再发布**，
所以仓库里分发的是上游原件，这个脚本是给使用者在本机处理自己副本用的。

做什么：
  1. 前 --mute 秒静音（可指定淡入秒数）
  2. [--start, --end) 区段做稳态噪声门控（去掉"一直铺着"的宽频底噪）
  3. 视频流 -c:v copy 原样搬运，不重新编码

用法：
  # 只降噪
  python denoise_video.py in.mp4 out.mp4 --start 0.9 --end 2.55 --fmin 1800 --alpha 2.5

  # 静音开头 0.9 秒 + 降噪
  python denoise_video.py in.mp4 out.mp4 --mute 0.9 --fade 0.05 --start 0.9 --end 2.55

需要 ffmpeg 与 ffprobe 在 PATH 里；噪声门控本身依赖 numpy。
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        sys.stderr.write(p.stderr)
        raise SystemExit("命令失败: " + " ".join(cmd))
    return p.stdout


def require(tool):
    if shutil.which(tool) is None:
        raise SystemExit("找不到 %s，请先装好并加进 PATH" % tool)


def probe_duration(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
               "-of", "default=noprint_wrappers=1:nokey=1", path])
    return float(out.strip())


def extract_audio(src, dst, sr=48000):
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn",
         "-ac", "2", "-ar", str(sr), "-c:a", "pcm_s16le", dst])


def make_silence(src, dst, dur):
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-f", "lavfi",
         "-t", "%.3f" % dur, "-i", "anullsrc=r=48000:cl=stereo", "-shortest",
         "-c:a", "pcm_s16le", dst])


def gate(src, dst, start, end, fmin, alpha, floor):
    """调用同目录的 denoise.py 做稳态噪声门控"""
    denoiser = os.path.join(SCRIPT_DIR, "denoise.py")
    if not os.path.exists(denoiser):
        raise SystemExit("找不到 denoise.py，请和本脚本放在同一个目录")
    run([sys.executable, denoiser, src, dst,
         "--start", str(start), "--end", str(end),
         "--fmin", str(fmin), "--alpha", str(alpha), "--floor", str(floor)])


def remux(video, audio, out):
    run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", audio,
         "-map", "0:v:0", "-map", "1:a:0",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
         "-movflags", "+faststart", out])


def main():
    ap = argparse.ArgumentParser(description="开屏视频音轨：静音开头 + 稳态噪声门控")
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--mute", type=float, default=0.0, help="开头静音多少秒")
    ap.add_argument("--fade", type=float, default=0.05, help="静音之后的淡入秒数")
    ap.add_argument("--start", type=float, help="降噪区段起点（秒）")
    ap.add_argument("--end", type=float, help="降噪区段终点（秒）")
    ap.add_argument("--fmin", type=float, default=1800, help="门控起始频率（Hz）")
    ap.add_argument("--alpha", type=float, default=2.5, help="门控强度，1.5 温和 / 2.5 强")
    ap.add_argument("--floor", type=float, default=0.03, help="保留下限")
    args = ap.parse_args()

    require("ffmpeg")
    require("ffprobe")

    tmp = tempfile.mkdtemp(prefix="denvid_")
    try:
        work_wav = os.path.join(tmp, "work.wav")
        extract_audio(args.src, work_wav)
        print("音轨已拆出: %.2f 秒" % probe_duration(work_wav))

        cur = work_wav

        if args.mute > 0:
            sil = os.path.join(tmp, "sil.wav")
            make_silence(work_wav, sil, args.mute)
            # 静音段 + 原音轨，淡入接回
            fade = os.path.join(tmp, "faded.wav")
            run(["ffmpeg", "-v", "error", "-y", "-i", sil, "-i", work_wav,
                 "-filter_complex",
                 "[1:a]afade=t=in:st=%f:d=%f:curve=exp[main];"
                 "[0:a][main]concat=n=2:v=0:a=1[out]" % (args.mute, args.fade),
                 "-map", "[out]", "-c:a", "pcm_s16le", fade])
            cur = fade
            print("开头 %.2f 秒已静音（%.0f ms 淡入接回）" % (args.mute, args.fade * 1000))

        if args.start is not None and args.end is not None:
            gated = os.path.join(tmp, "gated.wav")
            gate(cur, gated, args.start, args.end, args.fmin, args.alpha, args.floor)
            cur = gated
            print("%.2f–%.2f 秒已做稳态噪声门控（>%.0f Hz，alpha=%.1f）"
                  % (args.start, args.end, args.fmin, args.alpha))

        # 视频流直接搬
        remux(args.src, cur, args.dst)
        print("输出: %s（视频流未重新编码）" % args.dst)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
