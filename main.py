import cv2
from pyzbar import pyzbar
import validators
import requests
import socket
import ssl
from urllib.parse import urlparse
from colorama import Fore, Style

# ==========================
# Sandbox URL Safety Test
# ==========================
def sandbox_test(url):
    print(Fore.MAGENTA + "\n[🧪] Running sandbox test..." + Style.RESET_ALL)

    parsed = urlparse(url)
    domain = parsed.netloc

    # 1. DNS resolution check
    try:
        ip = socket.gethostbyname(domain)
        print(Fore.CYAN + f"[*] Domain resolves to: {ip}" + Style.RESET_ALL)
    except Exception:
        print(Fore.RED + "[!] Domain does not resolve. Possible fake or inactive site." + Style.RESET_ALL)
        return

    # 2. SSL certificate check
    try:
        ctx = ssl.create_default_context()
        with ctx.wrap_socket(socket.socket(), server_hostname=domain) as s:
            s.settimeout(5)
            s.connect((domain, 443))
            cert = s.getpeercert()
            print(Fore.GREEN + f"[+] SSL Certificate Valid for: {cert['subject'][0][0][1]}" + Style.RESET_ALL)
    except Exception:
        print(Fore.YELLOW + "[!] No valid SSL certificate detected (HTTP only or expired)." + Style.RESET_ALL)

    # 3. WHOIS / domain reputation (basic)
    if any(bad in domain for bad in ["phish", "hack", "malware", "fake", "login", "secure-verify"]):
        print(Fore.RED + "[⚠️] Domain name looks suspicious by pattern." + Style.RESET_ALL)
    else:
        print(Fore.GREEN + "[+] Domain name looks clean by pattern." + Style.RESET_ALL)

    # 4. Optional lightweight HEAD request (safe)
    try:
        r = requests.head(url, timeout=5)
        print(Fore.BLUE + f"[+] HEAD request OK. Status: {r.status_code}" + Style.RESET_ALL)
    except Exception:
        print(Fore.RED + "[!] Connection failed (blocked, phishing, or offline)." + Style.RESET_ALL)


# ==========================
# Function: Analyze QR Data
# ==========================
def analyze_qr_data(data):
    print(Fore.GREEN + f"\n[+] QR Code Data: {data}" + Style.RESET_ALL)

    if validators.url(data):
        print(Fore.CYAN + "[*] Detected as a URL. Running sandbox check..." + Style.RESET_ALL)
        sandbox_test(data)
    else:
        print(Fore.YELLOW + "[*] Data is not a URL. Displaying raw content." + Style.RESET_ALL)


# ==========================
# Function: Scan from Image
# ==========================
def scan_qr_from_image(image_path):
    image = cv2.imread(image_path)
    if image is None:
        print(Fore.RED + "[!] Error: Could not open image." + Style.RESET_ALL)
        return

    decoded = pyzbar.decode(image)
    if not decoded:
        print(Fore.YELLOW + "[!] No QR code found in the image." + Style.RESET_ALL)
    else:
        for obj in decoded:
            data = obj.data.decode("utf-8")
            analyze_qr_data(data)


# ==========================
# Function: Scan from Camera
# ==========================
def scan_qr_from_camera():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print(Fore.RED + "[!] Error: Camera not accessible." + Style.RESET_ALL)
        return

    print(Fore.CYAN + "[*] Camera started. Press 'q' to quit." + Style.RESET_ALL)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        decoded = pyzbar.decode(frame)
        for obj in decoded:
            data = obj.data.decode("utf-8")
            analyze_qr_data(data)

        cv2.imshow("QR Code Scanner", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


# ==========================
# Main Program
# ==========================
if __name__ == "__main__":
    print(Fore.MAGENTA + "=== QR Code Threat Analyzer (Sandbox Mode) ===" + Style.RESET_ALL)
    print("1. Scan from image")
    print("2. Scan from camera")

    choice = input("Enter choice (1/2): ")

    if choice == "1":
        image_file = input("Enter QR code image path: ")
        scan_qr_from_image(image_file)
    elif choice == "2":
        scan_qr_from_camera()
    else:
        print(Fore.RED + "[!] Invalid choice." + Style.RESET_ALL)