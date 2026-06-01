import paho.mqtt.client as mqtt
import json
import time
import multiprocessing
import uuid
import ssl
import os
import gc
import ctypes
import psutil
import random
import warnings
from datetime import datetime

try:
    from pystyle import Colors, Colorate, Box, Center
    HAS_PYSTYLE = True
except ImportError:
    HAS_PYSTYLE = False

warnings.filterwarnings("ignore")

COLOR_SUCCESS = "\033[92m"
COLOR_ERROR = "\033[91m"
COLOR_WARNING = "\033[93m"
COLOR_INFO = "\033[96m"
COLOR_RESET = "\033[0m"

running = multiprocessing.Value('b', True)
tasks = []
task_counter = 0
current_delay = 15
lock = multiprocessing.Lock()

UA_KIWI = [
    "Mozilla/5.0 (Linux; Android 11; RMX2185) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.6167.140 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 12; Redmi Note 11) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.6099.129 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 13; Pixel 6a) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.6261.68 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 14; CPH2481) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.6312.86 Mobile Safari/537.36",
]

UA_VIA = [
    "Mozilla/5.0 (Linux; Android 10; Redmi Note 8) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/108.0.0.0 Mobile Safari/537.36 Via/4.8.2",
    "Mozilla/5.0 (Linux; Android 11; V2109) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/112.0.5615.138 Mobile Safari/537.36 Via/4.9.0",
    "Mozilla/5.0 (Linux; Android 13; TECNO POVA 5) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/114.0.5735.134 Mobile Safari/537.36 Via/5.0.1",
    "Mozilla/5.0 (Linux; Android 12; Infinix X6710) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/115.0.5790.138 Mobile Safari/537.36 Via/5.2.0",
]

GLOBAL_UAS = UA_KIWI + UA_VIA + [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36"
]

