import os
from flask import Flask, render_template, request, send_file
import yt_dlp
from moviepy.editor import VideoFileClip

app = Flask(__name__)

# ভিডিও রাখার জায়গা
DOWNLOAD_FOLDER = 'downloads'
if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/process', methods=['POST'])
def process():
    url = request.form.get('url')
    if not url:
        return "দয়া করে একটি ইউটিউব লিঙ্ক দিন।"

    try:
        video_path = os.path.join(DOWNLOAD_FOLDER, 'input_video.mp4')
        output_path = os.path.join(DOWNLOAD_FOLDER, 'viral_short.mp4')
        
        # ১. ডাউনলোড ইঞ্জিন
        ydl_opts = {
            'format': 'best',
            'outtmpl': video_path,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        # ২. এডিটিং ইঞ্জিন (শর্টস ফরম্যাট)
        with VideoFileClip(video_path) as video:
            # ভিডিওর মাঝখান থেকে ৩০ সেকেন্ড কাটা হবে
            start_time = 10
            end_time = min(40, video.duration)
            short = video.subclip(start_time, end_time)
            
            # মোবাইল ফরম্যাট (৯:১৬)
            final = short.resize(height=1920).crop(x_center=video.w/2, width=1080)
            final.write_videofile(output_path, codec="libx264", audio_codec="aac")

        return send_file(output_path, as_attachment=True)
    except Exception as e:
        return f"ভুল হয়েছে: {str(e)}"

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
