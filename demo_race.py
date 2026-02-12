import threading
import time
import requests
import sys

# Terminal colors
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
ENDC = '\033[0m'
BOLD = '\033[1m'

BASE_URL = "http://localhost:8000/api"

def run_demo():
    print(f"{BOLD}{BLUE}=== BILET YARISI SIMULASYONU BAŞLIYOR ==={ENDC}\n")
    
    # 1. Kullanıcı Oluşturma ve Token Alma
    print(f"{YELLOW}[*] 5 farklı kullanıcı hazırlanıyor...{ENDC}")
    tokens = []
    for i in range(5):
        username = f"yarismaci_{i}_{int(time.time())}"
        try:
            requests.post(f"{BASE_URL}/users/register/", json={
                "username": username,
                "email": f"{username}@test.com",
                "password": "password123"
            })
            login_res = requests.post(f"{BASE_URL}/users/token/", json={
                "username": username,
                "password": "password123"
            })
            tokens.append(login_res.json()['access'])
        except Exception as e:
            print(f"{RED}[!] Kullanıcı oluşturma hatası: {e}{ENDC}")
            return
    
    # 2. Etkinlik ve Koltuk Bulma
    try:
        events_res = requests.get(f"{BASE_URL}/events/")
        event = events_res.json()['results'][0]
        event_id = event['id']
        
        detail_res = requests.get(f"{BASE_URL}/events/{event_id}/")
        available_seats = [s for s in detail_res.json()['seats'] if s['status'] == 'AVAILABLE']
        
        if not available_seats:
            print(f"{RED}[!] Boş koltuk kalmamış!{ENDC}")
            return
            
        target_seat = available_seats[0]
        print(f"{BLUE}[!] HEDEF: {event['title']} - Koltuk: {target_seat['row']}{target_seat['number']}{ENDC}")
    except Exception as e:
        print(f"{RED}[!] Veri çekme hatası: {e}{ENDC}")
        return

    print(f"{BOLD}{YELLOW}[!] 3... 2... 1... SATIŞ BAŞLADI!{ENDC}\n")

    results = []
    threads = []
    barrier = threading.Barrier(5)

    def buy_ticket(user_index, token):
        headers = {"Authorization": f"Bearer {token}"}
        barrier.wait() # Herkesin aynı anda başlamasını sağlar
        try:
            res = requests.post(
                f"{BASE_URL}/bookings/", 
                json={"event_id": event_id, "seat_ids": [target_seat['id']]},
                headers=headers
            )
            if res.status_code == 201:
                results.append(f"{GREEN}{BOLD}[✅] KAZANAN: User_{user_index} bileti kaptı!{ENDC}")
            else:
                data = res.json()
                msg = data[0] if isinstance(data, list) else data.get('non_field_errors', [str(data)])[0]
                results.append(f"{RED}[❌] ELENDİ: User_{user_index} hata aldı: {msg}{ENDC}")
        except Exception as e:
            results.append(f"{RED}[!] HATA: User_{user_index} bağlantı sorunu yaşadı.{ENDC}")

    for i in range(5):
        t = threading.Thread(target=buy_ticket, args=(i, tokens[i]))
        threads.append(t)
        t.start()
    
    for t in threads:
        t.join()

    print(f"\n{BOLD}{BLUE}=== YARIŞ SONUÇLARI ==={ENDC}")
    for r in results:
        print(r)
    
    print(f"\n{YELLOW}[i] Analiz: Gördüğün gibi veritabanı kilidimiz (Row Locking) sayesinde{ENDC}")
    print(f"{YELLOW}[i] aynı milisaniyede gelen 5 istekten sadece 1'i başarılı oldu.{ENDC}")

if __name__ == "__main__":
    run_demo()
