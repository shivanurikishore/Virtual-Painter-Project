
import cv2
import mediapipe as mp
import numpy as np
import os

# ================= INITIALIZATION =================

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Camera not opening!")
    exit()

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

canvas = None

prev_x, prev_y = 0, 0

# ================= COLORS =================

colors = [
    (0, 0, 255),       # Red
    (0, 255, 0),       # Green
    (255, 0, 0),       # Blue
    (0, 255, 255),     # Yellow
    (255, 255, 255)    # White
]

color_names = ["RED", "GREEN", "BLUE", "YELLOW", "WHITE"]

color_index = 0

# Brush settings
brush_thickness = 12
eraser_thickness = 90

eraser_mode = False

os.makedirs("output", exist_ok=True)

print("Virtual Painter Started!")

# ================= CAMERA CLARITY =================

clahe = cv2.createCLAHE(
    clipLimit=2.0,
    tileGridSize=(8, 8)
)

# ================= MAIN LOOP =================

while True:

    success, frame = cap.read()

    if not success:
        print("Cannot read camera")
        break

    frame = cv2.flip(frame, 1)

    height, width, _ = frame.shape

    if canvas is None:
        canvas = np.zeros(
            (height, width, 3),
            dtype=np.uint8
        )

    # Improve camera brightness and contrast
    lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)

    l_channel, a_channel, b_channel = cv2.split(lab)

    l_channel = clahe.apply(l_channel)

    enhanced_lab = cv2.merge(
        (l_channel, a_channel, b_channel)
    )

    frame = cv2.cvtColor(
        enhanced_lab,
        cv2.COLOR_LAB2BGR
    )

    # Convert camera frame to RGB for MediaPipe
    rgb_frame = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2RGB
    )

    results = hands.process(rgb_frame)

    # ================= TOOLBAR =================

    cv2.rectangle(
        frame,
        (0, 0),
        (width, 110),
        (235, 235, 235),
        -1
    )

    for i, color in enumerate(colors):

        x1 = 15 + i * 105
        x2 = x1 + 75

        cv2.rectangle(
            frame,
            (x1, 12),
            (x2, 65),
            color,
            -1
        )

        if i == color_index and not eraser_mode:

            cv2.rectangle(
                frame,
                (x1 - 4, 8),
                (x2 + 4, 69),
                (0, 0, 0),
                3
            )

        cv2.putText(
            frame,
            color_names[i],
            (x1, 95),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.4,
            (0, 0, 0),
            1,
            cv2.LINE_AA
        )

    # ================= ERASER BUTTON =================

    eraser_x1 = 550
    eraser_x2 = min(width - 10, 680)

    cv2.rectangle(
        frame,
        (eraser_x1, 12),
        (eraser_x2, 65),
        (170, 170, 170),
        -1
    )

    cv2.putText(
        frame,
        "ERASER",
        (eraser_x1 + 10, 45),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0, 0, 0),
        2,
        cv2.LINE_AA
    )

    cursor_position = None
    drawing_active = False

    # ================= HAND DETECTION =================

    if results.multi_hand_landmarks:

        for hand_landmarks in results.multi_hand_landmarks:

            # ================= CONNECT ALL 21 LANDMARKS =================

            mp_drawing.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS,

                landmark_drawing_spec=mp_drawing.DrawingSpec(
                    color=(0, 255, 0),
                    thickness=3,
                    circle_radius=5
                ),

                connection_drawing_spec=mp_drawing.DrawingSpec(
                    color=(255, 0, 255),
                    thickness=4
                )
            )

            landmark = hand_landmarks.landmark

            # Index finger landmarks
            index_tip = landmark[8]
            index_pip = landmark[6]

            # Middle finger landmarks
            middle_tip = landmark[12]
            middle_pip = landmark[10]

            x = int(index_tip.x * width)
            y = int(index_tip.y * height)

            cursor_position = (x, y)

            index_up = index_tip.y < index_pip.y
            middle_up = middle_tip.y < middle_pip.y

            # ================= COLOR SELECTION =================

            if index_up and middle_up:

                prev_x, prev_y = 0, 0

                if y < 110:

                    eraser_mode = False

                    for i in range(len(colors)):

                        x1 = 15 + i * 105
                        x2 = x1 + 75

                        if x1 <= x <= x2:
                            color_index = i

                    if eraser_x1 <= x <= eraser_x2:
                        eraser_mode = True

            # ================= DRAWING =================

            elif index_up and not middle_up:

                if y > 110:

                    drawing_active = True

                    if prev_x == 0 and prev_y == 0:
                        prev_x, prev_y = x, y

                    if eraser_mode:

                        current_color = (0, 0, 0)
                        thickness = eraser_thickness

                    else:

                        current_color = colors[color_index]
                        thickness = brush_thickness

                    # Thick, solid drawing line
                    cv2.line(
                        canvas,
                        (prev_x, prev_y),
                        (x, y),
                        current_color,
                        thickness,
                        cv2.LINE_AA
                    )

                    # Smooth round brush tip
                    cv2.circle(
                        canvas,
                        (x, y),
                        thickness // 2,
                        current_color,
                        -1,
                        cv2.LINE_AA
                    )

                    prev_x, prev_y = x, y

            else:

                prev_x, prev_y = 0, 0

    else:

        prev_x, prev_y = 0, 0

    # ================= SOLID CANVAS OVERLAY =================

    mask = np.any(
        canvas != 0,
        axis=2
    ).astype(np.uint8) * 255

    inverse_mask = cv2.bitwise_not(mask)

    camera_background = cv2.bitwise_and(
        frame,
        frame,
        mask=inverse_mask
    )

    drawing_foreground = cv2.bitwise_and(
        canvas,
        canvas,
        mask=mask
    )

    # Combine without transparency
    final_frame = cv2.add(
        camera_background,
        drawing_foreground
    )

    # ================= YELLOW INDEX POINTER =================

    if cursor_position is not None and drawing_active:

        cx, cy = cursor_position

        # Black outer border
        cv2.circle(
            final_frame,
            (cx, cy),
            15,
            (0, 0, 0),
            -1,
            cv2.LINE_AA
        )

        # Bright yellow centre
        cv2.circle(
            final_frame,
            (cx, cy),
            11,
            (0, 255, 255),
            -1,
            cv2.LINE_AA
        )

    # ================= STATUS DISPLAY =================

    mode = "ERASER MODE" if eraser_mode else "DRAWING MODE"

    cv2.putText(
        final_frame,
        mode,
        (20, height - 100),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 255),
        2,
        cv2.LINE_AA
    )

    cv2.putText(
        final_frame,
        "INDEX FINGER: DRAW",
        (20, height - 65),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0, 255, 0),
        2,
        cv2.LINE_AA
    )

    cv2.putText(
        final_frame,
        "TWO FINGERS: SELECT",
        (20, height - 35),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 255),
        2,
        cv2.LINE_AA
    )

    cv2.putText(
        final_frame,
        "C: CLEAR | S: SAVE | Q: QUIT",
        (20, height - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (0, 255, 255),
        1,
        cv2.LINE_AA
    )

    # ================= DISPLAY =================

    cv2.imshow(
        "Virtual Painter - Professional Edition",
        final_frame
    )

    # ================= KEYBOARD CONTROLS =================

    key = cv2.waitKey(1) & 0xFF

    if key == ord('c'):

        canvas = np.zeros(
            (height, width, 3),
            dtype=np.uint8
        )

        prev_x, prev_y = 0, 0

        print("Canvas cleared!")

    elif key == ord('s'):

        cv2.imwrite(
            "output/my_drawing.png",
            canvas
        )

        print("Drawing saved successfully!")

    elif key == ord('q'):

        break

# ================= RELEASE RESOURCES =================

cap.release()

hands.close()

cv2.destroyAllWindows()

print("Virtual Painter Closed!")
