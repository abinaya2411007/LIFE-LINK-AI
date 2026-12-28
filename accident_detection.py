
import cv2
import os


def analyze_video(video_path):

    if not os.path.exists(video_path):
        return {"error": "Video file not found"}

    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        return {"error": "Unable to open video"}

    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    previous_frame = None
    motion_scores = []
    processed_frames = 0

    while True:

        success, frame = cap.read()

        if not success:
            break

        processed_frames += 1

        gray = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2GRAY
        )

        gray = cv2.resize(gray, (320, 240))

        if previous_frame is not None:

            difference = cv2.absdiff(
                previous_frame,
                gray
            )

            motion_score = float(difference.mean())

            motion_scores.append(motion_score)

        previous_frame = gray

    cap.release()

    duration = (
        total_frames / fps
        if fps and fps > 0
        else 0
    )

    average_motion = (
        sum(motion_scores) / len(motion_scores)
        if motion_scores
        else 0
    )

    peak_motion = (
        max(motion_scores)
        if motion_scores
        else 0
    )

    return {
        "frames_processed": processed_frames,
        "duration_seconds": round(duration, 2),
        "average_motion": round(average_motion, 2),
        "peak_motion": round(peak_motion, 2),
        "review_status": "Operator review required"
    }
