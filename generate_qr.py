"""
生成二维码脚本
==============
用法: python generate_qr.py <你的Streamlit Cloud网址>

示例: python generate_qr.py https://grating-sim.streamlit.app

运行后会在当前目录生成 qr_code.png，打印出来或发群里即可扫码访问。
"""

import sys
import qrcode

# ---- 默认 URL（部署后替换为你的实际地址）----
DEFAULT_URL = "https://grating-sim.streamlit.app"

if len(sys.argv) > 1:
    url = sys.argv[1]
else:
    url = DEFAULT_URL
    print(f"未指定 URL，使用默认地址: {url}")
    print("如需修改: python generate_qr.py <你的网址>\n")

# ---- 生成二维码 ----
qr = qrcode.QRCode(
    version=1,
    error_correction=qrcode.constants.ERROR_CORRECT_H,  # 高纠错，允许遮挡 logo
    box_size=12,
    border=2,
)
qr.add_data(url)
qr.make(fit=True)

img = qr.make_image(fill_color="black", back_color="white")
img.save("qr_code.png")

print(f"✅ 二维码已生成: qr_code.png")
print(f"📱 扫描后将跳转至: {url}")
print(f"\n提示: 将 qr_code.png 打印出来或分享到微信群，用手机扫一扫即可打开实验模拟。")
