import requests
import json 
import datetime as dt # Dodatna biblioteka za kontrolu vremena
import os 
# NOVO: Dodajte ove module za rad sa e-mailom
import smtplib
from email.mime.text import MIMEText

# 1. Definisanje API Endpointa
API_URL = "https://mojtermin.mk/api/pp/resources/933895261/slots_availability" 
INNER_DICT_KEY = "timeslots" 
KEY_FOR_FREE_COUNT = "slots" 

# --- EMAIL KONFIGURACIJA --- (ZAMENITE SVE VREDNOSTI!)
EMAIL_ADDRESS = 'stojcevski@gmail.com' 
EMAIL_PASSWORD = 'bmnt vlem hyrf jwcm' # OBAVEZNO KORISTITE App Password
EMAIL_RECEIVER = 'tiho64@live.com,olivera.stojcevska@gmail.com' 
SMTP_SERVER = 'smtp.gmail.com' 
SMTP_PORT = 587

def send_email_notification(date, slots):
    try:
        subject = f"🚨 SLOBODAN TERMIN PRONAĐEN! ({date})"
        
        body = f"""
        Brzo! Pronađeno je {slots} slobodnih termina za datum {date}.
        
        Sistem: Moj Termin
        Provera: {dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        """
        
        # OVO JE KLJUČNA PROMENA: Pretvaramo string u listu adresa
        recipients = [r.strip() for r in EMAIL_RECEIVER.split(',')]
        
        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = EMAIL_ADDRESS
        
        # 'To' header se postavlja kao string sa zarezima (za prikaz u mail klijentu)
        msg['To'] = EMAIL_RECEIVER 

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            
            # sendmail metoda prihvata LISTU adresa (recipients)
            server.sendmail(EMAIL_ADDRESS, recipients, msg.as_string())
        
        print(f"EMAIL USPESNO POSLAT na {EMAIL_RECEIVER}!")
        
    except Exception as e:
        print(f"GRESKA PRI SLANJU EMAILA: {e}")



# 2. Logika Kontrole Vremena
danas = dt.datetime.now().day

# NOVI USLOV: Provera je POTREBNA SAMO ako je od 1. do 20. u mesecu (ukljucujuci oba dana)
if danas >= 1 and danas <= 20:
    
    print(f"Datum je {danas}. u mesecu. Kriticni period! Pokrecem API proveru...")

    # --- API POZIV (Blok 1) ---
    response = requests.get(API_URL)

    if response.status_code == 200:
        
        try:
            data = response.json()
            termin_pronađen = False 

            # --- LOGIKA PROVERE (Blok 2) ---
            if INNER_DICT_KEY in data and isinstance(data[INNER_DICT_KEY], dict):
                
                inner_dict = data[INNER_DICT_KEY]
                
                # Iteriranje kroz ključeve (datume) u Recniku 'timeslots'
                for datum, lista_termina_tog_dana in inner_dict.items():
                    
                    if isinstance(lista_termina_tog_dana, list):
                        
                        for termin_detalji in lista_termina_tog_dana:
                            
                            broj_slobodnih = termin_detalji.get(KEY_FOR_FREE_COUNT, 0) 
                            
                            if broj_slobodnih > 0:
                                
                                # 1. SLANJE EMAIL OBAVEŠTENJA (NOVO)
                                send_email_notification(datum, broj_slobodnih)
    
                                # 2. LOGOVANJE (Ovo ide u log fajl zbog Cron-a)
                                # Stari 'notify-send' kod je uklonjen!
                                print("\n!!!!!!!!!!!!!!! ZELENI TERMIN PRONAĐEN !!!!!!!!!!!!!!!")
                                print(f"SLOBODNO: {broj_slobodnih} termina na datum: {datum}")
                                print("******************* HITNO ***********************")
                                print("!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!\n")
                                
                                termin_pronađen = True 
                                
                    
                if not termin_pronađen:
                    print("\nNijedan slobodan termin nije pronađen u API odgovoru za sve dostupne datume.")
                        
            else:
                print(f"Greška u strukturi: Ključ '{INNER_DICT_KEY}' nije pronađen ili nije Rečnik.")
            
        except json.JSONDecodeError:
            print("Greška pri dekodiranju JSON-a.")
            
    else:
        print(f"Greška prilikom pristupa API-ju: Status kod {response.status_code}")

else:
    print(f"Datum je {danas}. u mesecu. Nije kriticni period. Preskacem API proveru.")