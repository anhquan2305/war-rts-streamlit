# 1v1 Online & Luyện Tập (GitHub + Streamlit)

Bộ file phụ để giữ nguyên bản Chiến dịch hiện tại của bạn, đồng thời bổ sung:
- **Luyện tập (Sandbox):** tắt/bật Fog, bơm vàng, hồi máu nhà chính, Free Spawn, xóa quân địch.
- **1v1 Online (2 máy khác nhau):** đồng bộ lệnh (`spawn`, `move`, `reset`) theo mã phòng qua WebSocket relay.

## Cấu trúc file
- `app_pvp.py`: giao diện Streamlit + Canvas cho 1v1 Online và Luyện tập.
- `pvp_relay.py`: WebSocket room relay (deploy lên Render / Railway / Fly.io để lấy URL `wss://...`).

## Cách chạy thử cục bộ
1. `pip install streamlit websockets`
2. Terminal 1: `python pvp_relay.py`
3. Terminal 2: `streamlit run app_pvp.py`
4. Mở 2 tab/2 máy, nhập cùng **Mã phòng 1v1**, 1 bên chọn **Phe Xanh**, bên kia chọn **Phe Đỏ**.

## Deploy lên GitHub + 2 máy khác mạng
1. Push `app_pvp.py` và `pvp_relay.py` lên repo GitHub.
2. Deploy `pvp_relay.py` làm Web Service (Render/Railway/Fly.io) để có địa chỉ `wss://<ten-service>.onrender.com`.
3. Deploy `app_pvp.py` trên Streamlit Community Cloud (hoặc chạy local), dán URL `wss://...` vào ô **URL Relay WebSocket**.
