import os

class Config:
    SECRET_KEY = 'seniorproject490'  # Change to a stronger key
    MYSQL_HOST = 'transcribbledb-nwahba02-16a4.f.aivencloud.com'
    MYSQL_PORT = 13007  # Specify the correct port
    MYSQL_USER = 'avnadmin'
    MYSQL_PASSWORD = 'AVNS_YfdfSk432JmsoK358Kq'
    MYSQL_DB = 'defaultdb'
    MYSQL_SSL_CA = os.path.abspath("ca.pem")  # Use the absolute path to ca.pem
