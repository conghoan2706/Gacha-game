document.addEventListener('DOMContentLoaded', () => {
    // ---- BIẾN LƯU TRẠNG THÁI GACHA PHÍA CLIENT ----
    let trangThaiGacha = {
        "pity_5_sao": 0,
        "pity_4_sao": 0,
        "duoc_bao_dam": false
    };

    // ---- LẤY CÁC THÀNH PHẦN TỪ HTML ----
    const roll1Btn = document.getElementById('roll-1-btn');
    const roll10Btn = document.getElementById('roll-10-btn');
    const ketQuaDiv = document.getElementById('ket-qua');
    const pity5SaoSpan = document.getElementById('pity-5-sao');
    const baoDamSpan = document.getElementById('bao-dam');

    // ---- GÁN SỰ KIỆN CHO CÁC NÚT BẤM ----
    roll1Btn.addEventListener('click', () => thucHienQuay(1));
    roll10Btn.addEventListener('click', () => thucHienQuay(10));

    // ---- HÀM GIAO TIẾP VỚI BACKEND ----
    async function thucHienQuay(soLan) {
        // Vô hiệu hóa nút bấm để tránh người dùng click liên tục
        roll1Btn.disabled = true;
        roll10Btn.disabled = true;
        ketQuaDiv.innerHTML = '<p>Đang quay, vui lòng chờ...</p>';

        let lichSuQuay = [];
        for (let i = 0; i < soLan; i++) {
            try {
                const response = await fetch('/api/roll', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(trangThaiGacha) // Gửi trạng thái hiện tại lên server
                });

                if (!response.ok) {
                    throw new Error('Lỗi mạng hoặc server');
                }

                const data = await response.json();
                trangThaiGacha = data.trang_thai_moi; // Cập nhật trạng thái mới nhất từ server
                lichSuQuay.push(data.ket_qua);

            } catch (error) {
                console.error("Đã có lỗi xảy ra:", error);
                ketQuaDiv.innerHTML = '<p style="color: red;">Không thể kết nối tới server!</p>';
                break; // Dừng vòng lặp nếu có lỗi
            }
        }
        
        hienThiKetQua(lichSuQuay);
        capNhatGiaoDienTrangThai();

        // Bật lại nút bấm
        roll1Btn.disabled = false;
        roll10Btn.disabled = false;
    }

    // ---- CÁC HÀM CẬP NHẬT GIAO DIỆN ----
    function hienThiKetQua(danhSach) {
        ketQuaDiv.innerHTML = ''; // Xóa kết quả cũ
        
        // Sắp xếp để vật phẩm hiếm hiển thị trước
        danhSach.sort((a, b) => b.do_hiem - a.do_hiem);

        danhSach.forEach(item => {
            const itemDiv = document.createElement('div');
            itemDiv.classList.add('result-item');
            
            let html = '';
            if (item.do_hiem === 5) {
                itemDiv.classList.add('rarity-5');
                html = `⭐⭐⭐⭐⭐ <strong>${item.ten}</strong> (${item.van_menh} - ${item.nguyen_to})`;
            } else if (item.do_hiem === 4) {
                itemDiv.classList.add('rarity-4');
                html = `⭐⭐⭐⭐ ${item.ten}`;
            } else {
                itemDiv.classList.add('rarity-3');
                html = `⭐⭐⭐ ${item.ten}`;
            }
            itemDiv.innerHTML = html;
            ketQuaDiv.appendChild(itemDiv);
        });
    }

    function capNhatGiaoDienTrangThai() {
        pity5SaoSpan.textContent = trangThaiGacha.pity_5_sao;
        baoDamSpan.textContent = trangThaiGacha.duoc_bao_dam ? 'Có' : 'Không';
        if (trangThaiGacha.duoc_bao_dam) {
            baoDamSpan.style.color = 'lime';
        } else {
            baoDamSpan.style.color = 'white';
        }
    }
});