import tensorflow as tf
from tensorflow.keras.preprocessing import image
import numpy as np
import os
import psycopg2
import pandas as pd
import cv2
# print("cv2.__version__", cv2.__version__)
from datetime import datetime
from flask import redirect, url_for
from dotenv import load_dotenv
import os

load_dotenv()

ENV = "PROD"

if ENV == "DEV":
    HOST = os.getenv("DEV_DB_HOST")
    PORT = os.getenv("DEV_DB_PORT")
    DATABASE = os.getenv("DEV_DB_NAME")
    USER = os.getenv("DEV_DB_USER")
    PASSWORD = os.getenv("DEV_DB_PASSWORD")

if ENV == "PROD":
    HOST = os.getenv("PROD_DB_HOST")
    PORT = os.getenv("PROD_DB_PORT")
    DATABASE = os.getenv("PROD_DB_NAME")
    USER = os.getenv("PROD_DB_USER")
    PASSWORD = os.getenv("PROD_DB_PASSWORD")

# print("\n DATABASE", DATABASE)
# CLASS_LABEL_PATH = os.getenv("CLASS_LABEL_PATH")
# print("CLASS_LABEL_PATH", CLASS_LABEL_PATH)
# DATASET_PATH = os.getenv("DATASET_PATH")

CLASS_LABEL_PATH = os.getenv("CLASS_LABEL_PATH")
print("CLASS_LABEL_PATH")
DATASET_PATH = os.getenv("DATASET_PATH")

def connect_postgres_db():
    try:
        conn = psycopg2.connect(
            user = USER,
            password = PASSWORD,
            host = HOST,
            port = PORT,
            database = DATABASE)
        print("\n POSTGRES CONNECTED...")
        return conn
    except Exception as Err:
        print("\n POSTGRES NOT CONNECTED...")
        print("\n Error :", Err)


# def connect_postgres_nct_db():
#     conn = psycopg2.connect(
#         user = "postgres",
#         password = "navinsdb",
#         host = "localhost",
#         port = "5432",
#         database = "nct-validation")
#     return conn


def get_nct_anode_size_by_machine_and_stn(revision, stn):

    # if type == "anode":
    #     query = f""" SELECT 
    #     nctanodes_size
    #     FROM 
    #     public.super_config_view 
    #     WHERE 
    #     machine = '{machine}'
    #     AND 
    #     process_stn = '{stn}' """
    #     print("query", query)
    #     conn = connect_postgres_db()
    #     nct_anode_size_df = pd.read_sql_query(query, conn)
    #     # 0.875"Dia(708508300-B,C)
    #     actual_class_str = nct_anode_size_df["nctanodes_size"][0]
    #     actual_class = actual_class_str[:4]
    #     return f"Anode {actual_class}"
    
    # elif type == "rev":
    #     query = f""" SELECT 
    #     target_thickness
    #     FROM 
    #     public.super_config_view 
    #     WHERE 
    #     machine = '{machine}'
    #     AND 
    #     process_stn = '{stn}' """
    #     print("query", query)
    #     conn = connect_postgres_db()
    #     nct_rev_class = pd.read_sql_query(query, conn)
    #     # 0.875"Dia(708508300-B,C)
    #     actual_class_str = nct_rev_class["target_thickness"][0]
    #     # actual_class_data = actual_class_str[:4]
    #     if actual_class_str == "Rev5":
    #         actual_class = "Rev-5"
    #     elif actual_class_str == "Rev1Mini":
    #         actual_class = "Rev-1"
    #     return f"{actual_class}"
    
    # query = f""" SELECT 
    # nctanodes_size, 
	# target_thickness, 
	# shield_opening
    # FROM 
    # public.super_config_view 
    # WHERE 
    # machine = '{machine}'
    # AND 
    # process_stn = '{stn}' """
    # print("query", query)
    
    query = f""" SELECT 
    nctanodes_size, 
	target_thickness, 
	shield_opening 
    FROM 
    public.super_config_view 
    WHERE 
    revision = '{revision}' 
    AND 
    process_stn = '{stn}' """
    print("query", query)

    conn = connect_postgres_db()
    nct_rev_class = pd.read_sql_query(query, conn)

    # 0.875"Dia(708508300-B,C)
    # actual_class_str = nct_rev_class["target_thickness"][0]
    # # actual_class_data = actual_class_str[:4]
    # if actual_class_str == "Rev5":
    #     actual_class = "Rev-5"
    # elif actual_class_str == "Rev1Mini":
    #     actual_class = "Rev-1"
    # return f"{actual_class}"

    try:
        print("len", len(nct_rev_class))
        if len(nct_rev_class) > 0:
            anode_size_str = nct_rev_class["nctanodes_size"][0][:4]
            nct_anode_size = f"Anode {anode_size_str}"
            target_thickness = nct_rev_class["target_thickness"][0]
            shield_opening = nct_rev_class["shield_opening"][0].split(" ")[1]
            # print(nct_anode_size, target_thickness, shield_opening)
            return nct_anode_size, target_thickness, shield_opening
    except Exception as Err:
        print("\n nct_rev_class is Empty")


    


