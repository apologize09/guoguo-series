import json
import math
import os
import re
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

DELIV_DIR = "/workspace/deliverables/ep12_pumpkin_spoon_9x16"
WORK_DIR = "/workspace/ep12_mastering_work"
os.makedirs(WORK_DIR, exist_ok=True)

SHOTS = [
    (os.path.join(DELIV_DIR, "Shot01_视频_爸喂试毒_9x16.mp4"), 3.50),
    (os.path.join(DELIV_DIR, "Shot02_视频_鼓腮摇手指扭头_9x16.mp4"), 4.00),
    (os.path.join(DELIV_DIR, "Shot03_视频_妈接同勺秒真香_9x16.mp4"), 4.00),
    (os.path.join(DELIV_DIR, "Shot04_v2_视频_纯真歪头露龈甜笑_9x16.mp4"), 3.50),
]
BGM_PATH = os.path.join(DELIV_DIR, "BGM_轻喜剧亲子配乐.wav")
FINAL_MP4 = os.path.join(DELIV_DIR, "和果果长大的日子_EP12_妈喂是山珍海味爸喂是毒药试菜_9x16竖版.mp4")
FONT_PATH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

W, H = 1080, 1920
FPS = 30
SR = 48000
TOTAL_DUR = sum(d for _, d in SHOTS)  # 15.00s

# Dual-layer subtitle cues: (start_s, end_s, text, color_hex, y_pos, font_size)
# Positioned in Douyin/WeChat Channels safe zone (74%-81% height)
SUBTITLES = [
    (0.15, 1.85, "爸：“来，张嘴啊~”", "#FFFFFF", 1410, 52),
    (1.65, 3.45, "（爸爸喂的？先验验毒…）", "#FFF3D1", 1495, 56),
    (3.70, 7.40, "（达咩！休想碰我！）", "#FFF3D1", 1495, 58),
    (7.70, 9.50, "妈：“果果吃呀~”", "#FFFFFF", 1410, 52),
    (9.25, 11.45, "（妈妈手里的真香！！）", "#FFF3D1", 1495, 58),
    (12.10, 14.95, "（咦？爸爸怎么不开心呀~）", "#FFF3D1", 1495, 56),
]


def run(cmd):
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Command failed: {' '.join(cmd)}\nSTDERR:\n{res.stderr}")
    return res


