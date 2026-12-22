import os
import re

from .ffmpeg_builder import sanitize_filename

AUDIO_EXTS = {'.mp3', '.aac', '.m4a', '.ac3', '.eac3', '.opus', '.ogg', '.flac', '.wav', '.mka', '.dts', '.wma'}
SUB_EXTS = {'.srt', '.ass', '.ssa', '.vtt', '.sub', '.sup', '.idx'}
VIDEO_EXTS = {'.mkv', '.mp4', '.mov', '.avi', '.webm', '.flv', '.ts', '.m4v', '.wmv', '.mpg', '.mpeg', '.3gp'}
BITMAP_SUB_CODECS = {'hdmv_pgs_subtitle', 'dvd_subtitle', 'pgssub', 'vobsub', 'dvb_subtitle', 'xsub'}


def escape_ffmpeg_filter_path(path: str) -> str:
    escaped = str(path).replace('\\', '/').replace(':', '\\:').replace("'", "'\\''")
    return f"'{escaped}'"


def escape_concat_path(path: str) -> str:
    return str(os.path.abspath(path)).replace("'", "'\\''")


def detect_media_kind(filename: str, mime_type: str = "") -> str:
    ext = os.path.splitext(filename or "")[1].lower()
    mime = (mime_type or "").lower()
    if ext in SUB_EXTS or "subtitle" in mime or "x-subrip" in mime or "vtt" in mime:
        return "subtitle"
    if ext in AUDIO_EXTS or mime.startswith("audio/"):
        return "audio"
    if ext in VIDEO_EXTS or mime.startswith("video/"):
        return "video"
    return "unknown"


def _guess_track_label(filepath: str, fallback: str) -> str:
    base = os.path.splitext(os.path.basename(filepath))[0]
    cleaned = re.sub(r'[_\.]+', ' ', base).strip()
    return cleaned[:60] if cleaned else fallback


def build_concat_list_file(video_paths: list, list_path: str) -> str:
    with open(list_path, "w", encoding="utf-8") as f:
        for vp in video_paths:
            f.write(f"file '{escape_concat_path(vp)}'\n")
    return list_path


def build_video_concat_copy_cmd(list_path: str, output_filepath: str, progress_file: str = None) -> list:
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    if progress_file:
        cmd.extend(["-progress", progress_file])
    cmd.extend([
        "-f", "concat", "-safe", "0", "-i", list_path,
        "-c", "copy",
    ])
    if output_filepath.lower().endswith(".mp4"):
        cmd.extend(["-movflags", "+faststart"])
    cmd.append(output_filepath)
    return cmd


