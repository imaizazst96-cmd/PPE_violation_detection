from pathlib import Path
import subprocess

NAMES = {"glove": "gloves", "shoes": "safety shoes", "goggles": "goggles", "helmet": "helmet"}


def banner(people):
    if not people:
        return "No person detected - PPE assessment unavailable"
    missing = [name for item, name in NAMES.items()
               if any("no_" + item in labels for labels in people)]
    unknown = [name for item, name in NAMES.items()
               if any("review_" + item in labels and item not in labels and "no_" + item not in labels for labels in people)]
    if missing:
        message = r"{\3c&H20209F&}WARNING - Possible missing: " + ", ".join(missing)
        if unknown:
            message += r"\NUnconfirmed on one or more people: " + ", ".join(unknown)
        return message
    if unknown:
        return "CHECK - PPE unconfirmed: " + ", ".join(unknown)
    if all(set(NAMES).issubset(labels) for labels in people):
        return "All four PPE categories detected on each sampled person"
    return "Limited assessment - some body regions could not be assessed"


def timestamp(seconds):
    ticks = round(seconds * 100)
    return f"{ticks // 360000}:{ticks // 6000 % 60:02}:{ticks // 100 % 60:02}.{ticks % 100:02}"


def render(directory, source, checks, end):
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 640
PlayResY: 360
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Banner,DejaVu Sans,16,&H00FFFFFF,&H00FFFFFF,&H00222222,&H00222222,-1,0,0,0,100,100,0,0,3,2,0,8,10,10,10,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for index, (start, items) in enumerate(checks):
        stop = checks[index+1][0] if index+1 < len(checks) else end
        label = banner(items)
        lines.append(f"Dialogue: 0,{timestamp(start)},{timestamp(stop)},Banner,,0,0,0,,{label}")
    (directory / "warnings.ass").write_text(header + "\n".join(lines), encoding="utf-8")
    output = directory / "review.mp4"
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", str(source),
                    "-t", str(end), "-map", "0:v:0", "-map", "0:a:0?", "-vf",
                    "scale=w='min(1280,iw)':h=-2,pad=ceil(iw/2)*2:ceil(ih/2)*2,ass=warnings.ass",
                    "-c:v", "libx264", "-threads", "2", "-preset", "veryfast", "-crf", "24",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-movflags", "+faststart", str(output)],
                   cwd=directory, check=True, capture_output=True, timeout=300)
    return output
