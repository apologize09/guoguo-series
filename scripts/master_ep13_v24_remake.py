import json
import math
import os
import re
import shutil
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

DELIV_DIR = "/workspace/deliverables/ep13_father_love_16x9"
WORK_DIR = "/workspace/remake_v24_work"
os.makedirs(DELIV_DIR, exist_ok=True)
os.makedirs(WORK_DIR, exist_ok=True)

SEGS = [
    ("/workspace/.gemini/jetski/artifacts/v1_default_sobi_agent_cli_ed640aea-3dc7-4ddc-bb60-c10a873d386d/tool_outputs/artifact_145_video_base64.mp4", 7.000),
    ("/workspace/.gemini/jetski/artifacts/v1_default_sobi_agent_cli_ed640aea-3dc7-4ddc-bb60-c10a873d386d/tool_outputs/artifact_147_video_base64.mp4", 7.033),
    ("/workspace/.gemini/jetski/artifacts/v1_default_sobi_agent_cli_ed640aea-3dc7-4ddc-bb60-c10a873d386d/tool_outputs/artifact_148_video_base64.mp4", 5.500),
]
BGM_SRC = "/workspace/.gemini/jetski/artifacts/v1_default_sobi_agent_cli_ed640aea-3dc7-4ddc-bb60-c10a873d386d/tool_outputs/artifact_118_audio_base64.wav"
FINAL_MP4 = os.path.join(DELIV_DIR, "和果果长大的日子_EP13_当了果果爸爸之后_16x9高还原电影版.mp4")
FONT_PATH = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

W, H = 1920, 1080
FPS = 30
SR = 48000
TOTAL_DUR = sum(d for _, d in SEGS)  # 19.533s

# Warm cinematic captions: (t0, t1, text, color_hex, y_pos, font_size)
SUBTITLES = [
    (0.25, 3.80, "当了果果爸爸之后…", "#FFF8E7", 955, 50),
    (3.95, 6.90, "一声“爸爸”，突然击中心口", "#FFFFFF", 955, 50),
    (7.10, 10.90, "我突然懂了，什么是天赐的礼物", "#FFFFFF", 955, 50),
    (11.05, 13.95, "你就是我的全世界", "#FFF3D1", 955, 52),
    (14.15, 16.85, "原来最治愈的，是你纯真的笑", "#FFFFFF", 955, 50),
    (17.00, 19.48, "“原来父爱，是心甘情愿把所有温柔，都留给小小的你”", "#FFF3D1", 955, 44),
]


def run(cmd):
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Command failed: {' '.join(cmd)}\nSTDERR:\n{res.stderr}")
    return res


def create_vignette_png(path):
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    start_y = int(H * 0.74)
    for y in range(start_y, H):
        t = (y - start_y) / (H - start_y)
        arr[y, :, 3] = int(130 * (t ** 1.6))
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
    r = int(color_hex[1:3], 16)
    g = int(color_hex[3:5], 16)
    b = int(color_hex[5:7], 16)
    draw.text((x + 3, y + 4), text, font=font, fill=(20, 14, 10, 150))
    draw.text(
        (x, y),
        text,
        font=font,
        fill=(r, g, b, 255),
        stroke_width=4,
        stroke_fill=(38, 25, 16, 225),
    )
    img.save(path)


def load_wav_float32(path, target_dur):
    raw_path = os.path.join(WORK_DIR, os.path.basename(path) + ".f32")
    run([
        "ffmpeg", "-y", "-i", path,
        "-t", f"{target_dur:.4f}",
        "-ac", "2", "-ar", str(SR),
        "-f", "f32le", raw_path,
    ])
    data = np.fromfile(raw_path, dtype=np.float32).reshape(-1, 2)
    n = int(round(target_dur * SR))
    if len(data) < n:
        data = np.vstack([data, np.zeros((n - len(data), 2), dtype=np.float32)])
    else:
        data = data[:n]
    return data


