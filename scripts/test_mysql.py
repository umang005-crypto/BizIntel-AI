import pymysql
from practice.config import DB_CONFIG

try:
    connection = pymysql.connect(**DB_CONFIG)

    with connection.cursor() as cursor:
        cursor.execute("SELECT VERSION()")
        print("MySQL connected successfully!")
        print("MySQL version:", cursor.fetchone()[0])

    connection.close()

except pymysql.MySQLError as e:
    print("Connection failed:", e)