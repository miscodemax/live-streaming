import cv2
import socket

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

HOST = '192.18.1.6'
PORT = 9999
DESTINATION = (HOST, PORT)

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()

    if not ret: break

    cv2.imshow('live_streaming', frame)

    success, encoded = cv2.imencode('.jpg', frame)

    if not success: continue

    data = encoded.tobytes()

    sock.sendto(data, DESTINATION)
    

    if cv2.waitKey(1) & 0xFF == ord('q'): break

cap.release()
cv2.destroyAllWindows()