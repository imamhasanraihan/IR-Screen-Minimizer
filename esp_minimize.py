import serial
import time
import sys
import platform
import pyautogui

# SETTINGS
PORT = None     # e.g. "COM3" on Windows or "/dev/ttyUSB0" on Linux; if None, will try auto-detect
BAUD = 115200
MSG = "OBSTACLE"

def find_port():
    import serial.tools.list_ports
    ports = list(serial.tools.list_ports.comports())
    if not ports:
        return None
    # Heuristic: choose a port that looks like an USB-serial device
    for p in ports:
        name = p.device
        if 'USB' in str(p) or 'CP210' in str(p) or 'CH340' in str(p) or 'Silicon' in str(p):
            return name
    return ports[0].device

def minimize_all():
    osname = platform.system()
    try:
        if osname == "Windows":
            # Windows: Win + D
            pyautogui.hotkey('win', 'd')
        elif osname == "Darwin":  # macOS
            # macOS: Show Desktop default is Fn-F11 on some machines; use command+option+m as fallback (may vary)
            # Here we use command+option+m which typically minimizes windows of current app; macOS shortcuts vary.
            pyautogui.hotkey('command', 'option', 'm')
        else:
            # Linux: use Super(Windows) + D (works in many DEs), fallback to Ctrl+Alt+D on some
            try:
                pyautogui.hotkey('win', 'd')  # try Super+D
            except Exception:
                pyautogui.hotkey('ctrl', 'alt', 'd')
    except Exception as e:
        print("Failed to simulate keypress:", e)

def main():
    global PORT
    if PORT is None:
        print("Auto-detecting serial port...")
        PORT = find_port()
    if PORT is None:
        print("No serial ports found. Connect NodeMCU and try again.")
        sys.exit(1)
    print(f"Opening serial port {PORT} @ {BAUD}")
    try:
        ser = serial.Serial(PORT, BAUD, timeout=1)
    except Exception as e:
        print("Could not open port:", e)
        sys.exit(1)

    time.sleep(1.0)
    print("Listening for OBSTACLE messages... (Ctrl-C to stop)")
    try:
        while True:
            try:
                line = ser.readline().decode('utf-8', errors='ignore').strip()
            except Exception as e:
                line = ""
            if line:
                print("Received:", line)
            if line.upper() == MSG:
                print("Obstacle detected -> minimizing all windows")
                minimize_all()
                # small delay to avoid repeats; NodeMCU also debounces
                time.sleep(0.7)
    except KeyboardInterrupt:
        print("Stopping.")
    finally:
        ser.close()

if __name__ == "__main__":
    main()
