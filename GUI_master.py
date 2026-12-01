import tkinter as tk
import sys
from tkinter import ttk, LEFT, END
from tkinter import messagebox as ms
import time
import numpy as np
import cv2
import os
import re
from PIL import Image , ImageTk     
from PIL import Image # For face recognition we will the the LBPH Face Recognizer 

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FACE_DB_PATH = os.path.join(BASE_DIR, 'face.db')
FACE_IMAGE_PATH = os.path.join(BASE_DIR, 'face.jpg')
FACE_DATA_DIR = os.path.join(BASE_DIR, 'facesData')
CASCADE_PATH = os.path.join(BASE_DIR, 'haarcascade_frontalface_default.xml')
TRAINING_DATA_PATH = os.path.join(BASE_DIR, 'trainingdata.yml')

##############################################+=============================================================

root = tk.Tk()
root.configure(background="seashell2")
#root.geometry("1300x700")
import sqlite3
my_conn = sqlite3.connect(FACE_DB_PATH)

w, h = root.winfo_screenwidth(), root.winfo_screenheight()
root.geometry("%dx%d+0+0" % (w, h))
root.title("Person Identification Using Face Detection & Machine Learning")


#++++++++++++++++++++++++++++++++++++++++++++
#####For background Image
image2 =Image.open(FACE_IMAGE_PATH)
image2 =image2.resize((w,h), Image.Resampling.LANCZOS)

background_image=ImageTk.PhotoImage(image2)

background_label = tk.Label(root, image=background_image)

background_label.image = background_image

background_label.place(x=0, y=0) #, relwidth=1, relheight=1)


lbl = tk.Label(root, text="Person Identification Using Face Detection", font=('times', 40,' bold '), height=1, width=30,bg="Black",fg="indian red")
lbl.place(x=330, y=5)

frame_alpr = tk.LabelFrame(root, text=" --Process-- ", width=280, height=600, bd=5, font=('times', 15, ' bold '),bg="seashell4")
frame_alpr.grid(row=0, column=0, sticky='nw')
frame_alpr.place(x=5, y=50)

frame_display = tk.LabelFrame(root, text=" --Display-- ", width=900, height=250, bd=5, font=('times', 14, ' bold '),bg="lightblue4")
frame_display.grid(row=0, column=0, sticky='nw')
frame_display.place(x=330, y=100)
################################$%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%% 

TABLE_HEADERS = ["ID", "Name", "Last Name", "Address", "Status", "Mobile No", "Password"]


def get_status_color(status_text):
    status = (status_text or "").strip().lower()
    if "criminal" in status:
        return (0, 0, 255)
    if "missing" in status:
        return (0, 255, 255)
    if "normal" in status:
        return (0, 255, 0)
    return (255, 255, 255)


def render_records(records):
    for widget in frame_display.winfo_children():
        widget.destroy()

    for column_index, header in enumerate(TABLE_HEADERS):
        header_entry = tk.Entry(frame_display, width=14, fg='black', justify='center')
        header_entry.grid(row=0, column=column_index)
        header_entry.insert(END, header)

    for row_index, record in enumerate(records, start=1):
        for column_index, value in enumerate(record):
            value_entry = tk.Entry(frame_display, width=14, fg='blue', justify='center')
            value_entry.grid(row=row_index, column=column_index)
            value_entry.insert(END, str(value))


def get_user_label(record):
    first_name = str(record[1]).strip() if len(record) > 1 else "Unknown"
    last_name = str(record[2]).strip() if len(record) > 2 else ""
    full_name = f"{first_name} {last_name}".strip()
    status = str(record[4]).strip() if len(record) > 4 else "Unknown Status"
    return full_name or "Unknown", status


def Create_database():
    face_cascade = cv2.CascadeClassifier(CASCADE_PATH)
    if face_cascade.empty():
        ms.showerror("Missing File", "Could not load haarcascade_frontalface_default.xml")
        return

#    id = input('enter user id')
    id = entry2.get().strip()
    if not id.isdigit():
        ms.showerror("Invalid ID", "Enter a numeric user ID before creating the database.")
        return

    os.makedirs(FACE_DATA_DIR, exist_ok=True)

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        ms.showerror("Camera Error", "Unable to access the camera.")
        return
    
    sampleN=0;
    
    while 1:
    
        ret, img = cap.read()
        if not ret:
            ms.showerror("Camera Error", "Failed to read from camera.")
            break
    
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
    
        for (x,y,w,h) in faces:
    
            sampleN=sampleN+1;
    
            cv2.imwrite(os.path.join(FACE_DATA_DIR, "User."+str(id)+ "." +str(sampleN)+ ".jpg"), gray[y:y+h, x:x+w])
    
            cv2.rectangle(img,(x,y),(x+w,y+h),(255,0,0),2)
    
            cv2.waitKey(100)
    
        cv2.imshow('img',img)
    
        cv2.waitKey(1)
    
        if sampleN > 40:
    
            break
    
    cap.release()
    entry2.delete(0,'end')
    cv2.destroyAllWindows()
    if sampleN > 0:
        ms.showinfo("Success", f"Captured {sampleN} face images for user ID {id}.")
    else:
        ms.showwarning("No Faces Found", "No faces were detected. Try again with better lighting.")



