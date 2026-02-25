import os
from flask import Flask, render_template, request, send_file
import yt_dlp
from moviepy.editor import VideoFileClip

app = Flask(__name__)

# ডিরেক্টরি তৈরি
DOWNLOAD_FOLDER = 'downloads'
if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/process', methods=['POST'])
def process():
    url = request.form.get('url')
    
    # ফাইলের নাম ঠিক করা
    video_path = os.path.join(DOWNLOAD_FOLDER, 'input_video.mp4')
    output_path = os.path.join(DOWNLOAD_FOLDER, 'viral_short.mp4')

    # ১. ইউটিউব ভিডিও ডাউনলোড করা
    ydl_opts = {
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'outtmpl': video_path,
        'noplaylist': True,
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    # ২. ভিডিও এডিটিং (৯:১৬ শর্টস ফরম্যাট)
    clip = VideoFileClip(video_path)
    
    # ভিডিওর ১০ সেকেন্ড থেকে ৩০ সেকেন্ড পর্যন্ত (২০ সেকেন্ডের শর্টস)
    start_point = 10
    end_point = min(30, clip.duration)
    
    short_clip = clip.subclip(start_point, end_point)
    
    # মোবাইল স্ক্রিন সাইজ (১০৮০x১৯২০) করা
    w, h = short_clip.size
    target_ratio = 1080 / 1920
    target_w = h * target_ratio
    
    final_clip = short_clip.crop(x_center=w/2, width=target_w).resize(height=1920)
    
    # সেভ করা
    final_clip.write_videofile(output_path, codec="libx264", audio_codec="aac")
    
    clip.close()
    final_clip.close()

    # ৩. সরাসরি ভিডিও ফাইলটি ডাউনলোড করতে পাঠানো
    return send_file(output_path, as_attachment=True)

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
