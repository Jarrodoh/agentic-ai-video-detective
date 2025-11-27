
import cv2, os

def extract_frames(video_path, output_dir, fps_sample=1):
    os.makedirs(output_dir, exist_ok=True)
    vid = cv2.VideoCapture(video_path)
    fps = vid.get(cv2.CAP_PROP_FPS)
    interval = int(fps // fps_sample) if fps > 0 else 1
    frames = []
    success, img = vid.read()
    count = 0
    idx = 0
    while success:
        if count % interval == 0:
            frame_path = os.path.join(output_dir, f"frame_{idx:03d}.jpg")
            cv2.imwrite(frame_path, img)
            ts = count / fps if fps > 0 else 0
            frames.append((frame_path, ts))
            idx += 1
        success, img = vid.read()
        count += 1
    vid.release()
    return frames
