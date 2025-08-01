from flask import Flask, Response
import psycopg2
from PIL import Image
import io, base64
# from . import controlers
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import smtplib
import io
from email.mime.base import MIMEBase
import pandas as pd


ENV = "DEV"
# ENV = "PROD"

# app = Flask(__name__)

PROD_DB_HOST = "woopidbpl01c.seagate.com"
PROD_DB_PORT = "5432"
PROD_DB_NAME = "DataSource"
PROD_DB_USER = "postgres"
PROD_DB_PASSWORD = "Sea1Gate!"

# SENDER = "naveen.seethapathy@seagate.com"
SENDER = "smartsputter-dev@seagate.com"
RECIPIENTS = ["naveen.seethapathy@seagate.com",
              "abdulmalek.abubakar@seagate.com",
              "abdul.s.rias@seagate.com"]
SUBJECT = "NCT VALIDATION REPORT OF LAST 24 HRS"



smtp_dev_server_host = "securemailhost.seagate.com"
smtp_prod_server_host = "mailhost.seagate.com"
smtp_port = 587
username = "naveen.seethapathy@seagate.com"
password = "Sangi2503@$"



def connect_postgres_db():
    try:
        conn = psycopg2.connect(
            user = PROD_DB_USER,
            password = PROD_DB_PASSWORD,
            host = PROD_DB_HOST,
            port = PROD_DB_PORT,
            database = PROD_DB_NAME)
        print("\n POSTGRES CONNECTED...")
        return conn
    except Exception as Err:
        print("\n POSTGRES NOT CONNECTED...")
        print("\n Error :", Err)


# @app.route('/image/<int:image_id>')
def get_image(image_id):
    conn = connect_postgres_db()
    cursor = conn.cursor()
    query = f''' select image from nct_validation_master where id={image_id} '''
    cursor.execute(query)
    row = cursor.fetchone()

    if row:
        image_data = row[0]
        image = Image.open(io.BytesIO(image_data))
        print("image", image)
        # image.show()
        with open(r"C:\Users\767134\Downloads\unnamed.jpg", "wb") as f:
            f.write(image_data)
    else:
        print("Image not found.")
    cursor.close()
    conn.close()                                        

    if row is None:
        return "Image not found", 404
    # print("row", row)
    # img_data = row

    # Infer content type from filename extension (simplified)
    # if filename.lower().endswith('.png'):
    #     mime_type = 'image/png'
    # elif filename.lower().endswith('.jpg') or filename.lower().endswith('.jpeg'):
    #     mime_type = 'image/jpeg'
    # else:
    #     mime_type = 'application/octet-stream'  # fallback
    # print(img_data)
    # return img_data, mimetype=mime_type


def generate_table_report():

    conn = connect_postgres_db()
    html_table_content = ""
    html_table_data_lst = []
    # query = ''' SELECT 
    #     revision,
    #     station,
    #     test_status,
    #     tested_on, 
    #     tested_by, 
    #     image, 
    #     source_number, 
    #     class_type 
    #     FROM 
    #     nct_validation_master 
    #     WHERE test_status = 'SUCCESS' AND
    #     created_on >= NOW() - interval '1day' '''
    
    query = ''' SELECT 
        revision,
        station,
        test_status,
        tested_on, 
        tested_by, 
        image, 
        source_number, 
        class_type 
        FROM 
        nct_validation_master 
        WHERE
        created_on >= NOW() - interval '1day' '''

    cur = conn.cursor()

    cur.execute(query=query)

    result_dataset = cur.fetchall()
    # print("result_dataset", result_dataset)

    for idx,(revision, station, test_status, tested_on, tested_by, image,source_number, class_type) in enumerate(result_dataset, 1):
        img_b64 = base64.b64encode(image).decode('utf-8')
        # print("idx", idx)
        # html_table_content = f"""
        #     <tr>
        #         <td>{revision}</td>
        #         <td>{station}</td>
        #         <td>{tested_on}</td>
        #         <td>{tested_by}</td>
        #         <td>{source_number}</td>
        #         <td>{class_type}</td>
        #     </tr>
        # """
        html_table_content = f"""
            <tr>
                <td>{revision}</td>
                <td>{station}</td>
                <td>{test_status}</td>
                <td>{tested_on}</td>
                <td>{tested_by}</td>
                <td>{source_number}</td>
                <td>{class_type}</td>
                <td><img src="data:image/jpeg;base64,{img_b64}" width="150"/></td>
            </tr>
        """
        # print("\n html_table_content", html_table_content)
        html_table_data_lst.append(html_table_content)
    # print("\n html_table_data_lst", html_table_data_lst)

    html_table = "".join(html_table_data_lst)
        # print("html_rows", html_rows)
    # print("\n html_table", html_table)

    # html_table_df = pd.DataFrame(html_table_data_lst, columns=[revision, station, tested_on, tested_by, source_number, class_type])
    # print("html_table_df", html_table_df)
    styled_html_table = f"""
        <html>
        <head>
            <style>
                table {{
                    width: 100%;
                    border-collapse: collapse;
                }}
                th, td {{
                    padding: 8px;
                    text-align: left;
                    border: 1px solid #ddd;
                }}
                th {{
                    background-color: #4CAF50;
                    color: white;
                }}
                tr:nth-child(even) {{
                    background-color: #f2f2f2;
                }}
                tr:hover {{
                    background-color: #ddd;
                }}
            </style>
        </head>
        <body>
            <h2>TEST EMAIL - Report on the NCT Validation done successfully</h2>
             <table border="1" cellpadding="5" cellspacing="0">
                <tr>
                    <th>Revision</th>
                    <th>Station</th>
                    <th>Test Status</th>
                    <th>Tested On</th>
                    <th>Tested By</th>
                    <th>Source Number</th>
                    <th>Class Type</th>
                    <th>Image</th>
                </tr>
                {html_table}
            </table>
        </body>
        </html> """
        
    # print(styled_html_table)
    body = styled_html_table

    multipart = MIMEMultipart()
    multipart['From'] = SENDER
    multipart["To"] = ", ".join(RECIPIENTS)
    # multipart["Cc"] = ", ".join(cc_recipients)
    multipart['Subject'] = SUBJECT

    multipart.attach(MIMEText(body, 'html'))

    try:
        if ENV == "DEV":
            server = smtplib.SMTP(smtp_dev_server_host, smtp_port, timeout=10)
            server.login(username, password)
            # server.ehlo()
        if ENV == "PROD":
            server = smtplib.SMTP(smtp_prod_server_host, smtp_port, timeout=10)

        server.sendmail(
            SENDER,
            RECIPIENTS , 
            str(multipart))
        server.close()
        print("Mail sent...")
    except Exception as Err:
        print("Mail not sent...")
        print(Err)
        return Err



if __name__ == '__main__':
    # id = 43
    # get_image(image_id= id)
    generate_table_report()
