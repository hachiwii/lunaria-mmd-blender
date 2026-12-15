"""Stream contiguous 60 Hz RGB frames to the film's Rec.709 H.264 encoder."""

import subprocess

import numpy as np


def movie(output, size, fps, indices, render, music=None, output_size=None):
    command = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "%dx%d" % size,
        "-framerate",
        str(fps),
        "-i",
        "pipe:0",
    ]
    if music:
        # Slice the recording on the same clock as the picture. For 60 fps
        # there are exactly 800 audio samples per output frame at 48 kHz.
        command += [
            "-ss",
            f"{indices.start / fps:.9f}",
            "-i",
            str(music),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-af",
            f"volume=-6.7dB,aresample=48000,apad,atrim=end_sample={len(indices) * 48000 // fps}",
            "-c:a",
            "aac",
            "-b:a",
            "288k",
        ]
    else:
        command += ["-an"]
    scale = "scale="
    if output_size and output_size != size:
        # Resolve the complete OpenGL frame directly into the final encode.
        scale += "%d:%d:flags=lanczos+accurate_rnd:" % output_size
    command += [
        "-map_metadata",
        "-1",
        "-filter_threads",
        "2",
        "-vf",
        scale + "out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-color_primaries",
        "bt709",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-c:v",
        "libx264",
        "-threads",
        "3",
        "-preset",
        "fast",
        "-crf",
        "15",
        "-g",
        str(2 * fps),
        "-x264-params",
        "aq-mode=3:aq-strength=0.82:deblock=-1,-1:rc-lookahead=23:open-gop=0",
        "-video_track_timescale",
        "60000",
        "-movflags",
        "+faststart",
        str(output),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as enc:
        try:
            for j, index in enumerate(indices, 1):
                rgb = render(index)
                enc.stdin.write(np.ascontiguousarray(rgb).data)
                if j == 1 or j % fps == 0 or j == len(indices):
                    print(f"Frame {index + 1} ({j}/{len(indices)})", flush=True)
            enc.stdin.close()
            if enc.wait() != 0:
                raise RuntimeError("FFmpeg encoding failed. See its output above.")
        except BaseException:
            if enc.poll() is None:
                enc.kill()
            raise
