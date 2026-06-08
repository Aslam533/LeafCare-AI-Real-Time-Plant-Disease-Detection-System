from flask import Flask, render_template, request, session, flash, send_file, jsonify

import mysql.connector

app = Flask(__name__)
app.config['SECRET_KEY'] = 'aaa'

import google.generativeai as genai

genai.configure(api_key='AIzaSyDMRE1sg8zdl513PgBNpMtY32odwotb5tQ')
model = genai.GenerativeModel("gemini-2.5-flash")

@app.route('/')
def home():
    return render_template('index.html')


@app.route('/NewFarmer')
def NewFarmer():
    return render_template('NewFarmer.html')


"""def get_completion(out):
    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(out)
    print(response.text)
    return response.text"""
def get_completion(out):
    response = model.generate_content(out)
    return response.text

"""@app.route("/get1")
def get_bot_response():
    userText = request.args.get('msg')
    print(userText)
    response = get_completion(userText)

    # return str(bot.get_response(userText))
    return response
"""

@app.route("/get1")
def get_bot_response():
    userText = request.args.get('msg')
    response = get_completion(userText)
    return response
@app.route('/ChatBot')
def ChatBot():
    return render_template('ChatBot.html')

languages = {
    'ta': 'Tamil',
    'hi': 'Hindi',
    'te': 'Telugu',
    'kn': 'Kannada',
    'ml': 'Malayalam',
    'fr': 'French',
    'es': 'Spanish'
}


@app.route('/FarmerLogin')
def FarmerLogin():
    return render_template('FarmerLogin.html',languages=languages)


@app.route("/newfarmer", methods=['GET', 'POST'])
def newfarmer():
    if request.method == 'POST':
        name = request.form['name']
        mobile = request.form['mobile']
        email = request.form['email']
        address = request.form['address']
        uname = request.form['uname']
        password = request.form['password']

        conn = mysql.connector.connect(user='root', password='', host='localhost', database='3leafcameradb')
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO regtb VALUES ('','" + name + "','" + mobile + "','" + email + "','" + address + "','" + uname + "','" + password + "')")
        conn.commit()
        conn.close()
        flash('Farmer Register successfully')
    return render_template('FarmerLogin.html',languages=languages)


@app.route("/flogin", methods=['GET', 'POST'])
def flogin():
    if request.method == 'POST':
        username = request.form['uname']
        password = request.form['password']
        session['uname'] = request.form['uname']

        language = request.form['language']
        session['lan'] =language


        conn = mysql.connector.connect(user='root', password='', host='localhost', database='3leafcameradb')
        cursor = conn.cursor()
        cursor.execute("SELECT * from regtb where username='" + username + "' and Password='" + password + "'")
        data = cursor.fetchone()
        if data is None:
            flash('Username or Password is wrong')
            return render_template('FarmerLogin.html',languages=languages)
        else:

            session['mob'] = data[2]

            conn = mysql.connector.connect(user='root', password='', host='localhost', database='3leafcameradb')
            cur = conn.cursor()
            cur.execute("SELECT * FROM regtb where username='" + username + "' and Password='" + password + "'")
            data = cur.fetchall()
            flash("Login successfully")
            return render_template('FarmerHome.html', data=data)


@app.route("/FarmerHome")
def FarmerHome():
    conn = mysql.connector.connect(user='root', password='', host='localhost', database='3leafcameradb')
    cur = conn.cursor()
    cur.execute("SELECT * FROM regtb where username='" + session['uname']  + "'")
    data = cur.fetchall()
    return render_template('FarmerHome.html', data=data)


@app.route("/Predict")
def Predict():
    return render_template('Predict.html')