def create_vignette_png(path):
    """Bottom 26% soft dark gradient vignette for subtitle legibility."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    start_y = int(H * 0.72)
    for y in range(start_y, H):
        t = (y - start_y) / (H - start_y)
        # Smooth ease-in up to alpha ~135 (53% opacity at very bottom)
        alpha = int(135 * (t ** 1.6))
        arr[y, :, 3] = alpha
    Image.fromarray(arr, "RGBA").save(path)


def create_subtitle_png(text, color_hex, y_pos, font_size, path):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT_PATH, font_size, index=2)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = (W - tw) // 2
    y = y_pos - th // 2

    # Soft dark drop shadow + crisp dark outline for readability on sunlit scenes
    r = int(color_hex[1:3], 16)
    g = int(color_hex[3:5], 16)
    b = int(color_hex[5:7], 16)

    draw.text((x + 3, y + 5), text, font=font, fill=(20, 14, 10, 150))
    draw.text(
        (x, y),
        text,
        font=font,
        fill=(r, g, b, 255),
        stroke_width=5,
        stroke_fill=(40, 28, 20, 235),
    )
    img.save(path)


def synth_sfx_track(total_samples):
    """Synthesize subtle, clean comedic accent SFX (wood tap + sparkle chime + sweet baby chime)."""
    sfx = np.zeros((total_samples, 2), dtype=np.float32)

    def add_tone(t_start, dur, freqs, amps, decay=12.0):
        i0 = int(t_start * SR)
        n = int(dur * SR)
        if i0 + n > total_samples:
            n = total_samples - i0
        t = np.arange(n, dtype=np.float32) / SR
        env = np.exp(-decay * t) * (1.0 - np.exp(-200.0 * t))
        sig = np.zeros(n, dtype=np.float32)
        for f, a in zip(freqs, amps):
            sig += a * np.sin(2 * math.pi * f * t)
        sig *= env
        sfx[i0:i0 + n, 0] += sig
        sfx[i0:i0 + n, 1] += sig

    # Shot 02: playful double wooden finger-wag tap at 4.25s and 4.65s
    add_tone(4.25, 0.14, [620.0, 1240.0], [0.16, 0.06], decay=28.0)
    add_tone(4.65, 0.14, [740.0, 1480.0], [0.16, 0.06], decay=28.0)

    # Shot 03: bright joyful sparkle chime when Guoguo's eyes light up at 8.45s
    add_tone(8.45, 0.45, [1046.5, 1318.5, 1568.0, 2093.0], [0.10, 0.09, 0.08, 0.06], decay=7.5)
    add_tone(8.62, 0.40, [1568.0, 2093.0, 2637.0], [0.09, 0.08, 0.05], decay=8.5)

    # Shot 04: sweet innocent music-box twinkle right as Guoguo beams his pure toothless smile at 12.60s
    add_tone(12.60, 0.35, [1318.5, 1975.5], [0.09, 0.05], decay=9.0)
    add_tone(12.75, 0.40, [1568.0, 2349.3], [0.09, 0.05], decay=8.0)

    return sfx


def load_wav_float32(path, target_dur):
    raw_path = os.path.join(WORK_DIR, os.path.basename(path) + ".f32")
    run([
        "ffmpeg", "-y", "-i", path,
        "-t", f"{target_dur:.4f}",
        "-ac", "2", "-ar", str(SR),
        "-f", "f32le", raw_path,
    ])
    data = np.fromfile(raw_path, dtype=np.float32)
    n_samples = int(round(target_dur * SR))
    data = data.reshape(-1, 2)
    if len(data) < n_samples:
        pad = np.zeros((n_samples - len(data), 2), dtype=np.float32)
        data = np.vstack([data, pad])
    else:
        data = data[:n_samples]
    return data


def save_wav_pcm16(data, path):
    clipped = np.clip(data, -0.99, 0.99)
    pcm = (clipped * 32767.0).astype(np.int16)
    raw_path = path + ".s16"
    pcm.tofile(raw_path)
    run([
        "ffmpeg", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2",
        "-i", raw_path, path,
    ])


def main():
    print("1. Normalizing 4 shots to 1080x1920 @ 30fps and extracting raw natural vocal audio...")
    norm_videos = []
    vocal_segments = []
    for idx, (src, dur) in enumerate(SHOTS, 1):
        out_v = os.path.join(WORK_DIR, f"shot0{idx}_norm.mp4")
        run([
            "ffmpeg", "-y", "-i", src,
            "-t", f"{dur:.4f}",
            "-vf", f"scale={W}:{H}:flags=lanczos,unsharp=3:3:0.35:3:3:0.0,fps={FPS},setsar=1",
            "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
            out_v,
        ])
        norm_videos.append(out_v)

        # Raw natural vocal pass-through (NO heavy EQ, NO afftdn, NO de-esser, NO compressor)
        # Only tiny 15ms cosine edge fades at cut boundaries to prevent clicks
        seg = load_wav_float32(src, dur)
        fade_n = int(0.015 * SR)
        ramp = 0.5 * (1.0 - np.cos(np.pi * np.arange(fade_n, dtype=np.float32) / fade_n))
        seg[:fade_n] *= ramp[:, None]
        seg[-fade_n:] *= ramp[::-1, None]
        vocal_segments.append(seg)

    vocals = np.vstack(vocal_segments)
    total_samples = len(vocals)
    print(f"   Concatenated raw natural vocals: {total_samples / SR:.3f}s")

    print("2. Preparing BGM with smooth ducking + 1.2s Silence Drop on Shot 04 punchline...")
    bgm = load_wav_float32(BGM_PATH, TOTAL_DUR)
    # Build smooth envelope (45ms transitions)
    env = np.full(total_samples, 0.14, dtype=np.float32)

    def set_region(t0, t1, level, trans=0.045):
        i0 = int(t0 * SR)
        i1 = int(t1 * SR)
        tn = max(1, int(trans * SR))
        # Fade into region
        a0 = max(0, i0 - tn)
        if i0 > a0:
            cur = env[a0]
            w = np.linspace(cur, level, i0 - a0, dtype=np.float32)
            env[a0:i0] = w
        env[i0:i1] = level
        # Fade out of region
        b1 = min(total_samples, i1 + tn)
        if b1 > i1:
            nxt = env[min(total_samples - 1, b1)]
            w = np.linspace(level, nxt, b1 - i1, dtype=np.float32)
            env[i1:b1] = w

    # Duck gently during Dad & Mom lines (0.10 standard ducking)
    set_region(0.10, 1.85, 0.085, 0.045)
    set_region(7.65, 9.55, 0.085, 0.045)
    # 1.2s BGM Silence Drop on Shot 04 smug eyebrow raise (12.25s - 13.45s)
    set_region(12.25, 13.45, 0.005, 0.045)
    # Gentle tail fade out on final 0.35s
    tail_n = int(0.35 * SR)
    env[-tail_n:] *= np.linspace(1.0, 0.15, tail_n, dtype=np.float32)

    sfx = synth_sfx_track(total_samples)
    mixed = vocals * 1.10 + bgm * env[:, None] + sfx * 0.65
    pre_mix_wav = os.path.join(WORK_DIR, "pre_mix.wav")
    save_wav_pcm16(mixed, pre_mix_wav)

    print("3. Loudness mastering to -12.3 LUFS, True Peak <= -1.0 dBTP...")
    # Pass 1 measure
    p1 = subprocess.run([
        "ffmpeg", "-y", "-i", pre_mix_wav,
        "-af", "loudnorm=I=-12.3:TP=-1.2:LRA=9:print_format=json",
        "-f", "null", "-",
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.S)
    stats = json.loads(m.group(0))
    master_wav = os.path.join(WORK_DIR, "master_audio.wav")
    af_p2 = (
        f"loudnorm=I=-12.3:TP=-1.2:LRA=9:linear=true:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']},"
        f"aresample=192000,alimiter=limit=0.83:level=disabled,aresample={SR}"
    )
    run(["ffmpeg", "-y", "-i", pre_mix_wav, "-af", af_p2, master_wav])

    print("4. Rendering vignette + dual-layer CJK captions and compositing final 9:16 MP4...")
    concat_txt = os.path.join(WORK_DIR, "concat.txt")
    with open(concat_txt, "w") as f:
        for v in norm_videos:
            f.write(f"file '{v}'\n")
    joined_v = os.path.join(WORK_DIR, "joined_video.mp4")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt, "-c", "copy", joined_v])

    vignette_png = os.path.join(WORK_DIR, "vignette.png")
    create_vignette_png(vignette_png)

    cmd = ["ffmpeg", "-y", "-i", joined_v, "-i", master_wav, "-i", vignette_png]
    filter_parts = ["[0:v][2:v]overlay=0:0[v0]"]
    prev = "v0"
    for idx, (t0, t1, txt, col, ypos, fsz) in enumerate(SUBTITLES, 1):
        sub_png = os.path.join(WORK_DIR, f"sub_{idx}.png")
        create_subtitle_png(txt, col, ypos, fsz, sub_png)
        cmd.extend(["-i", sub_png])
        inp_idx = idx + 2
        nxt = f"v{idx}"
        filter_parts.append(
            f"[{prev}][{inp_idx}:v]overlay=0:0:enable='between(t,{t0:.2f},{t1:.2f})'[{nxt}]"
        )
        prev = nxt

    cmd.extend([
        "-filter_complex", ";".join(filter_parts),
        "-map", f"[{prev}]", "-map", "1:a",
        "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
        "-movflags", "+faststart",
        "-shortest",
        FINAL_MP4,
    ])
    run(cmd)

    print("5. Running automated QC (blackdetect + loudness + stream probe)...")
    bd = subprocess.run([
        "ffmpeg", "-i", FINAL_MP4,
        "-vf", "blackdetect=d=0.04:pix_th=0.10",
        "-af", "loudnorm=I=-12.3:TP=-1.0:LRA=9:print_format=json",
        "-f", "null", "-",
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    black_lines = [ln for ln in bd.stderr.splitlines() if "black_start" in ln]
    m2 = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", bd.stderr, re.S)
    final_stats = json.loads(m2.group(0)) if m2 else {}
    probe = run([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration,size",
        "-show_entries", "stream=codec_name,width,height,r_frame_rate",
        "-of", "default=noprint_wrappers=1",
        FINAL_MP4,
    ])
    print("=== FINAL QC SUMMARY ===")
    print(probe.stdout.strip())
    print(f"Black frames detected: {len(black_lines)}")
    print(f"Measured Integrated Loudness: {final_stats.get('input_i')} LUFS")
    print(f"Measured True Peak: {final_stats.get('input_tp')} dBTP")
    print(f"Saved: {FINAL_MP4}")


if __name__ == "__main__":
    main()
