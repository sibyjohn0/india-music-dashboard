#!/usr/bin/env python3
"""make_feature_reel.py -- stitch the feature card + end card into a silent
vertical reel. No artist-supplied video needed (unlike the Jaybird reel this is
modeled on) -- just the two branded stills, each held for a few seconds.

Uses imageio_ffmpeg's bundled binary rather than assuming system ffmpeg is
installed, matching why this repo already depends on imageio-ffmpeg (see
requirements.txt: "bundled ffmpeg backend ... system ffmpeg not installed on
runners").

Usage: make_feature_reel.py <feature_card.png> <end_card.png> <out.mp4>
"""
import subprocess
import sys

import imageio_ffmpeg

FEATURE_SECONDS = 6.0
END_SECONDS = 3.5


def make_reel(feature_png, end_png, out_mp4):
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    filter_complex = (
        f"[0:v]scale=1080:1920,setsar=1,fps=30,format=yuv420p,fade=t=out:st={FEATURE_SECONDS-0.3}:d=0.3[v0];"
        f"[1:v]scale=1080:1920,setsar=1,fps=30,format=yuv420p,fade=t=in:st=0:d=0.3[v1];"
        f"[v0][v1]concat=n=2:v=1:a=0[v]"
    )
    cmd = [
        ffmpeg, "-y", "-loglevel", "error",
        "-loop", "1", "-t", str(FEATURE_SECONDS), "-i", feature_png,
        "-loop", "1", "-t", str(END_SECONDS), "-i", end_png,
        "-filter_complex", filter_complex,
        "-map", "[v]",
        "-c:v", "libx264", "-preset", "slow", "-b:v", "3200k",
        "-maxrate", "4500k", "-bufsize", "9000k", "-profile:v", "high",
        "-movflags", "+faststart",
        out_mp4,
    ]
    subprocess.run(cmd, check=True)
    print(f"wrote {out_mp4}")


if __name__ == "__main__":
    make_reel(*sys.argv[1:4])
