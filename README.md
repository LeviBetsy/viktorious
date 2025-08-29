# Viktorious Robot Hand
## Introduction
Viktorious is my two-month embedded system project. It is a robot arm that mimics human arm movement. The system comprises my laptop which runs the pose detection neural network, a [Raspberry Pi 5](https://www.raspberrypi.com/products/raspberry-pi-5/) to control servos for the robot arm, electrical components like the [PCA9685](https://www.nxp.com/products/power-drivers/lighting-driver-and-controller-ics/led-drivers/16-channel-12-bit-pwm-fm-plus-ic-bus-led-driver:PCA9685) and the robot arm which I built using pvc pipes or 3d prints.

![Video of viktor hand](./documents/arm.gif)

## Technology

* Viktorious detects the angle between hand joints using [mediapipe's pose solutions](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker).

* It uses the raspberry pi 5 and its GPIO pins to control the servos

* The PCA9685 to send PWM signals and ensure the motor runs smoothly.

* Lastly, we use a Flask server to communicate between the camera on my laptop to the Raspberry pi 5.

## Future work

I plan to continue working on viktorious when I am free. I have built a hand for it too.

![Photo of claw robot hand with 3 claws](./documents/claw.jpg)

Future plan is to make wearable sensors that will calibrate the arm's angles, that way I can move around without having to stand in front of the camera for detection.





