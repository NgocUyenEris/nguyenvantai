from flask import Flask, render_template, request, jsonify, send_from_directory
import sqlite3
import requests
import socket
import json
import os
from datetime import datetime


app = Flask(__name__)


DB = os.path.expanduser("~/gps.db")


UPLOAD_FOLDER = "uploads"

os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)



# Telegram
BOT_TOKEN = "8763772254:AAGaVKCFlq15gNQ4W_R5TCsDv0vUxSK1f6o"
CHAT_ID = "8492488458"



def init_db():

    conn = sqlite3.connect(DB)

    cur = conn.cursor()


    cur.execute("""
    CREATE TABLE IF NOT EXISTS locations(

        id INTEGER PRIMARY KEY AUTOINCREMENT,
        time TEXT,
        latitude REAL,
        longitude REAL,
        accuracy REAL,
        altitude REAL,
        address TEXT,
        local_ip TEXT,
        public_ip TEXT,
        ip_info TEXT

    )
    """)



    cur.execute("""
    CREATE TABLE IF NOT EXISTS photos(

        id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT,
        time TEXT

    )
    """)



    cur.execute("""
    CREATE TABLE IF NOT EXISTS comments(

        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        text TEXT,
        time TEXT

    )
    """)


    conn.commit()
    conn.close()




def send_telegram(text):

    try:

        requests.post(

            f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",

            json={

                "chat_id":CHAT_ID,

                "text":text,

                "parse_mode":"HTML"

            },

            timeout=10

        )

    except Exception as e:

        print(e)





def get_local_ip():

    try:

        s=socket.socket(
            socket.AF_INET,
            socket.SOCK_DGRAM
        )


        s.connect(
            ("8.8.8.8",80)
        )


        ip=s.getsockname()[0]


        s.close()


        return ip


    except:

        return None





def get_public_ip():

    try:

        return requests.get(

            "https://api.ipify.org",

            timeout=5

        ).text


    except:

        return None





def get_ip_info(ip):

    try:

        return requests.get(

            f"https://ipinfo.io/{ip}/json",

            timeout=5

        ).json()


    except:

        return {}





def reverse_gps(lat,lon):

    try:

        r=requests.get(

            "https://nominatim.openstreetmap.org/reverse",

            params={

                "lat":lat,

                "lon":lon,

                "format":"json",

                "zoom":18,

                "addressdetails":1,

                "accept-language":"vi"

            },

            headers={

                "User-Agent":"GPS-App"

            },

            timeout=10

        )


        data=r.json()


        a=data.get(
            "address",
            {}
        )


        return {

            "so_nha":
            a.get("house_number") or "",


            "duong":
            a.get("road") or "",


            "ap_xom":
            a.get("hamlet")
            or a.get("village")
            or a.get("neighbourhood")
            or "",


            "xa_phuong":
            a.get("town")
            or a.get("municipality")
            or a.get("suburb")
            or "",


            "huyen":
            a.get("county")
            or a.get("district")
            or "",


            "tinh_thanh":
            a.get("state")
            or a.get("province")
            or "",


            "quoc_gia":
            a.get("country")
            or "",


            "full":
            data.get("display_name","")

        }


    except Exception as e:


        return {

            "error":str(e)

        }
@app.route("/")
def home():

    conn = sqlite3.connect(DB)


    photos = conn.execute(

        "SELECT filename FROM photos ORDER BY id DESC"

    ).fetchall()



    comments = conn.execute(

        "SELECT name,text,time FROM comments ORDER BY id DESC"

    ).fetchall()



    conn.close()



    return render_template(

        "index.html",

        photos=photos,

        comments=comments

    )





@app.route("/admin")
def admin():

    return render_template(

        "admin.html"

    )





@app.post("/upload")
def upload():


    img = request.files["image"]


    filename = img.filename



    img.save(

        os.path.join(

            UPLOAD_FOLDER,

            filename

        )

    )



    conn = sqlite3.connect(DB)



    conn.execute(

        "INSERT INTO photos(filename,time) VALUES(?,?)",

        (

            filename,

            datetime.now().isoformat()

        )

    )



    conn.commit()

    conn.close()



    return jsonify({

        "status":"success",

        "file":filename

    })





@app.route("/uploads/<filename>")
def uploads(filename):

    return send_from_directory(

        UPLOAD_FOLDER,

        filename

    )





@app.post("/comment")
def comment():

    data=request.json



    conn=sqlite3.connect(DB)



    conn.execute(

        """

        INSERT INTO comments

        (

        name,

        text,

        time

        )

        VALUES(?,?,?)

        """,

        (

            data.get("name"),

            data.get("text"),

            datetime.now().isoformat()

        )

    )



    conn.commit()

    conn.close()



    return jsonify({

        "status":"success"

    })





@app.post("/api/locat