def Train_database():
    try:
        if not hasattr(cv2, 'face') or not hasattr(cv2.face, 'LBPHFaceRecognizer_create'):
            raise RuntimeError("OpenCV face module is not available. Install opencv-contrib-python.")

        recognizer = cv2.face.LBPHFaceRecognizer_create()
        path = FACE_DATA_DIR
        if not os.path.isdir(path):
            raise ValueError("facesData folder not found. Please create face data first!")
        
        # Clean up malformed files (User..N.jpg format)
        for f in os.listdir(path):
            if f.startswith('User..') or not re.match(r"^User\.(\d+)\.(\d+)\.jpg$", f):
                try:
                    os.remove(os.path.join(path, f))
                    print(f"Removed malformed file: {f}")
                except:
                    pass
        
        def getImagesWithID(path):
            imagePaths = [os.path.join(path, f) for f in os.listdir(path)]
            file_pattern = re.compile(r"^User\.(\d+)\.(\d+)\.jpg$", re.IGNORECASE)
            
            faces = []
            IDs = []
            
            for imagePath in imagePaths:
                match = file_pattern.match(os.path.basename(imagePath))
                if not match:
                    continue
                
                # Read the image and convert to grayscale
                facesImg = Image.open(imagePath).convert('L')
                faceNP = np.array(facesImg, 'uint8')
                
                # Get the label of the image
                ID = int(match.group(1))
                
                # Detect the face in the image
                faces.append(faceNP)
                IDs.append(ID)
                
                cv2.imshow("Adding faces for training", faceNP)
                cv2.waitKey(10)
            
            if not faces:
                raise ValueError("No valid training images found in facesData. Please create face data first!")
            
            return np.array(IDs), faces
        
        Ids, faces = getImagesWithID(path)
        
        recognizer.train(faces, Ids)
        recognizer.save(TRAINING_DATA_PATH)
        
        cv2.destroyAllWindows()
        ms.showinfo("Success", f"Training complete! Used {len(faces)} images from {len(set(Ids))} users.")
        print(f"Training complete: {len(faces)} faces from {len(set(Ids))} users")
    except Exception as e:
        cv2.destroyAllWindows()
        ms.showerror("Training Error", f"Failed to train: {str(e)}")
        print(f"Training error: {str(e)}")

def Test_database():
    try:
        if not os.path.exists(TRAINING_DATA_PATH):
            ms.showerror("Error", "No trained model found. Please train first!")
            return
        if not hasattr(cv2, 'face') or not hasattr(cv2.face, 'LBPHFaceRecognizer_create'):
            ms.showerror("Error", "OpenCV face module is not available. Install opencv-contrib-python.")
            return
        
        recognizer = cv2.face.LBPHFaceRecognizer_create(1, 8, 8, 8, 100)
        recognizer.read(TRAINING_DATA_PATH)
        
        faceCascade = cv2.CascadeClassifier(CASCADE_PATH)
        if faceCascade.empty():
            ms.showerror("Missing File", "Could not load haarcascade_frontalface_default.xml")
            return
        font = cv2.FONT_HERSHEY_SIMPLEX
        
        # Initialize video capture
        cam = cv2.VideoCapture(0)
        if not cam.isOpened():
            ms.showerror("Camera Error", "Unable to access the camera.")
            return
        cam.set(3, 640) # set video width
        cam.set(4, 480) # set video height
        minW = 0.1 * cam.get(3)
        minH = 0.1 * cam.get(4)
        last_displayed_id = None
        
        # Clear previous display entries
        render_records([])
        
        while True:
            ret, img = cam.read()
            if not ret:
                break
            
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            faces = faceCascade.detectMultiScale(gray, 1.3, 8, minSize=(int(minW), int(minH)))
            
            for (x, y, w, h) in faces:
                cv2.rectangle(img, (x, y), (x+w, y+h), (0, 255, 0), 2)
                pred_id, confidence = recognizer.predict(gray[y:y+h, x:x+w])
                
                if confidence < 60:
                    confidence_pct = "  {0}%".format(round(100 - confidence))
                    cv2.putText(img, str(pred_id), (x+2, y-5), font, 1, (255, 0, 255), 2)
                    cv2.putText(img, str(confidence_pct), (x+5, y+h-5), font, 1, (255, 255, 0), 1)
                    
                    try:
                        my_conn = sqlite3.connect(FACE_DB_PATH)
                        r_set = my_conn.execute("SELECT * FROM User WHERE id = ?", (pred_id,))
                        rows = r_set.fetchall()
                        
                        if rows:
                            student = rows[0]
                            name, status = get_user_label(student)
                            status_color = get_status_color(status)
                            print(f"User found: {student}")
                            cv2.putText(img, str(name), (x + 50, y - 25), font, 0.9, (255, 0, 255), 2)
                            cv2.putText(img, str(status), (x + 50, y + h + 25), font, 0.9, status_color, 2)

                            if last_displayed_id != pred_id:
                                render_records(rows[:10])
                                last_displayed_id = pred_id
                        else:
                            cv2.putText(img, "User not in DB", (x+50, y-5), font, 1, (0, 0, 255), 2)
                        
                        my_conn.close()
                    except Exception as db_err:
                        print(f"Database error: {db_err}")
                        cv2.putText(img, "DB Error", (x+50, y-5), font, 1, (0, 0, 255), 2)
                else:
                    confidence_pct = "  {0}%".format(round(100 - confidence))
                    cv2.putText(img, "Unknown", (x+5, y-5), font, 1, (255, 255, 255), 2)
                    cv2.putText(img, str(confidence_pct), (x+5, y+h-5), font, 1, (255, 255, 0), 1)
            
            cv2.imshow('Person Identification (Press Q to exit)', img)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cam.release()
        cv2.destroyAllWindows()
    except Exception as e:
        cv2.destroyAllWindows()
        ms.showerror("Identification Error", f"Error during identification: {str(e)}")
        print(f"Error: {str(e)}")
