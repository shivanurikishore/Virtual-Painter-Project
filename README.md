# Virtual Painter Project 🎨

## Project Overview
Virtual Painter is a real-time hand gesture-based drawing application developed using Python, OpenCV, and MediaPipe.

It allows users to draw on a virtual canvas using their index finger in front of a webcam, without using a mouse or touchscreen.

## Features
- Real-time hand detection and tracking.
- Draw using index finger gestures.
- Natural webcam hand appearance without visible tracking landmarks.
- Yellow pointer for index finger tracking.
- Multiple drawing colours (Red, Green, Blue, Yellow, White).
- Thick and solid brush strokes.
- Eraser functionality.
- Clear canvas option.
- Save drawings as PNG images.

## Technologies Used
- Python
- OpenCV
- MediaPipe
- NumPy

## Project Structure

```text
VirtualPainterProject/
│
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
└── output/
```

## Installation

1. Clone this repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

2. Navigate to the project folder:

```bash
cd VirtualPainterProject
```

3. Create a virtual environment:

```bash
python -m venv .venv
```

4. Activate the virtual environment:

Windows:

```bash
.venv\Scripts\activate
```

5. Install the required libraries:

```bash
python -m pip install -r requirements.txt
```

## How to Run

Run the following command:

```bash
python main.py
```

Make sure your webcam is connected and accessible.

## Hand Gestures and Controls

| Gesture / Key | Action |
|---|---|
| Index finger up | Draw |
| Index + Middle finger up | Select colour |
| C | Clear canvas |
| S | Save drawing |
| Q | Quit application |

## Future Improvements
- Add more drawing colours.
- Add different brush sizes.
- Improve hand gesture recognition.
- Add additional drawing tools.
- Develop a more interactive user interface.

## Author
**Shivanuri Kishore**

GitHub: https://github.com/YOUR-USERNAME

---

⭐ If you find this project interesting, feel free to explore the repository!