
# Golf Ball Trajectory and Speed Analysis

Projet developed as part of the third-year Electrical Engineering course *ELE3000 - Projet Personnel en génie électrique* at Polytechnique Montréal

## Description

This project aims to use a high-speed video to detect a golf ball and calculate its 2D trajectory, speed, distance in yards and launch angle.

Video processing is done in Python using OpenCV

Curently, it is created to detect a pink golf ball of mass 0.046 kg, diameter 42.54 mm. These settings can be changed in detection.py.

## Features 

- [x] Video import
- [x] Golf ball detection
- [x] Trajectory estimation
- [x] Speed estimation
- [x] GUI for results

## Video requirements 

- Minimum frame rate: 240 fps 
- Minimum resolution: 720 p
- Fixed camera, at ball height and perpendicular to the motion

## Limitations
- Trajectory modeling is not accurate because some effects (such as Magnus force) are neglected due to lack of data, like spin and 3D behavior. It could be an interesting improvement in the future.

## Technologies
- Python
- OpenCV
- NumPy

## Requirements
- Clone the repository:

```bash 
git clone https://github.com/oliviaberube/golf-ball-trajectory.git
```

- Install dependencies:

```bash 
pip install opencv-python numpy matplotlib customtkinter
```

## Usage

Run the main program:

```bash
python ProjetGolf.py
```

## Test videos
[Download sample videos from Google Drive](https://drive.google.com/drive/folders/1pk7XCvGolBSj0DJmeL9rnXAWrihU92Y2?usp=sharing)

They are sorted by golf club (driver, iron 7 or sand wedge). A separate folder contains videos that the application should reject.
 
## Status
[07/12/2026] : Complete

## Author
Olivia Bérubé

Electrical Engineering Student

Polytechnique Montréal
