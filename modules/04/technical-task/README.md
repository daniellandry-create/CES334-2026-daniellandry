# Module 4 Technical Task

Completed in Lab 7, this directory contains the code and circuit schematic for my build operating the 28BYJ-48 Step Motor (using the ULN2003 Driver board), and the MG90S Micro Servo Motor.

The build rotates the stepper motor continuously, with the servo motor rotating 10 degrees upon each full rotation of the stepper motor. When the servo motor reaches 180 degrees (as it is not continuous), it returns to 0 degrees.

A video demo of this build can be found [here](https://youtu.be/LA4RCCqVClI).

## Source Code

The code uses the `ESP32Servo` and `Stepper` Arduino libraries in order to operate the stepper and servo motors.

The source code is in the `stepper_servo` subdirectory of this repository.

Check out the [source code here](./stepper_servo/stepper_servo.ino).

## Circuit Schematic

The circuit schematic for this build can be found in [circuit_schematic.png](./circuit_schematic.png).