import mysql.connector


def get_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Ksaikumar123@",
        database="ss_shopping"
    )

    return connection