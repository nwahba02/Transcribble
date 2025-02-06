import os

class Config:
    SECRET_KEY = 'seniorproject490'
    MYSQL_HOST = 'transcribbledb-nwahba02-16a4.f.aivencloud.com'
    MYSQL_PORT = 13007
    MYSQL_USER = 'avnadmin'
    MYSQL_PASSWORD = 'AVNS_YfdfSk432JmsoK358Kq'
    MYSQL_DB = 'defaultdb'
    MYSQL_SSL_CA = os.path.abspath("ca.pem")

    # Email Config (Use environment variables for security)
    MAIL_SERVER = "smtp.gmail.com"
    MAIL_PORT = 465
    MAIL_USERNAME = "noreply.transcribble@gmail.com"
    MAIL_PASSWORD = "ysni xwuw vnlu bkht"