def get_random_ua():
    return random.choice(GLOBAL_UAS)

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_banner():
    clear_screen()
    
    banner_content = """
    ⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⡄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣾⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⣿⣿⠃⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⣾⣿⣿⣇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⣴⠖⠂⠀⠀⠀⠀⠀
⠈⠙⢶⣄⠀⠀⠀⠀⠀⠀⠀⣠⡶⠋⠁⠀⠀⠀⠀⠀⠀⠀⣀⣤⣶⣿⣿⣿⣿⣿⣿⣷⣤⣀⠀⠀⠀⠀⠀⣀⣤⣶⠟⠉⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠙⢷⣤⣀⣀⣴⣶⣿⠟⠀⠀⠀⠀⠀⠀⠀⠀⠒⠛⠋⠉⠉⠉⠉⠉⠉⠛⠛⠻⣿⣿⣿⣿⣿⣿⣿⣿⡿⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠻⣿⣿⣿⣿⠃⠀⠀⠀⠀⠀⣠⠂⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⢿⣿⣿⣿⣿⣿⠃⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠹⣿⣿⡇⠀⠀⠀⠀⣀⡞⠁⠀⠀⠀⠀⢀⣀⣀⣀⣀⣀⣀⡀⠀⠀⠀⠀⠀⠀⠹⣿⣿⣿⠏⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⢹⣿⣷⡀⠀⣠⣶⠏⠀⠀⠀⣀⣴⣾⣿⣿⣿⣿⣿⣿⣿⣿⣿⣦⡀⠀⠀⠀⠀⢹⣿⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⢻⣿⡇⢰⣿⡏⠀⠀⠀⣴⣿⣿⣿⣿⠟⠛⠛⠛⠛⠿⣿⣿⣿⣿⣦⠀⠀⠀⠀⢻⣿⣆⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠈⣿⣧⣿⣿⠀⠀⠀⢰⣿⣿⡿⠋⠀⠀⠀⠀⠀⠀⠀⠈⠻⣿⣿⣿⣇⠀⠀⠀⠘⣿⣿⣷⣤⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⢠⠀⠀⠀⠀⣿⣿⣿⡟⠀⠀⠀⣿⣿⡿⠀⠀⣴⡶⠿⢿⣿⣦⡀⠀⠀⢹⣿⣿⣿⠀⠀⠀⠀⣿⣿⣿⣿⣿⣷⣶⣶⣦⣤⣤⣤⠤⠄
⠀⠀⠀⠀⢸⡀⠀⠀⠀⣿⣿⣿⡇⠀⠀⠀⣿⣿⡅⠀⢸⣏⠀⠀⠀⢻⣿⡇⠀⠀⢸⣿⣿⣿⠀⠀⠀⠀⣿⣿⣿⣿⡿⠿⠟⠛⠛⠋⠉⠀⠀⠀
⠀⠀⠀⠀⣿⣧⠀⠀⠀⣿⣿⣿⣇⠀⠀⠀⠹⣿⣷⡀⠀⠙⠙⠂⠀⢸⣿⠇⠀⠀⣼⣿⣿⠃⠀⠀⠀⢀⣿⡿⠛⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⣿⣿⠀⠀⠀⢸⣿⣿⣿⣄⠀⠀⠀⠙⢿⣿⣶⣤⣤⣤⣴⡿⠋⠀⠀⣰⣿⣿⠏⠀⠀⠀⠀⣼⡿⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⣿⣿⡆⠀⠀⠈⢿⣿⣿⣿⣦⠀⠀⠀⠀⠉⠙⠛⠛⠉⠁⠀⠀⣠⣾⣿⣿⠋⠀⠀⠀⢀⣾⣿⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⢹⣿⣿⡀⠀⠀⠀⠻⣿⣿⣿⣷⣦⣀⣀⠀⠀⠀⠀⠀⣀⣤⣾⣿⡿⠋⠁⠀⠀⢀⣴⣿⣿⣿⣇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⢻⣿⣷⡀⠀⠀⠀⠈⠻⢿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠟⠋⠀⠀⠀⢀⣴⠿⠋⠉⠻⣿⣿⣄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠻⣿⣷⣦⣀⠀⠀⠀⠀⠈⠉⠛⠻⠿⠟⠛⠛⠛⠉⠀⠀⠀⠀⠀⠠⠋⠀⠀⠀⠀⠀⠀⠙⢿⣦⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠙⣿⣿⣿⣿⣶⣤⣀⣀⠀⠀⠀⠀⠀⠀⣀⣠⣤⡶⠛⠉⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⢷⡄⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠘⣿⣿⣿⣿⣿⣿⣿⣿⣿⡿⠿⠿⠛⠛⠉⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢻⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⣿⣿⣿⣿⡿⠛⠉⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⣸⣿⣿⠟⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⢠⣿⡿⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⢠⣿⠏⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⢀⠞⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀Xuan Thang 
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀T5 MQTT⠀⠀⠀⠀

    """
    
    if HAS_PYSTYLE:
        boxed_banner = Box.DoubleCube(Center.Center(banner_content))
        print(Colorate.Horizontal(Colors.rainbow, boxed_banner))
        print(Colorate.Vertical(Colors.green_to_cyan, Center.XCenter("─" * 50)))
        print(Colorate.Horizontal(Colors.yellow_to_red, Center.XCenter("Go 'help' de xem lenh")))
    else:
        print(banner_content)
        print("=" * 60)
        print("MQTT SPAM TOOL v3.0 - Dev: Dinh Xuan Thang")
        print("=" * 60)

def log(message, status='+'):
    if HAS_PYSTYLE:
        if status == '+':
            print(Colorate.Horizontal(Colors.green, f"[{status}] {message}"))
        elif status == '-':
            print(Colorate.Horizontal(Colors.red, f"[{status}] {message}"))
        elif status == '!':
            print(Colorate.Horizontal(Colors.yellow, f"[{status}] {message}"))
        else:
            print(Colorate.Horizontal(Colors.cyan, f"[*] {message}"))
    else:
        if status == '+':
            print(f"{COLOR_SUCCESS}[{status}] {message}{COLOR_RESET}")
        elif status == '-':
            print(f"{COLOR_ERROR}[{status}] {message}{COLOR_RESET}")
        elif status == '!':
            print(f"{COLOR_WARNING}[{status}] {message}{COLOR_RESET}")
        else:
            print(f"{COLOR_INFO}[*] {message}{COLOR_RESET}")

def get_token(cookie):
    parts = cookie.split(';')
    c_user = None
    xs = None
    for part in parts:
        part = part.strip()
        if part.startswith('c_user='):
            c_user = part.split('=')[1]
        elif part.startswith('xs='):
            xs = part.split('=')[1]
    return f"{c_user}|{xs}" if c_user and xs else cookie