@app.route("/Camera")
def Camera():
    import cv2
    from ultralytics import YOLO

    from googletrans import Translator
    language = session['lan']
    print(language)

    # Load the YOLOv8 model
    model = YOLO('runs/detect/leafdise/weights/best.pt')
    # Open the video file
    # video_path = "path/to/your/video/file.mp4"
    cap = cv2.VideoCapture(0)
    dd1 = 0

    # Loop through the video frames
    while cap.isOpened():
        # Read a frame from the video
        success, frame = cap.read()

        if success:
            # Run YOLOv8 inference on the frame
            results = model(frame, conf=0.4)
            for result in results:
                if result.boxes:
                    box = result.boxes[0]
                    class_id = int(box.cls)
                    object_name = model.names[class_id]
                    print(object_name)

                    if object_name != 'Healthy Leaf':
                        dd1 += 1

                    if dd1 == 100:
                        dd1 = 0
                        predicted_class = ''
                        predicted_class = ''

                        if object_name == "Bacterial Spot":
                            out = predicted_class

                            pre = 'Spray with a protectant like mancozeb, or a combination like hexaconazole and zineb, ' \
                                  'or carbendazim and flusilazole. Strobilurin fungicides are also effective. '

                        elif (object_name == "Early Blight"):
                            out = predicted_class
                            pre = 'Prevent with pruning, cleanliness, and avoiding overhead watering '


                        elif (object_name == "Healthy Leaf"):
                            out = predicted_class
                            pre = 'Nil'

                        elif (object_name == "Late Blight"):
                            out = predicted_class
                            pre = 'Fungicides like trifloxystrobin, kresoxim-methyl, difenoconazole plus cyprodinil, myclobutanil, ' \
                                  'thiophanate-methyl, and mancozeb can help control this disease. You can also use ' \
                                  'copper-oxychloride after harvest. '

                        elif (object_name == "Molds"):
                            out = predicted_class
                            pre = 'Fungicides like trifloxystrobin, kresoxim-methyl, difenoconazole plus cyprodinil, myclobutanil, ' \
                                  'thiophanate-methyl, and mancozeb can help control this disease. You can also use ' \
                                  'copper-oxychloride after harvest. '

                        elif (object_name == "Mosaic Virus"):
                            out = predicted_class
                            pre = 'Fungicides like trifloxystrobin, kresoxim-methyl, difenoconazole plus cyprodinil, myclobutanil, ' \
                                  'thiophanate-methyl, and mancozeb can help control this disease. You can also use ' \
                                  'copper-oxychloride after harvest. '

                        elif (object_name == "Yellow Curl Virus"):
                            out = predicted_class
                            pre = 'Fungicides like trifloxystrobin, kresoxim-methyl, difenoconazole plus cyprodinil, myclobutanil, ' \
                                  'thiophanate-methyl, and mancozeb can help control this disease. You can also use ' \
                                  'copper-oxychloride after harvest. '


                        elif (object_name == "Mosaic Virus"):
                            out = predicted_class
                            pre = 'To reduce disease pressure, prunings, dead wood and mummified fruit should be removed from the ' \
                                  'orchard and destroyed. In addition, timely applications of appropriate fungicides will help to ' \
                                  'control frogeye leaf spot and the fruit rot phase of the disease '


                        translator = Translator()
                        translated_text = translator.translate(pre, src='en', dest=language)

                        tamil_text = translated_text.text
                        annotated_frame = results[0].plot()
                        cv2.imwrite("static/Out/alert.jpg", annotated_frame)
                        cap.release()
                        cv2.destroyAllWindows()

                        return render_template('Result.html', org="static/Out/alert.jpg", out=object_name, pre=pre,pre1=tamil_text)

            # Visualize the results on the frame
            annotated_frame = results[0].plot()

            # Display the annotated frame
            cv2.imshow("YOLOv8 Inference", annotated_frame)

            # Break the loop if 'q' is pressed
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    # Release the video capture object and close the display window
    cap.release()
    cv2.destroyAllWindows()

    return render_template('index.html')


