import socket
import cv2
import numpy as np
import struct
import time

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

HOST = '0.0.0.0'
PORT = 9999


sock.bind((HOST, PORT))
print(f'server en ecoute sur le port {HOST}:{PORT}')

frame = {}
while True:

    paquet, address = sock.recvfrom(65535)

    if len(paquet) < 8:
        continue

    print("Paquet reçu :", address, len(paquet))

    header = paquet[:8]
    chunk = paquet[8:]

    frame_id, index, total_chunks = struct.unpack("!IHH", header)

    if frame_id not in frame: 
        frame[frame_id] = {
            'chunks': {},
            'created_at': time.time()
        }

    current_frame = frame[frame_id][index]

    current_frame['chunks'][index] = chunk

    if len(current_frame['chunks']) == total_chunks:

        data = b"".join(
            current_frame['chunks'][i]
            for i in range(total_chunks)
        )

        encoded = np.frombuffer(data, dtype=np.uint8)

        img = cv2.imdecode(encoded, cv2.IMREAD_COLOR)

        if img is not None: cv2.imshow('diffusion du live', img)
        print(f"image {frame_id} reconstruite")

        del frame[frame_id]

    now = time.time()

    for fid in frame:
        if now - fid['created_at'] == 0.5:
            print(f"Image {fid} abandonnée : fragments manquants")
            del frame[fid]



    if cv2.waitKey(1) == ord('q'): break

sock.close()
cv2.destroyAllWindows