def worker_process(task_id, cookie, idbox_list, message, delay, running_flag):
    try:
        token = get_token(cookie)
        client_id = f"mqttwsclient_{uuid.uuid4().hex[:8]}"
        client = mqtt.Client(
            client_id=client_id,
            transport="websockets",
            protocol=mqtt.MQTTv31
        )
        
        username_data = {
            "u": token.split('|')[0] if '|' in token else token,
            "s": 1,
            "chat_on": True,
            "fg": True,
            "d": str(uuid.uuid4()),
            "ct": "websocket",
            "mqtt_sid": "",
            "aid": 219994525426954,
            "st": [],
            "pm": [],
            "cp": 3,
            "ecp": 10,
            "pack": []
        }
        
        client.username_pw_set(
            username=json.dumps(username_data, separators=(",", ":")),
            password=""
        )
        
        client.tls_set(cert_reqs=ssl.CERT_NONE)
        client.tls_insecure_set(True)
        
        ua = get_random_ua()
        
        client.ws_set_options(path="/chat", headers={
            "Cookie": cookie,
            "Origin": "https://www.facebook.com",
            "User-Agent": ua
        })
        
        client.connect("edge-chat.facebook.com", 443, 60)
        client.loop_start()
        time.sleep(2)
        
        success = 0
        fail = 0
        
        while running_flag.value:
            try:
                msg_id = str(int(time.time() * 1000))
                
                payload = {
                    "body": message,
                    "msgid": msg_id,
                    "sender_fbid": token.split('|')[0] if '|' in token else token,
                    "to": idbox_list,
                    "offline_threading_id": msg_id
                }
                
                result = client.publish(
                    "/send_message2",
                    json.dumps(payload, separators=(",", ":")),
                    qos=1
                )
                
                if result.rc == mqtt.MQTT_ERR_SUCCESS:
                    success += 1
                    print(f"[+] Task {task_id} -> {idbox_list[:15]}... OK:{success} FAIL:{fail}")
                else:
                    fail += 1
                    print(f"[-] Task {task_id} -> {idbox_list[:15]}... OK:{success} FAIL:{fail}")
                
                time.sleep(delay)
                
            except Exception as e:
                fail += 1
                print(f"[!] Task {task_id} Loi: {e}")
                time.sleep(delay)
        
        client.loop_stop()
        client.disconnect()
        
    except Exception as e:
        print(f"[!] Task {task_id} Khong the ket noi: {e}")

class Task:
    def __init__(self, task_id, cookie, idbox_list, message, delay):
        self.task_id = task_id
        self.cookie = cookie
        self.idbox_list = idbox_list
        self.message = message
        self.delay = delay
        self.process = None
        self.running = multiprocessing.Value('b', True)
        
    def start(self):
        self.process = multiprocessing.Process(
            target=worker_process,
            args=(self.task_id, self.cookie, self.idbox_list, self.message, self.delay, self.running)
        )
        self.process.daemon = True
        self.process.start()
        log(f"Task {self.task_id} Da khoi dong - Box: {self.idbox_list} - Delay: {self.delay}s", '+')
    
    def stop(self):
        self.running.value = False
        if self.process:
            self.process.terminate()
            self.process.join(timeout=2)
        log(f"Task {self.task_id} Da dung", '*')

def clean_ram():
    while True:
        try:
            gc.collect()
            try:
                ctypes.CDLL("libc.so.6").malloc_trim(0)
            except:
                pass
            try:
                os.system('sync 2>/dev/null')
                with open('/proc/sys/vm/drop_caches', 'w') as f:
                    f.write('3')
            except:
                pass
            process = psutil.Process()
            memory = process.memory_info().rss / 1024 / 1024
            log(f"RAM usage: {memory:.2f} MB", '*')
            time.sleep(300)
        except:
            time.sleep(60)

def add_multiple_tasks():
    global task_counter, tasks
    
    log("NHAP TASK BAN DAU", '*')
    log("Nhap cookie, idbox, file, delay (nhap 'done' de ket thuc)", '*')
    print("="*50)
    
    while True:
        print(f"\n--- TASK {task_counter + 1} ---")
        
        cookie = input("Cookie: ").strip()
        if cookie.lower() == 'done':
            break
        if not cookie or not get_token(cookie):
            log("Cookie khong hop le!", '-')
            continue
        
        idbox_list = input("ID Box: ").strip()
        if not idbox_list:
            log("ID Box khong hop le!", '-')
            continue
        
        file_path = input("File tin nhan: ").strip()
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                message = f.read().strip()
            if not message:
                log("File khong co noi dung!", '-')
                continue
        except Exception as e:
            log(f"Loi doc file: {e}", '-')
            continue
        
        try:
            delay = float(input("Delay (giay, mac dinh 15): ").strip())
            delay = max(0.5, delay)
        except:
            delay = 15
        
        task_counter += 1
        task = Task(task_counter, cookie, idbox_list, message, delay)
        task.start()
        tasks.append(task)
        log(f"Da them Task {task_counter}", '+')