def registration():
    
##### tkinter window ######
    
    print("Registration")
    from subprocess import call
    call([sys.executable, "registration.py"]) 



def display():
    
##### tkinter window ######
    
    print("Display")
    from subprocess import call
    call([sys.executable, "display.py"]) 


    

# def Test_database1():
    
#     face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
#     cap = cv2.VideoCapture(0)
#     rec = cv2.face.LBPHFaceRecognizer_create(1,8,8,8);
#     rec.read("trainingdata.yml")
#     id=0
    
#     font = cv2.FONT_HERSHEY_SIMPLEX
#     while 1:
#         ret, img = cap.read()
#         gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
#         faces = face_cascade.detectMultiScale(gray, 1.3, 5)
#         for (x,y,w,h) in faces:
#             cv2.rectangle(img,(x,y),(x+w,y+h),(255,0,0),2)
#             id,conf=rec.predict(gray[y:y+h,x:x+w])
#             print(id,conf)
            
#             if(id==0):
#                 id="alok"
#             if id==3:
#                 id="Alka"
#             if id==1:
#                 id="Manju"
#             if id==6:
#                 id="Neha"
#             if id==2:
#                 id='Mamta'
                
                
#             if conf < 60:
#                 cv2.putText(img,str(id),(x,y+h),font,4,(255,255,255),2,cv2.LINE_AA)
#             else:
#                 cv2.putText(img,"No Match",(x,y+h),font,4,(255,255,255),2,cv2.LINE_AA)
                
            
    
# #            cv2.putText(img,str(id),(x,y+h),font,4,(255,255,255),2,cv2.LINE_AA)
#         cv2.imshow('img',img)
        
#         if cv2.waitKey(1) == ord('q'):
#             break
#         cap.release()
#         cv2.destroyAllWindows()
        
        
        
def ID():     
    my_conn = sqlite3.connect(FACE_DB_PATH)
    r_set=my_conn.execute("SELECT * FROM User")
    render_records(r_set.fetchall())
    my_conn.close()
        
        
        
            
    



#################################################################################################################
def window():
    root.destroy()



lbl_id = tk.Label(frame_alpr, text="Enter User ID:", font=('times', 12, 'bold'), bg="seashell4", fg="black")
lbl_id.place(x=10, y=30)

entry2=tk.Entry(frame_alpr,bd=2,width=15,font=('times', 12))
entry2.place(x=10, y=55)

button1 = tk.Button(frame_alpr, text="Create Face Data", command=Create_database,width=15, height=1, font=('times', 15, ' bold '),bg="yellow4",fg="white")
button1.place(x=10, y=100)

button2 = tk.Button(frame_alpr, text="Train Face Data", command=Train_database, width=20, height=1, font=('times', 15, ' bold '),bg="yellow4",fg="white")
button2.place(x=10, y=160)

button3 = tk.Button(frame_alpr, text="Person Identification", command=Test_database, width=20, height=1, font=('times', 15, ' bold '),bg="yellow4",fg="white")
button3.place(x=10, y=220)

button4 = tk.Button(frame_alpr, text="Display All Records", command=ID,width=20, height=1,bg="yellow4",fg="white", font=('times', 15, ' bold '))
button4.place(x=10, y=280)
##
#
#button5 = tk.Button(frame_alpr, text="button5", command=window,width=20, height=1, font=('times', 15, ' bold '),bg="yellow4",fg="white")
#button5.place(x=10, y=280)


exit = tk.Button(frame_alpr, text="Exit", command=window, width=20, height=1, font=('times', 15, ' bold '),bg="red",fg="white")
exit.place(x=10, y=340)



root.mainloop()