@app.route("/pred", methods=['GET', 'POST'])
def pred():
    if request.method == 'POST':
        from googletrans import Translator

        import os
        import cv2
        file = request.files['file']
        import random
        loginkey = random.randint(1111, 9999)
        file.save('static/upload/' + str(loginkey) + '.jpg')

        imgg = "static/upload/" + str(loginkey) + ".jpg"

        image = cv2.imread(imgg)
        # org= 'static/Out/Test.jpg'

        from ultralytics import YOLO
        model = YOLO('runs/detect/leafdise/weights/best.pt')

        # Run YOLOv8 inference on the image
        results = model(image, conf=0.1)

        # Annotate the image
        annotated_image = image.copy()
        import pyttsx3

        object_name = ''
        pre = ''

        for result in results:
            if result.boxes:
                for box in result.boxes:
                    # Extract class ID and name
                    class_id = int(box.cls)
                    object_name = model.names[class_id]

                    # Extract bounding box coordinates (x1, y1, x2, y2)
                    x1, y1, x2, y2 = map(int, box.xyxy[0])

                    # Calculate bounding box area
                    width = x2 - x1
                    height = y2 - y1
                    area = width * height

                    # Draw the bounding box and label
                    cv2.rectangle(annotated_image, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    label = f"{object_name}"
                    cv2.putText(
                        annotated_image, label, (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2
                    )

                    print(f"Detected: {object_name}")

                    predicted_class = ''

                    if object_name == "Bacterial Spot":
                        out = predicted_class

                        pre = 'Spray with a protectant like mancozeb, or a combination like hexaconazole and zineb, ' \
                              'or carbendazim and flusilazole. Strobilurin fungicides are also effective. '

                    elif (object_name == "Early Blight"):
                        out = predicted_class
                        pre = 'Prevent with pruning, cleanliness, and avoiding overhead watering '


                    elif (object_name == "Healthy Leaf"):
                        out = predicted_class
                        pre = 'Nil'

                    elif (object_name == "Late Blight"):
                        out = predicted_class
                        pre = 'Fungicides like trifloxystrobin, kresoxim-methyl, difenoconazole plus cyprodinil, myclobutanil, ' \
                              'thiophanate-methyl, and mancozeb can help control this disease. You can also use ' \
                              'copper-oxychloride after harvest. '

                    elif (object_name == "Molds"):
                        out = predicted_class
                        pre = 'Fungicides like trifloxystrobin, kresoxim-methyl, difenoconazole plus cyprodinil, myclobutanil, ' \
                              'thiophanate-methyl, and mancozeb can help control this disease. You can also use ' \
                              'copper-oxychloride after harvest. '

                    elif (object_name == "Mosaic Virus"):
                        out = predicted_class
                        pre = 'Fungicides like trifloxystrobin, kresoxim-methyl, difenoconazole plus cyprodinil, myclobutanil, ' \
                              'thiophanate-methyl, and mancozeb can help control this disease. You can also use ' \
                              'copper-oxychloride after harvest. '

                    elif (object_name == "Yellow Curl Virus"):
                        out = predicted_class
                        pre = 'Fungicides like trifloxystrobin, kresoxim-methyl, difenoconazole plus cyprodinil, myclobutanil, ' \
                              'thiophanate-methyl, and mancozeb can help control this disease. You can also use ' \
                              'copper-oxychloride after harvest. '


                    elif (object_name == "Mosaic Virus"):
                        out = predicted_class
                        pre = 'To reduce disease pressure, prunings, dead wood and mummified fruit should be removed from the ' \
                              'orchard and destroyed. In addition, timely applications of appropriate fungicides will help to ' \
                              'control frogeye leaf spot and the fruit rot phase of the disease '


                    else:

                        pre = "Nil"
                    language = session['lan']
                    print(language)
                    translator = Translator()
                    translated_text = translator.translate(pre, src='en', dest=language)
                    print(translated_text)

                    tamil_text = translated_text.text
                    print(tamil_text)

        cv2.imshow("YOLOv8 Prediction", annotated_image)
        import random
        loginkey = random.randint(1111, 9999)
        imgg = "static/upload/" + str(loginkey) + ".jpg"

        # cv2.imwrite("alert.jpg", annotated_image)
        cv2.imwrite(imgg, annotated_image)
        cv2.waitKey(0)  # Wait for a key press to close the window

        cv2.destroyAllWindows()

    return render_template('Result.html', org=imgg, out=object_name, pre=pre,pre1=tamil_text)


@app.route("/pred1", methods=['GET', 'POST'])
def pred1():
    if request.method == 'POST':
        return render_template('Predict.html')


if __name__ == '__main__':
    app.run(debug=True, use_reloader=True)