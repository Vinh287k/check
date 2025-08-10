import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

# Cấu hình
PROXY_URL = "https://raw.githubusercontent.com/BreakingTechFr/Proxy_Free/main/proxies/http.txt"
CHECK_URL = "https://httpbin.org/ip"
TIMEOUT = 2
MAX_WORKERS = 100  # Số luồng check song song
OUTPUT_FILE = "alive_proxies.txt"

def get_proxy_list():
    """Tải danh sách proxy từ URL"""
    try:
        print("[*] Đang tải danh sách proxy...")
        resp = requests.get(PROXY_URL, timeout=5)
        resp.raise_for_status()
        proxies = [p.strip() for p in resp.text.splitlines() if p.strip()]
        print(f"[*] Tải thành công {len(proxies)} proxy.")
        return proxies
    except Exception as e:
        print(f"[!] Lỗi tải proxy: {e}")
        return []

def check_proxy(proxy):
    """Kiểm tra proxy có hoạt động không"""
    proxies = {
        "http": f"http://{proxy}",
        "https": f"http://{proxy}",
    }
    try:
        r = requests.get(CHECK_URL, proxies=proxies, timeout=TIMEOUT)
        if r.status_code == 200:
            ip = r.json().get("origin", "")
            return proxy, True, ip
    except:
        pass
    return proxy, False, None

def main():
    proxy_list = get_proxy_list()
    if not proxy_list:
        return
    
    print(f"[*] Bắt đầu kiểm tra {len(proxy_list)} proxy...")
    start_time = time.time()
    alive_proxies = []
    checked = 0

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(check_proxy, proxy): proxy for proxy in proxy_list}

        for future in as_completed(futures):
            proxy, ok, ip = future.result()
            checked += 1
            if ok:
                print(f"[OK] {proxy} - IP: {ip} ({checked}/{len(proxy_list)})")
                alive_proxies.append(proxy)
            else:
                print(f"[Fail] {proxy} ({checked}/{len(proxy_list)})")

    duration = time.time() - start_time
    print(f"\n[+] Tổng proxy hoạt động: {len(alive_proxies)}")
    print(f"[+] Thời gian kiểm tra: {duration:.2f} giây")

    with open(OUTPUT_FILE, "w") as f:
        for proxy in alive_proxies:
            f.write(proxy + "\n")

    print(f"[+] Proxy sống đã lưu vào: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()