def build_video_concat_reencode_cmd(
    video_paths: list,
    output_filepath: str,
    width: int = 1280,
    height: int = 720,
    has_audio_flags: list = None,
    progress_file: str = None,
) -> list:
    width = max(2, (int(width or 1280) // 2) * 2)
    height = max(2, (int(height or 720) // 2) * 2)
    has_audio_flags = has_audio_flags or [True] * len(video_paths)

    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    if progress_file:
        cmd.extend(["-progress", progress_file])

    for vp in video_paths:
        cmd.extend(["-i", vp])

    n = len(video_paths)
    filters = []
    concat_inputs = []
    all_have_audio = all(has_audio_flags)

    for i in range(n):
        filters.append(
            f"[{i}:v:0]scale={width}:{height}:force_original_aspect_ratio=decrease,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30[v{i}]"
        )
        if all_have_audio:
            filters.append(f"[{i}:a:0]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[a{i}]")
            concat_inputs.append(f"[v{i}][a{i}]")
        else:
            concat_inputs.append(f"[v{i}]")

    if all_have_audio:
        filters.append(f"{''.join(concat_inputs)}concat=n={n}:v=1:a=1[outv][outa]")
        map_args = ["-map", "[outv]", "-map", "[outa]"]
        audio_args = ["-c:a", "aac", "-b:a", "192k"]
    else:
        filters.append(f"{''.join(concat_inputs)}concat=n={n}:v=1:a=0[outv]")
        map_args = ["-map", "[outv]"]
        audio_args = []

    cmd.extend([
        "-filter_complex", ";".join(filters),
        *map_args,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p",
        *audio_args,
    ])
    if output_filepath.lower().endswith(".mp4"):
        cmd.extend(["-movflags", "+faststart"])
    cmd.extend(["-threads", "0", output_filepath])
    return cmd


def build_mux_merge_cmd(
    base_video: str,
    audio_files: list,
    sub_files: list,
    output_filepath: str,
    keep_original_audio: bool = True,
    keep_original_subs: bool = True,
    hardsub: bool = False,
    ext: str = "MKV",
    progress_file: str = None,
) -> list:
    """
    Combine 1 base video with 0+ extra audio files and 0+ custom subtitle files
    in a single FFmpeg pass. Uses stream copy whenever possible for maximum speed.
    """
    ext = (ext or "MKV").upper()
    audio_files = list(audio_files or [])
    sub_files = list(sub_files or [])

    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    if progress_file:
        cmd.extend(["-progress", progress_file])

    cmd.extend(["-i", base_video])
    input_idx = 1

    audio_input_indices = []
    for af in audio_files:
        cmd.extend(["-i", af])
        audio_input_indices.append((input_idx, af))
        input_idx += 1

    sub_input_indices = []
    for sf in sub_files:
        cmd.extend(["-i", sf])
        sub_input_indices.append((input_idx, sf))
        input_idx += 1

    # Map base video
    cmd.extend(["-map", "0:v:0"])

    # Map audio tracks
    if keep_original_audio:
        cmd.extend(["-map", "0:a?"])
    for idx, _ in audio_input_indices:
        cmd.extend(["-map", f"{idx}:a?"])

    # Video & subtitle handling
    if hardsub and sub_files:
        vf_sub = f"subtitles={escape_ffmpeg_filter_path(sub_files[0])}"
        cmd.extend(["-vf", vf_sub, "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p"])
        # Keep remaining subtitles as softsubs when not targeting MP4 conflicts
        if len(sub_input_indices) > 1 and ext != "AVI":
            for idx, _ in sub_input_indices[1:]:
                cmd.extend(["-map", f"{idx}:s?"])
            cmd.extend(["-c:s", "mov_text" if ext == "MP4" else "copy"])
    else:
        cmd.extend(["-c:v", "copy"])
        if ext != "AVI":
            if keep_original_subs:
                cmd.extend(["-map", "0:s?"])
            for idx, _ in sub_input_indices:
                cmd.extend(["-map", f"{idx}:s?"])
            if keep_original_subs or sub_input_indices:
                cmd.extend(["-c:s", "mov_text" if ext == "MP4" else "copy"])

    # Audio codec handling
    if audio_files:
        if ext == "MP4":
            cmd.extend(["-c:a", "aac", "-b:a", "192k"])
        else:
            cmd.extend(["-c:a", "copy"])
    else:
        cmd.extend(["-c:a", "copy"])

    # Metadata titles for added audio/subtitle tracks
    if not keep_original_audio:
        for out_a, (_, af) in enumerate(audio_input_indices):
            cmd.extend([f"-metadata:s:a:{out_a}", f"title={_guess_track_label(af, f'Audio {out_a + 1}')}"])
    if audio_input_indices or not keep_original_audio:
        cmd.extend(["-disposition:a:0", "default"])

    if not hardsub and not keep_original_subs:
        for out_s, (_, sf) in enumerate(sub_input_indices):
            cmd.extend([f"-metadata:s:s:{out_s}", f"title={_guess_track_label(sf, f'Sub {out_s + 1}')}"])

    if ext == "MKV":
        cmd.extend(["-map_chapters", "0"])
    elif ext == "MP4":
        cmd.extend(["-movflags", "+faststart"])

    cmd.extend(["-threads", "0", output_filepath])
    return cmd


def make_merge_output_name(base_filename: str, mode: str, ext: str = "mkv") -> str:
    stem = os.path.splitext(sanitize_filename(base_filename or "merged_output"))[0]
    suffix = {
        "v2v": "Merged",
        "v2a": "MultiAudio",
        "v2s": "Subbed",
        "combo": "MergedAll",
    }.get(mode, "Merged")
    ext_clean = (ext or "mkv").lower().lstrip(".")
    return sanitize_filename(f"{stem}_{suffix}.{ext_clean}")


def build_stream_filter_cmd(
    input_filepath: str,
    output_filepath: str,
    keep_audio_indices: list,
    keep_sub_indices: list,
    ext: str = "MKV",
    sub_codecs_by_idx: dict = None,
    progress_file: str = None,
) -> list:
    """
    Losslessly remove unwanted audio/subtitle streams from a video by mapping only
    the kept stream indices with stream copy (-c copy) whenever container allows.
    """
    ext = (ext or "MKV").upper()
    sub_codecs_by_idx = sub_codecs_by_idx or {}
    keep_audio_indices = list(keep_audio_indices or [])
    keep_sub_indices = list(keep_sub_indices or [])

    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    if progress_file:
        cmd.extend(["-progress", progress_file])

    cmd.extend(["-i", input_filepath, "-map", "0:v:0"])

    for idx in keep_audio_indices:
        cmd.extend(["-map", f"0:{idx}"])

    if ext != "AVI":
        valid_subs = [
            idx for idx in keep_sub_indices
            if not (ext == "MP4" and str(sub_codecs_by_idx.get(idx, "")).lower() in BITMAP_SUB_CODECS)
        ]
        for idx in valid_subs:
            cmd.extend(["-map", f"0:{idx}"])
    else:
        valid_subs = []

    cmd.extend(["-c:v", "copy"])

    if keep_audio_indices:
        cmd.extend(["-c:a", "copy", "-disposition:a:0", "default"])

    if valid_subs:
        cmd.extend(["-c:s", "mov_text" if ext == "MP4" else "copy"])

    if ext == "MKV":
        cmd.extend(["-map_chapters", "0", "-map_metadata", "0"])
    elif ext == "MP4":
        cmd.extend(["-movflags", "+faststart"])

    cmd.extend(["-threads", "0", output_filepath])
    return cmd
