import threading
import cv2
import mediapipe as mp
import numpy as np
import math
from flask import Flask, jsonify

mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

app = Flask(__name__)
@app.route('/retrieve', methods=['GET'])
def get_pose_data():
    with pose_data.lock:
        return jsonify({'angle0': pose_data.angle0, 'angle1': pose_data.angle1})
    
def flask_thread():
    app.run(host='0.0.0.0', port=5000, debug=False)

def calculate_xy_angle(point1, point2, point3):
    vector1 = [point1[0] - point2[0], point1[1] - point2[1]]
    vector2 = [point3[0] - point2[0], point3[1] - point2[1]]
    dot_product = vector1[0] * vector2[0] + vector1[1] * vector2[1]
    magnitude1 = math.sqrt(vector1[0] ** 2 + vector1[1] ** 2)
    magnitude2 = math.sqrt(vector2[0] ** 2 + vector2[1] ** 2)
    if magnitude1 == 0 or magnitude2 == 0:
        return 0
    angle_rad = math.acos(dot_product / (magnitude1 * magnitude2))
    return math.degrees(angle_rad)


# Shared data structure
class PoseData:
    def __init__(self):
        self.lock = threading.Lock()
        self.frame = None
        self.angle0 = 0
        self.angle1 = 0
        self.running = True


def mediapipe_thread(pose_data):
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Camera could not be opened")
        return
    else:
        # Get the width and height of the video frames
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    def landmark_xy(landmark):
        unscaled_x, unscaled_y = landmark.x, landmark.y
        x, y = unscaled_x*width, (1-unscaled_y)*height #flip y so that it goes up
        return x, y
    with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
        while pose_data.running:
            ret, frame = cap.read()
            if not ret:
                print("Error: Failed to read frame")
                break

            image = frame
            
            # Recolor image to RGB
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            image.flags.writeable = False
        
            # Make detection
            results = pose.process(image)
        
            # Recolor back to BGR
            image.flags.writeable = True
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
            angle = 0
            
            # Render detections
            mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS,
                                    mp_drawing.DrawingSpec(color=(245,117,66), thickness=2, circle_radius=2), 
                                    mp_drawing.DrawingSpec(color=(245,66,230), thickness=2, circle_radius=2) 
                                    )   
            if results.pose_landmarks:
                landmarks = results.pose_landmarks.landmark
                lshoulder = landmark_xy(landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value])
                rshoulder = landmark_xy(landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value])
                relbow = landmark_xy(landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value])
                rwrist = landmark_xy(landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value])
                
                angle0 = (int(calculate_xy_angle(lshoulder, rshoulder, relbow))) - 90
                angle1 = 180 - (int(calculate_xy_angle(rshoulder, relbow, rwrist)))

                # Update shared data
                with pose_data.lock:
                    pose_data.frame = image
                    pose_data.angle0 = angle0
                    pose_data.angle1 = angle1

    cap.release()


if __name__ == '__main__':
    pose_data = PoseData()
    thread = threading.Thread(target=mediapipe_thread, args=(pose_data,), daemon=True)
    thread.start()


    while True:
        with pose_data.lock:
            if pose_data.frame is not None:
                annotated_frame = pose_data.frame.copy()
                annotated_frame = cv2.flip(annotated_frame, 1)
                cv2.putText(annotated_frame, f'Angle0: {pose_data.angle0}', (50, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

                cv2.putText(annotated_frame, f'Angle1: {pose_data.angle1}', (50, 100),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                cv2.imshow('Mediapipe Feed', annotated_frame)

        if cv2.waitKey(10) & 0xFF == ord('q'):
            pose_data.running = False
            break

    thread.join()
    cv2.destroyAllWindows()