def predict_image(image_path):
    # Load the image
    # jhwhyydb hd khs  thegtgd jisc kksokc jbud nsc jnci  jbsc jnscow ndjijw jnusdbwygd  scuhwjd  sd nm  sdhcbsd jhba d
    img_height = 150  # Height of input images
    img_width = 150
    # CLASS_LABEL_PATH = r"C:\Naveen\NCT VALIDATION\Final Image\train"
    class_labels = os.listdir(CLASS_LABEL_PATH)
    # anode_model = tf.keras.models.load_model(
    #     r"C:\Naveen\NCT VALIDATION\model_dataset\cnn_model_custom_dataset_anode_validation_0703.h5")
    # rev_model = tf.keras.models.load_model(
    #     r"C:\Naveen\NCT VALIDATION\model_dataset\cnn_model_custom_dataset_0703.h5")
    # DATASET_PATH = r"C:\Naveen\NCT VALIDATION\model_dataset\cnn_model_custom_dataset_19_03.h5"
    dataset_model = tf.keras.models.load_model(DATASET_PATH)

    try:
        img = image.load_img(image_path, target_size=(img_height, img_width))
        # Convert the image to a numpy array and rescale it
        img_array = image.img_to_array(img)
        img_array = img_array / 255.0  # Rescale to [0, 1]
        
        # Add batch dimension (since the model expects a batch of images)
        img_array = np.expand_dims(img_array, axis=0)
        # if type == "anode":
        #     print("type is anode")
        #     # Predict the class probabilities
        #     predictions = anode_model.predict(img_array)
        #     # pass 
        # elif type == "rev":
        #     print("type is rev")
        #     predictions = rev_model.predict(img_array)
        # else:
        #     print("ERROR : Invalid type")

        predictions = dataset_model.predict(img_array)

    except FileNotFoundError as ERR:
        print("Error : File not Found", ERR)

    # print("predictions", predictions)
    predicted_class_index = np.argmax(predictions, axis=1)[0]
    # print("predicted_class_index", predicted_class_index)
    # percentage_c = int(round(predictions[0][predicted_class_index]*100,2))
    # print("percentage_c : ", percentage_c)
    # if percentage_c<80:
    #     max_index = np.argmax(predictions)
    #     # print("max_index", max_index)
    #     # print("predictions[max_index]", predictions[0][max_index])
    #     predictions[0][max_index] = -np.inf
    #     print("predictions", predictions)
    #     predicted_class_index = np.argmax(predictions, axis=1)[0]
    #     # print("predicted_class_index 2 : ", predicted_class_index)
    
    # Get the predicted class label
    predicted_class = class_labels[predicted_class_index] 
    confidence = predictions[0][predicted_class_index]
    percent = int(round(confidence*100, 2))

    
    # if percent > 80:
    #     test_status = "SUCCESS"
    # else:
    #     test_status = "FAILED. PLEASE RETRY WITH CLEAR IMAGE"
    # if predicted_class == "Anode 0.3":
    #     predicted_class = "Anode 0.38"
    return str(predicted_class), percent


def calc_test_status(actual_class, predicted_class, confidence):
    try:
        if actual_class == predicted_class:
            if int(confidence) >70:
                return "SUCCESS"
            else:
                return "IMAGE ACCURACY >70%. PLEASE RETAKE"
        else:
            return "IMAGE NOT MATCHED. PLEASE RETAKE"
    except Exception as Err:
        print("Error : calc_test_status() ")
        raise Err
    


