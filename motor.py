'''

DISCLAIMER, MOST OF THE CODE ON RPI 5 FOR SERVO CONTROL IS LOST
THE FOLLOWING CODE IS ONLY THE CODE I NEEDED AT THE BEGINNING OF THE BUILD
THE ACTUAL CODE WOULD USE A LIBRARY TO INITIALIZE THE PCA9685,
USE HTTP REQUEST TO GET THE ANGLES AND MOVE SERVOS ACCORDINGLY

'''



import cv2
from picamera2 import Picamera2
import mediapipe as mp
from angle import calculate_xy_angle
import RPi.GPIO as GPIO
import time

#servo
GPIO.setmode(GPIO.BCM)
servo_pin = 18
GPIO.setup(servo_pin, GPIO.OUT)
pwm = GPIO.PWM(servo_pin, 50)
pwm.start(0)
def move_servo(angle):
    duty = (angle/27)+2 #bc mitzue servo goes to 270 (180 + 90)
    pwm.ChangeDutyCycle(duty)
    time.sleep(0.3)
    pwm.ChangeDutyCycle(0)
    time.sleep(0.7)

move_servo(0)
time.sleep(2)
# Initialize the Picamera2 object
picam2 = Picamera2()

# Configure the camera for still capture
config = picam2.create_still_configuration()
picam2.configure(config)

# Start the camera
picam2.start()
mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
    while True:
        # Capture an image as an array
        image = picam2.capture_array()
        
        
        # Recolor image to RGB
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False

        results = pose.process(image)
    
        # image.flags.writeable = True
        # image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        

        
        
        # Render detections
        # mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS,
        #                         mp_drawing.DrawingSpec(color=(245,117,66), thickness=2, circle_radius=2), 
        #                         mp_drawing.DrawingSpec(color=(245,66,230), thickness=2, circle_radius=2) 
        #                          )               
        
        text = ""
        try:
            landmarks = results.pose_landmarks.landmark
            # lshoulder = [landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x, landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]
            
            rshoulder = [landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y]
            relbow = [landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value].y]
            rwrist = [landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].x, landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].y]

            text = int(calculate_xy_angle(rshoulder, relbow, rwrist))
            # print(text)
            move_servo(text)
            
        except:
            pass
        # image = cv2.flip(image, 1)
        # cv2.putText(image, str(text), 
        #                 (300, 300), cv2.FONT_HERSHEY_COMPLEX, 5, (186, 85, 211), cv2.LINE_AA)
        # cv2.imshow('Mediapipe Feed', image)
        # # cv2.resizeWindow('Mediapipe Feed', 200, 200)

        # Wait for a key press and close the windows
        if cv2.waitKey(10) & 0xFF == ord('q'):
            break

# Stop the camera
picam2.stop()
cv2.waitKey(0)
cv2.destroyAllWindows()

pwm.stop()
GPIO.setup(servo_pin, GPIO.IN)
GPIO.cleanup()