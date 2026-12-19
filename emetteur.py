import cv2
import socket
import struct

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

HOST = '192.168.1.32'
PORT = 9999
DESTINATION = (HOST, PORT)
CHUNK_SIZE = 1400

cap = cv2.VideoCapture(0)

frame_id = 0

while True:
    ret, frame = cap.read()

    if not ret: break

    frame = cv2.resize(frame, (640, 480))

    success, encoded = cv2.imencode(
    '.jpg',
    frame,
    [cv2.IMWRITE_JPEG_QUALITY, 60]
    )
    
    if not success: continue

    data = encoded.tobytes()

    chunks = [
        data[i:i + CHUNK_SIZE] 
        for i in range(0, len(data), CHUNK_SIZE)
    ]

    total_chunks = len(chunks)

    for index, chunk in enumerate(chunks):
        header = struct.pack('!IHH', frame_id, index, total_chunks)
        paquet = header + chunk

        sock.sendto(paquet, DESTINATION)

    frame_id += 1

    cv2.imshow('live_streaming', frame)
    print(f'image {frame_id} envoyee avec success!')

    if cv2.waitKey(1) & 0xFF == ord('q'): break


cap.release()
sock.close()
cv2.destroyAllWindows()