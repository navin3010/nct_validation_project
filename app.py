from flask import Flask, render_template, jsonify, request
import controlers
import os
from datetime import datetime
import re
import psycopg2
from flask_cors import CORS
from dotenv import load_dotenv

app = Flask(__name__)
# CORS(app)
load_dotenv()

dt = datetime.now()
UPLOAD_FOLDER = r"C:\Naveen\nct_validation_project\templates\images"
app.config['UPLOAD_FOLDER']  = UPLOAD_FOLDER



@app.route('/nct-validation/home')
@app.route('/')
def home():
    return render_template('homepage_2.html')  # Rendering HTML page


@app.route('/capture-image')
def index():
    # return render_template('capture_live_image.html')
    return render_template('capture_image_2.html')



@app.route('/api/upload-image/nct-validation', methods=["GET", "POST"])
def validate_image():
    
    data = request.form
    revision = data.get("revision")
    station = data.get("station")
    source_number = data.get("source_number")
    validation_done_by = data.get("validation_done_by")
    image_class_type = data.get("image_class_type")
    # type = data.get("type")
    # img_path = request.files.get("image")
    # img_path = request.files["image"]
    # img_path = r"C:\Users\767134\Downloads\anode-0.87\0.87_anode-4.JPG"

    # if 'file' not in request.files["image"]:
    #     return jsonify(
    #         {
    #             'error': 'No image file part'
    #         }), 400
    # else:
    #     file = request.files['image']
    #     filename = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    #     print("filename", filename)
    # img_file = request.files["file"]

    # print("request.files", request.files)
    # file = request.files['image']
    # print("\n file", file)
    # print("\n file", file.filename)
    if not request.files:
        return jsonify(
            {
                "status" : False,
                "msg" : "No image file attached"
            }), 400
    else:
        file = request.files['image']
        # today_date = dt.strftime("%Y%m%d")
        # file_name = f"{file.filename}_{dt}.jgp"
        img_path  = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        # A-SIDE Anode_20250321070005
        # print("img_path", img_path)
        # img_path  = os.path.join(app.config['UPLOAD_FOLDER'], file_name)
        file.save(img_path)
        # binary_image_path = psycopg2.Binary(rf"{img_path}")
        # print("binary_image_path", binary_image_path)
    # else:
    #     file = request.files['image']
    #     image_data = file.read()

    if not data:
        return jsonify(
            {
                "status" : False,
                "msg" : "No input in data"
            }), 400
    if not revision:
        return jsonify(
            {
                "status" : False,
                "msg" : "No revision name"
            }), 400
    else:
        revision = revision.upper()

    if not station:
        
        return jsonify(
            {
                "status" : False,
                "msg" : "No station name"
            }) , 400
    if not source_number:
        
        return jsonify(
            {
                "status" : False,
                "msg" : "No source_number"
            }) , 400
    if not validation_done_by:
        
        return jsonify(
            {
                "status" : False,
                "msg" : "No validation_done_by"
            }) , 400

    if not image_class_type:
        
        return jsonify(
            {
                "status" : False,
                "msg" : "No image_class_type"
            }) , 400
    else:
        image_class_type = image_class_type.upper()
    
    # if not type:
        
    #     return jsonify(
    #         {
    #             "status" : False,
    #             "msg" : "No type"
    #         }), 400
    
    
    
    predicted_class, confidence = controlers.predict_image(image_path=img_path)
    # Anode 0.87 InnerShield 4.745
    predicted_class_lst =  re.findall(r'\D+\s\d+\.\d+', predicted_class)
    # print("\n predicted_class_lst", predicted_class_lst)
    ''' ['Anode 0.87', 'InnerShield 4.745'] '''
    predicted_nct_anode_size = predicted_class_lst[0]
    # print("\n predicted_nct_anode_size", predicted_nct_anode_size)
    # Anode 0.87
    predicted_shield_opening_str = predicted_class_lst[1]   
    # print("\n predicted_shield_opening_str", predicted_shield_opening_str)
    try:
        # predicted_shield_opening_lst = predicted_shield_opening_str.split(" ")
        # print("predicted_shield_opening_lst", predicted_shield_opening_lst)
        predicted_shield_opening_val = re.findall(r'\d+\.\d+|\d+', predicted_shield_opening_str)[0]
        # print("\n predicted_shield_opening_val", predicted_shield_opening_val)
        if predicted_shield_opening_val == "3.55":
            predicted_shield_opening = "3.580"
        elif predicted_shield_opening_val == "4.3":
            predicted_shield_opening = "4.300"
        elif predicted_shield_opening_val == "4.5":
            predicted_shield_opening = "4.500"
        elif predicted_shield_opening_val == "4.745":
            predicted_shield_opening = "4.745"
        else:
            predicted_shield_opening = "0"
            print("INVALID predicted_shield_opening VALUE")
    except Exception as Err:
        print("The Error is : ", Err)
    # InnerShield 4.745
    # print("out of function")
    # print("\n predicted_shield_opening", predicted_shield_opening)
    stn = f"STN {station}"
    nct_anode_size, target_thickness, shield_opening = controlers.get_nct_anode_size_by_machine_and_stn(revision = revision, stn = stn)
    # nct_anode_size  = "Anode 0.87"
    # shield_opening = "4.745"
    img_accuracy = f"{confidence}%"
    tested_on = datetime.now()
    print("\n shield_opening", shield_opening)
    # if actual_class.split[" "][1] == 
    # test_status  = controlers.calc_test_status(
    #     actual_class = actual_class, predicted_class = predicted_class, confidence = confidence)
    if predicted_nct_anode_size == nct_anode_size:
        if predicted_shield_opening == shield_opening:
            test_status = "SUCCESS"
            failed_reason = ""
            # if confidence < 70:
            #     test_status = "SUCCESS"
            # else:
            #     test_status = "FAILED"
            #     print("IMAGE ACCURACY IS NOT GOOD. PLEASE RETAKE")
        else:
            test_status = "FAILED"
            failed_reason = "INNER SHIELD SIZE IS NOT MATCHING. PLEASE CHECK"
            print("INNER SHIELD SIZE IS NOT MATCHING . PLEASE RETAKE")
    else:
        test_status = "FAILED"
        failed_reason = "ANODE SIZE IS NOT MATCHING PLEASE CHECK"
        print("CHECK ANODE SIZE OR IMAGE NOT MATCHING. PLEASE RETAKE")

    if test_status == "SUCCESS":
        result = "PASSED"
    else:
        result = "FAILED"

    if failed_reason == "":
        failed_reason = "NONE"
    else:
        failed_reason = failed_reason    
    if predicted_class and confidence:
        res_data = {
            "failed_reason" : failed_reason,
            "Result" : result,
            "Revision" : revision, 
            "Station" : station,
            "Source Number" : source_number,
            "Nct Anode Size (SUPERCONFIG)" :  nct_anode_size,
            "Predicted Anode Size": predicted_nct_anode_size,
            # "target_thickness" : target_thickness,
            "Shield Opening (SUPERCONFIG)" : shield_opening,
            "Predicted Shield Opening" : predicted_shield_opening,
            "Image Accuracy" : img_accuracy,
            "Validated By" : validation_done_by,
            "Image Class Type" : image_class_type,
            "Test Staus" : test_status,
            "Tested on" : tested_on
            }
        # print("res_data", res_data)
        controlers.insert_data_into_postgres(
            res_data = res_data, img_path=img_path, confidence = confidence)
        return jsonify(
            {
                "status" : True,
                "result" : res_data
            }), 200
    else:
        res_data = {
            "result" : False,
            "Tested on" : tested_on
            }
        return jsonify(
            {
                "status" : False,
                "result" : "Something Went Wrong, predicted_class & confidence isEmpty"
            }), 400

# # API endpoint to add a new task
# @app.route('/api/tasks', methods=['POST'])
# def add_task():
#     new_task = request.get_json()
#     task = {
#         'id': len(tasks) + 1,
#         'title': new_task.get('title'),
#         'done': False
#     }
#     tasks.append(task)
#     return jsonify({'task': task}), 201

# # API endpoint to delete a task
# @app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
# def delete_task(task_id):
#     task = next((task for task in tasks if task['id'] == task_id), None)
#     if task is None:
#         return jsonify({'message': 'Task not found'}), 404
#     tasks.remove(task)
#     return jsonify({'message': 'Task deleted'})

if __name__ == '__main__':
    # app.run(debug=False)
    # app.run(
    #     debug=True, 
    #     host='0.0.0.0', 
    #     port=5000)
    app.run(
        debug=True, 
        host='0.0.0.0', 
        port=5000,
        ssl_context = (r"C:\Users\767134\nct_validation.crt",
                       r"C:\Users\767134\nct_validation.key"))
    # http://10.34.226.195:80/nct-validation/home
    # http://10.4.141.124:5000/nct-validation/home