def caputre_image(camera):

    dt = datetime.now()
    img_dt = dt.strftime("%Y_%m_%d_%H_%M")

    if not camera.isOpened():
        print("Error: Could not access the camera.")
        exit()

    # Capture a single frame
    ret, frame = camera.read()

    if ret:
        # Save the captured image to a file
        img_name = f"captured_image_{img_dt}"
        path = rf"C:/Naveen/img/{img_name}.jpg"
        cv2.imwrite(path, frame)
        print("Image captured and saved successfully!")
        camera.release()
        cv2.destroyAllWindows()
        return path
    else:
        camera.release()
        cv2.destroyAllWindows()
        print("Error: Could not capture image.")
        return ""

    # Release the camera and close any OpenCV windows


def delete_image(image_path):
    try:
        # Check if the file exists
        if os.path.exists(image_path):
            os.remove(image_path)  # Delete the file
            print(f"Image {image_path} has been deleted.")
        else:
            print(f"The file {image_path} does not exist.")
    except Exception as e:
        print(f"Error deleting file: {e}")

def insert_data_into_postgres(res_data, img_path, confidence):
    # print("img_path", img_path)
    # print("\n into insert_data_into_postgres()")

 
    revision = res_data["Revision"]
    station = res_data["Station"]
    superconfig_anode_size = res_data["Nct Anode Size (SUPERCONFIG)"]
    predicted_anode_size = res_data["Predicted Anode Size"]
    superconfig_shield_opening = res_data["Shield Opening (SUPERCONFIG)"]
    predicted_shield_opening = res_data["Predicted Shield Opening"]
    # image_accuracy = res_data["Image Accuracy"]
    image_accuracy = confidence
    test_status = res_data["Test Staus"]
    tested_on = res_data["Tested on"]
    tested_by = res_data["Validated By"]
    # image = img_path
    source_number = res_data["Source Number"]
    class_type = res_data["Image Class Type"]
 
 
    # query = f''' INSERT INTO public.nct_validation_master(
	# machine, 
	# station, 
	# superconfig_anode_size, 
	# predicted_anode_size, 
	# superconfig_shield_opening, 
	# predicted_shield_opening, 
	# image_accuracy, 
	# test_status, 
	# tested_on, 
	# tested_by,
	# image, 
	# source_number, 
	# class_type, 
    # image_path)
	# VALUES (
    # '{machine}',
    # '{station}' ,
    # '{superconfig_anode_size}',
    # '{predicted_anode_size}',
    # '{superconfig_shield_opening}',
    # '{predicted_shield_opening}',
    # '{image_accuracy}',
	# '{test_status}',
    # '{tested_on}',
    # {tested_by},
	# --pg_read_binary_file('{img_path}'),
	# '{source_number}',
    # '{class_type}',
    # '{img_path}'); '''
    # print("\n Query : ", query)

    with open(img_path, "rb")  as img_file:
        img_bytes = img_file.read()
    img_binary = psycopg2.Binary(img_bytes)

    query = f''' INSERT INTO public.nct_validation_master(
	revision, 
	station,
    image,
	superconfig_anode_size, 
	predicted_anode_size, 
	superconfig_shield_opening, 
	predicted_shield_opening, 
	image_accuracy, 
	test_status, 
	tested_on, 
	tested_by, 
	source_number, 
	class_type, 
    image_path) 
	VALUES ( 
    '{revision}', 
    '{station}' , 
    {img_binary},
    '{superconfig_anode_size}', 
    '{predicted_anode_size}', 
    '{superconfig_shield_opening}', 
    '{predicted_shield_opening}', 
    '{image_accuracy}', 
	'{test_status}', 
    '{tested_on}', 
    {tested_by},
	'{source_number}',
    '{class_type}',
    '{img_path}'); '''
    print("\n Query : ", query)

    conn = connect_postgres_db()
    cursor = conn.cursor()
    try:
        cursor.execute(query)
        # delete_image(image_path=img_path)
    except Exception as Err:
        print("There is Error while insert query") 
        raise Err
    conn.commit()
    conn.close()
    ''' Remove image after inserting in postgres'''
    os.remove(img_path)
    print("\n DATA INSERTED SUCCESSFULLY...")


def display_image(image_id):
    conn = connect_postgres_db()
    cursor = conn.cursor()
    # Query the image data by ID
    query = f'''
    SELECT 
    image_path 
    FROM 
    nct_validation_master 
    WHERE 
    id = %s", (image_id,) ''' 

    cursor.execute(query=query)
    result = cursor.fetchone()

    if result:
        image_name, image_path = result
        # Serve the image from the file system
        return redirect(url_for('static', filename=image_path))
    else:
        return 'Image not found', 404
