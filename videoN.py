'''
pkg update
pkg install ffmpeg
'''


import subprocess
import os
import sys

def repeat_video(input_file, n, output_file=None):
    if not os.path.isfile(input_file):
        print(f"Error: File nahi mili: {input_file}")
        return

    if n < 1:
        print("Error: n kam se kam 1 hona chahiye.")
        return

    if output_file is None:
        name, ext = os.path.splitext(input_file)
        output_file = f"{name}_x{n}{ext}"

    print(f"Input  : {input_file}")
    print(f"Repeat : {n} times")
    print(f"Output : {output_file}")
    print("\nProcessing...")

    # FFmpeg concat filter
    cmd = [
        "ffmpeg",
        "-y",
        "-i", input_file,
        "-filter_complex",
        f"[0:v]split={n}" + "".join(f"[v{i}]" for i in range(n)) + ";" +
        "".join(f"[v{i}][0:a]" if False else "" for i in range(n)) +
        "".join(f"[v{i}]" for i in range(n)) +
        f"concat=n={n}:v=1:a=0[outv]",
        "-map", "[outv]",
        "-an",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "18",
        output_file
    ]

    # Better method: use FFmpeg concat demuxer
    list_file = "concat_list.txt"

    try:
        with open(list_file, "w") as f:
            for _ in range(n):
                absolute_path = os.path.abspath(input_file)
                f.write(f"file '{absolute_path}'\n")

        cmd = [
            "ffmpeg",
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", list_file,
            "-c", "copy",
            output_file
        ]

        subprocess.run(cmd, check=True)

        print("\nDone!")
        print(f"Output: {output_file}")

    except subprocess.CalledProcessError:
        print("\nFFmpeg error.")
        print("Video ko re-encode karke try kar raha hoon...")

        cmd = [
            "ffmpeg",
            "-y",
            "-stream_loop", str(n - 1),
            "-i", input_file,
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "18",
            "-c:a", "aac",
            output_file
        ]

        subprocess.run(cmd, check=True)

        print("\nDone!")
        print(f"Output: {output_file}")

    finally:
        if os.path.exists(list_file):
            os.remove(list_file)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage:")
        print("python repeat_video.py <video> <n>")
        print("\nExample:")
        print("python repeat_video.py video.mp4 20")
        sys.exit(1)

    input_video = sys.argv[1]
    n = int(sys.argv[2])

    repeat_video(input_video, n)
