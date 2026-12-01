# Fake Face Detection and Person Identification

*B.E. group project.*

A Python desktop app with two tools:

1. **Real vs. fake face detection:** upload a face photo and a CNN (a type of neural network for images) predicts whether it is a real photo or an edited/fake one.
2. **Person identification:** register people, capture their faces from the webcam, train a face recogniser, and then identify who is in front of the camera.

Built with Tkinter (the windows and buttons), TensorFlow/Keras (the CNN), OpenCV (face detection and recognition) and SQLite (user records).

---

## How it works

### Real vs. fake faces (`CNNModel.py`, `GUI_Master_old.py`)
- Images are resized to 64×64 pixels.
- A small CNN (three convolution + pooling layers, then a dense layer with dropout) outputs two classes: **real** or **fake**.
- The trained model is saved as `face_model.h5`. Training accuracy/loss curves are in `accuracy.png` and `loss.png`.

### Person identification (`GUI_master.py`)
- **Create Face Data:** finds the face in each webcam frame with OpenCV's Haar cascade (`haarcascade_frontalface_default.xml`) and saves face crops to `facesData/`.
- **Train Face Data:** trains an LBPH face recogniser (a classic, non-deep-learning method that compares local texture patterns) and saves it as `trainingdata.yml`.
- **Person Identification:** recognises faces live from the webcam and shows the matching person's record from `face.db`.

---

## Screens and files

| File | What it is |
|---|---|
| `GUI_main.py` | Start screen: Login / Register |
| `login.py`, `registration.py` | App login and sign-up (stored in `evaluation.db`) |
| `Home.py` | Main menu: **Image Forgery** or **Identify Person** |
| `GUI_Master_old.py` | Real vs. fake face detection screen |
| `gui_mainp.py`, `regp.py`, `logp.py` | Register / log in people for identification (`face.db`) |
| `GUI_master.py` | Create face data, train, identify, view records |
| `display.py` | Shows all registered records |
| `CNNModel.py`, `model_CNN.py` | Builds and trains the real/fake CNN |
| `NEW_MAIL.py` | Emails a report (sender's Gmail and app password are typed into the window) |
| `setup_databases.py` | Creates the empty databases on first run |

---

## Running it

Requires **Python 3.11** and a webcam (for person identification).

```bash
pip install -r requirements.txt
python setup_databases.py
python GUI_main.py
```

### Retraining the real/fake model (optional)
`face_model.h5` is already included. To retrain, download the **Real and Fake Face Detection** dataset (available on Kaggle) and arrange it as:

```
training_set/1/   real faces      training_set/2/   fake faces
test_set/1/       real faces      test_set/2/       fake faces
```

Then run `python CNNModel.py`.

---

## Not included in this repository

For privacy, these stay on the original machine and are created when you use the app:

- `facesData/`: webcam photos of registered people
- `trainingdata*.yml`: face-recognition models trained on those photos
- `*.db`: user records (names, phone numbers, passwords)

The training dataset is also not included; see above.
