"""
Module tính toán BD-Rate (Bjontegaard Delta Bitrate) và BD-PSNR (Bjontegaard Delta PSNR)
theo chuẩn quốc tế ITU-T SG16 Q.6 VCEG-M33 và khuyến nghị JVET (PCHIP interpolation).

Ý nghĩa:
- BD-Rate (%): Đo lường tỷ lệ phần trăm bitrate tiết kiệm (nếu âm) hoặc tăng (nếu dương)
  của bộ mã hóa Test so với bộ mã hóa Anchor ở cùng mức chất lượng khách quan (PSNR).
- BD-PSNR (dB): Đo lường mức cải thiện chất lượng PSNR (dB) ở cùng mức bitrate.
"""

import numpy as np
from scipy.interpolate import PchipInterpolator
import argparse
import sys

def calc_bd_rate(r1, d1, r2, d2, method='pchip'):
    """
    Tính BD-Rate (%) giữa Anchor (r1, d1) và Test (r2, d2).
    - r1, r2: Mảng bitrate (kbps) tại các mức QP (thường là QP 22, 27, 32, 37).
    - d1, d2: Mảng distortion (PSNR Y tính bằng dB) tương ứng.
    - method: 'pchip' (khuyến nghị JVET) hoặc 'poly' (đa thức bậc 3 VCEG-M33 cổ điển).
    """
    r1, d1 = np.asarray(r1, dtype=float), np.asarray(d1, dtype=float)
    r2, d2 = np.asarray(r2, dtype=float), np.asarray(d2, dtype=float)

    if len(r1) < 2 or len(r2) < 2 or len(r1) != len(d1) or len(r2) != len(d2):
        return 0.0

    # Lọc bỏ giá trị không hợp lệ (PSNR vô hạn hoặc bitrate <= 0)
    valid1 = (r1 > 0) & np.isfinite(d1) & (d1 < 100.0)
    valid2 = (r2 > 0) & np.isfinite(d2) & (d2 < 100.0)
    r1, d1 = r1[valid1], d1[valid1]
    r2, d2 = r2[valid2], d2[valid2]

    if len(r1) < 2 or len(r2) < 2:
        return 0.0

    # Sắp xếp theo PSNR tăng dần
    idx1 = np.argsort(d1)
    d1, r1 = d1[idx1], r1[idx1]
    idx2 = np.argsort(d2)
    d2, r2 = d2[idx2], r2[idx2]

    lr1 = np.log10(r1)
    lr2 = np.log10(r2)

    min_d = max(np.min(d1), np.min(d2))
    max_d = min(np.max(d1), np.max(d2))

    if min_d >= max_d:
        return 0.0

    if method == 'poly':
        deg = min(3, len(d1) - 1, len(d2) - 1)
        p1 = np.polyfit(d1, lr1, deg)
        p2 = np.polyfit(d2, lr2, deg)
        P1 = np.polyint(p1)
        P2 = np.polyint(p2)
        int1 = np.polyval(P1, max_d) - np.polyval(P1, min_d)
        int2 = np.polyval(P2, max_d) - np.polyval(P2, min_d)
    else:  # 'pchip'
        f1 = PchipInterpolator(d1, lr1)
        f2 = PchipInterpolator(d2, lr2)
        int1 = f1.integrate(min_d, max_d)
        int2 = f2.integrate(min_d, max_d)

    avg_diff = (int2 - int1) / (max_d - min_d)
    bd_rate = (10.0 ** avg_diff - 1.0) * 100.0
    return float(bd_rate)

def calc_bd_psnr(r1, d1, r2, d2, method='pchip'):
    """
    Tính BD-PSNR (dB) giữa Anchor (r1, d1) và Test (r2, d2).
    """
    r1, d1 = np.asarray(r1, dtype=float), np.asarray(d1, dtype=float)
    r2, d2 = np.asarray(r2, dtype=float), np.asarray(d2, dtype=float)

    if len(r1) < 2 or len(r2) < 2 or len(r1) != len(d1) or len(r2) != len(d2):
        return 0.0

    valid1 = (r1 > 0) & np.isfinite(d1) & (d1 < 100.0)
    valid2 = (r2 > 0) & np.isfinite(d2) & (d2 < 100.0)
    r1, d1 = r1[valid1], d1[valid1]
    r2, d2 = r2[valid2], d2[valid2]

    if len(r1) < 2 or len(r2) < 2:
        return 0.0

    idx1 = np.argsort(r1)
    d1, r1 = d1[idx1], r1[idx1]
    idx2 = np.argsort(r2)
    d2, r2 = d2[idx2], r2[idx2]

    lr1 = np.log10(r1)
    lr2 = np.log10(r2)

    min_r = max(np.min(lr1), np.min(lr2))
    max_r = min(np.max(lr1), np.max(lr2))

    if min_r >= max_r:
        return 0.0

    if method == 'poly':
        deg = min(3, len(lr1) - 1, len(lr2) - 1)
        p1 = np.polyfit(lr1, d1, deg)
        p2 = np.polyfit(lr2, d2, deg)
        P1 = np.polyint(p1)
        P2 = np.polyint(p2)
        int1 = np.polyval(P1, max_r) - np.polyval(P1, min_r)
        int2 = np.polyval(P2, max_r) - np.polyval(P2, min_r)
    else:  # 'pchip'
        f1 = PchipInterpolator(lr1, d1)
        f2 = PchipInterpolator(lr2, d2)
        int1 = f1.integrate(min_r, max_r)
        int2 = f2.integrate(min_r, max_r)

    bd_psnr = (int2 - int1) / (max_r - min_r)
    return float(bd_psnr)

if __name__ == '__main__':
    # Test vector chuẩn ITU-T VCEG-M33
    R1 = [286.1, 488.7, 856.3, 1493.5]
    PSNR1 = [31.57, 33.15, 34.82, 36.63]
    R2 = [260.2, 440.5, 770.1, 1340.2]
    PSNR2 = [31.62, 33.25, 34.90, 36.70]

    bdr_pchip = calc_bd_rate(R1, PSNR1, R2, PSNR2, method='pchip')
    bdp_pchip = calc_bd_psnr(R1, PSNR1, R2, PSNR2, method='pchip')
    bdr_poly = calc_bd_rate(R1, PSNR1, R2, PSNR2, method='poly')
    bdp_poly = calc_bd_psnr(R1, PSNR1, R2, PSNR2, method='poly')

    print("=" * 60)
    print("KIỂM TRA CHUẨN THUẬT TOÁN BJONTEGAARD (BD-METRICS)")
    print("=" * 60)
    print(f"Phương pháp JVET (PCHIP) : BD-Rate = {bdr_pchip:+.2f}%, BD-PSNR = {bdp_pchip:+.3f} dB")
    print(f"Phương pháp VCEG (Poly3) : BD-Rate = {bdr_poly:+.2f}%, BD-PSNR = {bdp_poly:+.3f} dB")
    print("=" * 60)
