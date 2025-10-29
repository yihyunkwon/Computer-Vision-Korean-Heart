import cv2
import mediapipe as mp
from PIL import Image
import subprocess
import math
import spotipy
from spotipy.oauth2 import SpotifyOAuth

cap = cv2.VideoCapture(0)

image = Image.open("your_file_directory_to_the_image")
img = image.resize((850, 425))  # Dimensions of your choice

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=2)
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles

sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
    client_id="your_client_id",
    client_secret="your_client_secret",
    redirect_uri="your_redirect",
    scope="user-read-playback-state,user-modify-playback-state"
))

track_uri = "spotify:track:3zhbXKFjUDw40pTYyCgt1Y"

applescript = 'tell application "System Events" to set visible of process "Spotify" to false'


def close_all():
    subprocess.Popen(["osascript", "-e", applescript])
    sp.pause_playback()
    subprocess.Popen(["osascript", "-e", 'quit app "Preview"'])


heart_active = False

while cap.isOpened():
    success, image = cap.read()
    if not success:
        print("Smth wrong with camera")
        continue
    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    heart_detected = False

    if results.multi_hand_landmarks:

        for hand_landmarks in results.multi_hand_landmarks:
            thumb_tip = hand_landmarks.landmark[4]

            index_tip = hand_landmarks.landmark[8]
            index_pip = hand_landmarks.landmark[6]

        distance = math.sqrt(
            (thumb_tip.x - index_tip.x) ** 2 +
            (thumb_tip.y - index_tip.y) ** 2 +
            (thumb_tip.z - index_tip.z) ** 2
        )

        hand_upright = index_tip.y < index_pip.y

        if distance < 0.08 and hand_upright:
            heart_detected = True

    if heart_detected and not heart_active:  # when the heart is present in the frame
        sp.start_playback(uris=[track_uri])
        img.show()
        subprocess.Popen(["open", "-a", "Spotify"])
        heart_active = True

    elif not heart_detected and heart_active:  # when it isn't
        close_all()
        heart_active = False

    cv2.imshow('MediaPipe Hands', cv2.flip(image, 1))
    if cv2.waitKey(5) & 0xFF == 27:
        break
cap.release()