def save_wav_pcm16(data, path):
    pcm = (np.clip(data, -0.99, 0.99) * 32767.0).astype(np.int16)
    raw = path + ".s16"
    pcm.tofile(raw)
    run(["ffmpeg", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", raw, path])


def synth_heartbeat_sfx(total_samples):
    """Gentle cinematic warm heartbeat double-pulse at 3.92s ('突然击中心口')."""
    sfx = np.zeros((total_samples, 2), dtype=np.float32)
    for t0, amp, f0 in [(3.92, 0.28, 62.0), (4.20, 0.20, 52.0)]:
        i0 = int(t0 * SR)
        n = int(0.22 * SR)
        t = np.arange(n, dtype=np.float32) / SR
        env = np.exp(-18.0 * t) * (1.0 - np.exp(-120.0 * t))
        sig = amp * np.sin(2 * math.pi * f0 * t) * env
        sfx[i0:i0 + n, 0] += sig
        sfx[i0:i0 + n, 1] += sig
    return sfx


def main():
    print("1. Normalizing 3 EDIT segments to 1920x1080 @ 30fps & extracting raw natural vocals...")
    norm_videos = []
    vocal_segs = []
    for idx, (src, dur) in enumerate(SEGS, 1):
        # Archive clean segment in deliverables
        shutil.copy2(src, os.path.join(DELIV_DIR, f"Seg0{idx}_V5高还原片段_16x9.mp4"))
        out_v = os.path.join(WORK_DIR, f"seg0{idx}_1080p.mp4")
        run([
            "ffmpeg", "-y", "-i", src,
            "-t", f"{dur:.4f}",
            "-vf", f"scale={W}:{H}:flags=lanczos,unsharp=3:3:0.30:3:3:0.0,fps={FPS},setsar=1",
            "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
            out_v,
        ])
        norm_videos.append(out_v)

        seg_a = load_wav_float32(src, dur)
        fn = int(0.015 * SR)
        ramp = 0.5 * (1.0 - np.cos(np.pi * np.arange(fn, dtype=np.float32) / fn))
        seg_a[:fn] *= ramp[:, None]
        seg_a[-fn:] *= ramp[::-1, None]
        vocal_segs.append(seg_a)

    shutil.copy2(BGM_SRC, os.path.join(DELIV_DIR, "BGM_温暖父爱钢琴弦乐.wav"))
    vocals = np.vstack(vocal_segs)
    total_samples = len(vocals)

    print("2. Pre-normalizing emotional BGM to -14 LUFS and mixing with raw natural vocals...")
    bgm_norm_wav = os.path.join(WORK_DIR, "bgm_norm_14lufs.wav")
    run([
        "ffmpeg", "-y", "-i", BGM_SRC,
        "-af", "loudnorm=I=-14.0:TP=-1.5:LRA=8",
        "-ar", str(SR), "-ac", "2", bgm_norm_wav,
    ])
    bgm = load_wav_float32(bgm_norm_wav, TOTAL_DUR)
    env = np.full(total_samples, 0.78, dtype=np.float32)

    # Clear warm piano opening while Guoguo calls "啊~ 爸~ 爸~" (0.0s - 3.9s)
    i_open = int(3.90 * SR)
    env[:i_open] = 0.46
    # Lush emotional strings swell from 3.90s -> 4.60s when Dad's eyes widen
    i_sw = int(4.60 * SR)
    env[i_open:i_sw] = np.linspace(0.46, 0.82, i_sw - i_open, dtype=np.float32)
    env[i_sw:] = 0.82

    # Gentle natural ducking during Guoguo's second "爸~" (7.0-8.6s) and giggles (14.5-17.2s)
    for t0, t1, lv in [(7.0, 8.6, 0.60), (14.5, 17.2, 0.62)]:
        a, b = int(t0 * SR), int(t1 * SR)
        tn = int(0.08 * SR)
        env[a:a + tn] = np.linspace(env[a], lv, tn, dtype=np.float32)
        env[a + tn:b - tn] = lv
        env[b - tn:b] = np.linspace(lv, env[b], tn, dtype=np.float32)

    # Smooth emotional fade out over final 0.8s
    tail_n = int(0.80 * SR)
    env[-tail_n:] *= np.linspace(1.0, 0.08, tail_n, dtype=np.float32)

    hb = synth_heartbeat_sfx(total_samples)
    mixed = vocals * 0.95 + bgm * env[:, None] + hb
    pre_mix = os.path.join(WORK_DIR, "pre_mix.wav")
    save_wav_pcm16(mixed, pre_mix)

    print("3. Loudness mastering to -12.3 LUFS, True Peak <= -1.0 dBTP...")
    p1 = subprocess.run([
        "ffmpeg", "-y", "-i", pre_mix,
        "-af", "loudnorm=I=-12.3:TP=-1.2:LRA=9:print_format=json",
        "-f", "null", "-",
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    stats = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.S).group(0))
    master_wav = os.path.join(WORK_DIR, "master_audio.wav")
    af_p2 = (
        f"loudnorm=I=-12.3:TP=-1.2:LRA=9:linear=true:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']},"
        f"aresample=192000,alimiter=limit=0.83:level=disabled,aresample={SR}"
    )
    run(["ffmpeg", "-y", "-i", pre_mix, "-af", af_p2, master_wav])

    print("4. Compositing 1080p 16:9 final master with cinematic captions...")
    concat_txt = os.path.join(WORK_DIR, "concat.txt")
    with open(concat_txt, "w") as f:
        for v in norm_videos:
            f.write(f"file '{v}'\n")
    joined_v = os.path.join(WORK_DIR, "joined_1080p.mp4")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt, "-c", "copy", joined_v])

    vig = os.path.join(WORK_DIR, "vignette_16x9.png")
    create_vignette_png(vig)

    cmd = ["ffmpeg", "-y", "-i", joined_v, "-i", master_wav, "-i", vig]
    fparts = ["[0:v][2:v]overlay=0:0[v0]"]
    prev = "v0"
    for idx, (t0, t1, txt, col, ypos, fsz) in enumerate(SUBTITLES, 1):
        sp = os.path.join(WORK_DIR, f"sub_{idx}.png")
        create_subtitle_png(txt, col, ypos, fsz, sp)
        cmd.extend(["-i", sp])
        inp = idx + 2
        nxt = f"v{idx}"
        fparts.append(f"[{prev}][{inp}:v]overlay=0:0:enable='between(t,{t0:.2f},{t1:.2f})'[{nxt}]")
        prev = nxt

    cmd.extend([
        "-filter_complex", ";".join(fparts),
        "-map", f"[{prev}]", "-map", "1:a",
        "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
        "-movflags", "+faststart", "-shortest",
        FINAL_MP4,
    ])
    run(cmd)

    # Create compressed QC proxy
    proxy = os.path.join(WORK_DIR, "qc_proxy_ep13.mp4")
    run(["ffmpeg", "-y", "-i", FINAL_MP4, "-vf", "scale=960:540", "-c:v", "libx264", "-crf", "24", "-c:a", "copy", proxy])

    print("5. Automated QC...")
    bd = subprocess.run([
        "ffmpeg", "-i", FINAL_MP4,
        "-vf", "blackdetect=d=0.04:pix_th=0.10",
        "-af", "loudnorm=I=-12.3:TP=-1.0:LRA=9:print_format=json",
        "-f", "null", "-",
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    blacks = [ln for ln in bd.stderr.splitlines() if "black_start" in ln]
    fstats = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", bd.stderr, re.S).group(0))
    probe = run([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration,size",
        "-show_entries", "stream=codec_name,width,height,r_frame_rate",
        "-of", "default=noprint_wrappers=1",
        FINAL_MP4,
    ])
    print("=== EP13 FINAL QC SUMMARY ===")
    print(probe.stdout.strip())
    print(f"Black frames: {len(blacks)}")
    print(f"Measured LUFS: {fstats.get('input_i')} LUFS")
    print(f"Measured True Peak: {fstats.get('input_tp')} dBTP")
    print(f"Saved: {FINAL_MP4}")


if __name__ == "__main__":
    main()