def add_single_task():
    global tasks, task_counter, current_delay
    
    print("\n" + "="*50)
    print("THEM TASK MOI")
    print("="*50)
    
    cookie = input("Nhap Cookie: ").strip()
    if not cookie or not get_token(cookie):
        log("Cookie khong hop le!", '-')
        return
    
    idbox_list = input("Nhap ID Box: ").strip()
    if not idbox_list:
        log("Khong co ID Box", '-')
        return
    
    file_path = input("Nhap file txt: ").strip()
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            message = f.read().strip()
        if not message:
            log("File khong co noi dung", '-')
            return
    except Exception as e:
        log(f"Loi doc file: {e}", '-')
        return
    
    try:
        delay_input = float(input("Nhap delay (giay): ").strip())
        delay = max(0.5, delay_input)
    except:
        delay = current_delay
    
    task_counter += 1
    task = Task(task_counter, cookie, idbox_list, message, delay)
    task.start()
    tasks.append(task)
    log(f"Da them Task {task_counter}", '+')

def stop_task():
    global tasks
    if not tasks:
        log("Khong co task nao dang chay", '!')
        return
    
    print(f"\nDanh sach task:")
    for i, task in enumerate(tasks):
        status = "DANG CHAY" if task.running.value else "DA DUNG"
        print(f"{i+1}. Task {task.task_id} - Box: {task.idbox_list} - Delay: {task.delay}s - {status}")
    
    try:
        choice = int(input("Chon task de dung (nhap so): ")) - 1
        if 0 <= choice < len(tasks):
            task = tasks[choice]
            task.stop()
            log(f"Da dung Task {task.task_id}", '+')
            tasks.pop(choice)
        else:
            log("Lua chon khong hop le", '-')
    except:
        log("Lua chon khong hop le", '-')

def list_tasks():
    if not tasks:
        log("Khong co task nao dang chay", '!')
        return
    
    print("\n" + "="*70)
    print("DANH SACH TASK")
    print("="*70)
    for i, task in enumerate(tasks):
        status = "DANG CHAY" if task.running.value else "DA DUNG"
        print(f"{i+1}. Task {task.task_id} | Box: {task.idbox_list} | Delay: {task.delay}s | {status}")
    print("="*70)

def stop_all():
    global tasks
    log("Dang dung tat ca task...", '!')
    for task in tasks:
        task.stop()
    tasks.clear()
    log("Da dung tat ca", '+')

def set_delay():
    global current_delay
    try:
        val = float(input("Nhap delay moi (giay): ").strip())
        current_delay = max(0.5, val)
        for task in tasks:
            task.delay = current_delay
        log(f"Da doi delay thanh {current_delay} giay cho tat ca task", '+')
    except:
        log("Delay khong hop le", '-')

def show_help():
    print(f"""
{'='*50}
DANH SACH LENH
{'='*50}

add      - Them task moi
stop     - Dung 1 task theo so thu tu
list     - Hien thi danh sach task dang chay
delay    - Thay doi delay cho tat ca task
stopall  - Dung tat ca task
help     - Hien thi tro giup nay
exit     - Thoat chuong trinh

{'='*50}
    """)

def main():
    clear_screen()
    print_banner()
    global running, tasks, current_delay
    
    ram_process = multiprocessing.Process(target=clean_ram)
    ram_process.daemon = True
    ram_process.start()
    
    log("CHUONG TRINH GUI TIN NHAN FACEBOOK", '*')
    print("Go 'help' de xem danh sach lenh")
    print("="*50)
    
    add_multiple_tasks()
    
    log(f"Da khoi dong xong. Nhap lenh de dieu khien (go help de xem lenh)", '*')
    
    while running.value:
        try:
            cmd = input("\n[CMD] > ").strip().lower()
            
            if cmd == 'add':
                add_single_task()
            elif cmd == 'stop':
                stop_task()
            elif cmd == 'list':
                list_tasks()
            elif cmd == 'delay':
                set_delay()
            elif cmd == 'stopall':
                stop_all()
            elif cmd == 'help':
                show_help()
            elif cmd == 'exit':
                stop_all()
                running.value = False
                break
            elif cmd == '':
                continue
            else:
                log("Lenh khong hop le. Go 'help' de xem danh sach lenh", '!')
                
        except KeyboardInterrupt:
            stop_all()
            break
        except Exception as e:
            log(f"Loi: {e}", '-')
    
    print("\nCam on da su dung tool!")

if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()