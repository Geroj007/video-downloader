from flask import Flask, render_template, request, send_file
import yt_dlp
import os
import uuid

app = Flask(__name__)
DOWNLOAD_FOLDER = "downloads"

if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        url = request.form.get("url")
        quality = request.form.get("quality")
        audio_only = request.form.get("audio_only") == "on"
        audio_format = request.form.get("audio_format", "mp3")

        if not url:
            return render_template("index.html", error="Введіть URL відео!")

        filename = f"{uuid.uuid4()}"
        filepath = os.path.join(DOWNLOAD_FOLDER, filename)

        ydl_opts = {
            'outtmpl': filepath + ".%(ext)s",
            'noplaylist': True
        }

        if audio_only:
            ydl_opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': audio_format,
                    'preferredquality': '192',
                }],
            })
        else:
            if quality == "1080p":
                ydl_opts['format'] = 'bestvideo[height<=1080]+bestaudio/best'
            elif quality == "720p":
                ydl_opts['format'] = 'bestvideo[height<=720]+bestaudio/best'
            elif quality == "480p":
                ydl_opts['format'] = 'bestvideo[height<=480]+bestaudio/best'
            else:
                ydl_opts['format'] = 'bestvideo+bestaudio/best'

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                downloaded_file = ydl.prepare_filename(info)
                return send_file(downloaded_file, as_attachment=True)
        except Exception as e:
            return render_template("index.html", error=f"Помилка: {e}")

    return render_template("index.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
