
# Golf Ball Trajectory and Speed Analysis

Projet developed as part of the third-year Electrical Engineering course *ELE3000 - Projet Personnel en génie électrique* at Polytechnique Montréal

## Description

This project aims to use a high-speed video to detect a golf ball and calculate its 2D trajectory and speed.

Video processing is done in Python using OpenCV

Curently, it is created to detect an orange golf ball of mass 0.003 kg.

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

 
## Status
[04/12/2026] : Almost done, testing and minor improvements

Current work: GUI, trajectory calculation improvement

## Author
Olivia Bérubé

Electrical Engineering Student

Polytechnique Montréal
