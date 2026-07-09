import streamlit as st
import pandas as pd

# ฐานข้อมูลเกจบล็อก (Nominal Length : Deviation) อ้างอิงจากใบสอบเทียบของคุณ
gauge_data = {
    # Data from 516-702-10
    125.0: -0.00017, 150.0: 0.00003, 175.0: -0.00014, 200.0: -0.00005,
    250.0: -0.00018, 300.0: -0.00061, 400.0: 0.00010, 500.0: 0.00008,

    # Data from 516-938-10
    0.5: 0.00008, 1.0: 0.00002, 1.0005: 0.00004,
    1.001: 0.00001, 1.002: 0.00001, 1.003: -0.00001, 1.004: 0.00001,
    1.005: 0.00000, 1.006: -0.00001, 1.007: 0.00000, 1.008: -0.00001, 1.009: 0.00000,
    1.01: -0.00003, 1.02: 0.00002, 1.03: 0.00008, 1.04: -0.00001, 1.05: -0.00001,
    1.06: 0.00003, 1.07: 0.00004, 1.08: 0.00002, 1.09: 0.00000, 1.10: 0.03000,
    1.11: 0.06000, 1.12: 0.05000, 1.13: -0.04000, 1.14: 0.02000, 1.15: -0.01000,
    1.16: -0.01000, 1.17: 0.00000, 1.18: 0.00002, 1.19: 0.00000, 1.20: 0.00000,
    1.21: 0.00003, 1.22: 0.00001, 1.23: 0.00002, 1.24: -0.00003, 1.25: -0.00002,
    1.26: -0.00002, 1.27: 0.00001, 1.28: -0.00001, 1.29: 0.00001, 1.30: 0.00000,
    1.31: -0.00002, 1.32: 0.00005, 1.33: 0.00001, 1.34: -0.00003, 1.35: -0.00003,
    1.36: 0.00002, 1.37: -0.00001, 1.38: -0.00001, 1.39: 0.00001, 1.40: 0.00000,
    1.41: 0.00001, 1.42: 0.00007, 1.43: 0.00003, 1.44: -0.00004, 1.45: 0.00001,
    1.46: 0.00000, 1.47: -0.00002, 1.48: 0.00000, 1.49: 0.00001, 1.5: 0.00006,
    2.0: 0.00004, 2.5: 0.00004, 3.0: 0.00005, 3.5: 0.00001, 4.0: -0.00002,
    4.5: 0.00004, 5.0: 0.00004, 5.5: 0.00001, 6.0: -0.00001, 6.5: 0.00002,
    7.0: 0.00006, 7.5: -0.00003, 8.0: 0.00005, 8.5: 0.00003, 9.0: 0.00006,
    9.5: 0.00009, 10.0: 0.00003, 10.5: 0.00006, 11.0: -0.00003, 11.5: 0.00006,
    12.0: 0.00009, 12.5: 0.00007, 13.0: 0.00003, 13.5: 0.00009, 14.0: 0.00010,
    14.5: 0.00007, 15.0: 0.00008, 15.5: -0.00003, 16.0: 0.00002, 16.5: 0.00000,
    17.0: -0.00001, 17.5: 0.00009, 18.0: 0.00001, 18.5: 0.00001, 19.0: 0.00007,
    19.5: 0.00006, 20.0: 0.00004, 20.5: 0.00005, 21.0: 0.00007, 21.5: 0.00005,
    22.0: 0.00006, 22.5: 0.00008, 23.0: 0.00004, 23.5: 0.00006, 24.0: 0.00008,
    24.5: 0.00005, 25.0: -0.00004, 50.0: 0.00007, 75.0: 0.00006, 100.0: 0.00002
}


def calculate_gauge_blocks(target):
    if target <= 0:
        return None
    blocks = sorted(list(gauge_data.keys()), reverse=True)
    selected = []
    rem = round(target, 4)

    # 1. กำจัดทศนิยมตำแหน่งที่ 4 (หลัก 0.0005)
    if round(rem % 0.001, 4) == 0.0005:
        if 1.0005 in blocks and rem >= 1.0005:
            selected.append(1.0005)
            rem = round(rem - 1.0005, 4)

    # 2. กำจัดทศนิยมตำแหน่งที่ 3 (หลัก 0.001)
    d3 = round(rem % 0.01, 3)
    if d3 >= 0.001:
        b = round(1.000 + d3, 3)
        if b in blocks and rem >= b:
            selected.append(b)
            rem = round(rem - b, 4)

    # 3. กำจัดทศนิยมตำแหน่งที่ 2 และ 1 (หลัก 0.01 และ 0.1)
    fraction = round(rem % 1.0, 4)
    if fraction > 0 and rem >= 1.0:
        for b in sorted([c for c in blocks if 1.0 <= c <= 25.0], reverse=True):
            if rem >= b and round((rem - b) % 0.5, 4) == 0:
                selected.append(b)
                rem = round(rem - b, 4)
                break

    # 4. เก็บชิ้นที่เหลือ
    for b in blocks:
        if b not in selected:
            while round(rem - b, 4) >= 0:
                selected.append(b)
                rem = round(rem - b, 4)

    if rem == 0:
        return sorted(selected)
    return None


# --- หน้าเว็บ Streamlit ---
st.set_page_config(page_title="Multi Gauge Block Calculator", layout="centered")

st.title("📏 ระบบคำนวณการหยิบเกจบล็อกแบบหลายช่อง (สูงสุด 5 ค่า)")
st.write("ระบุขนาดระบุที่ต้องการตรวจสอบ (สามารถเว้นช่องเป็น 0.0000 ได้หากต้องการคำนวณไม่ถึง 5 ค่า)")

# สร้างหน้ากากฟอร์มอินพุต 5 ช่องแยกจากกัน
st.subheader("📥 ป้อนข้อมูลขนาดที่ต้องการวัด (มิลลิเมตร)")
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    v1 = st.number_input("ช่องที่ 1", min_value=0.0, step=0.001, format="%.4f", value=30.0)
with col2:
    v2 = st.number_input("ช่องที่ 2", min_value=0.0, step=0.001, format="%.4f", value=0.0)
with col3:
    v3 = st.number_input("ช่องที่ 3", min_value=0.0, step=0.001, format="%.4f", value=0.0)
with col4:
    v4 = st.number_input("ช่องที่ 4", min_value=0.0, step=0.001, format="%.4f", value=0.0)
with col5:
    v5 = st.number_input("ช่องที่ 5", min_value=0.0, step=0.001, format="%.4f", value=0.0)

input_values = [v1, v2, v3, v4, v5]

if st.button("คำนวณทั้งหมด", type="primary"):
    has_input = False

    for idx, target_val in enumerate(input_values, start=1):
        if target_val == 0:
            continue  # ข้ามช่องที่เป็น 0 ไป

        has_input = True
        st.write("---")
        st.markdown(f"### 🎯 ผลลัพธ์ช่องที่ {idx}: ขนาดระบุ `{target_val:.4f}` mm")

        selected_blocks = calculate_gauge_blocks(target_val)

        if selected_blocks:
            st.caption(f"ใช้เกจบล็อกทั้งหมด: {len(selected_blocks)} ชิ้น")

            results = []
            total_deviation = 0.0

            for b in selected_blocks:
                dev = gauge_data[b]
                actual = b + dev
                total_deviation += dev
                results.append({
                    "ขนาดระบุ (Nominal) mm": f"{b:.4f}",
                    "ความเบี่ยงเบน (Deviation) mm": f"{dev:.5f}",
                    "ขนาดจริง (Actual Length) mm": f"{actual:.5f}"
                })

            df = pd.DataFrame(results)
            df.index += 1
            st.table(df)

            # แสดงผลสรุปย่อยของช่องนั้นๆ
            sub_col1, sub_col2 = st.columns(2)
            with sub_col1:
                st.info(f"**📉 ผลรวมความเบี่ยงเบน:** {total_deviation:.5f} mm")
            with sub_col2:
                st.success(f"**🎯 ขนาดจริงรวม:** {target_val + total_deviation:.5f} mm")
        else:
            st.error(f"ช่องที่ {idx}: ไม่สามารถจัดเกจบล็อกให้ได้ขนาดที่ต้องการ โปรดตรวจสอบความถูกต้องของตัวเลข")

    if not has_input:
        st.warning("กรุณากรอกขนาดระบุอย่างน้อย 1 ช่อง (ค่าต้องมากกว่า 0.0000)")

st.write("---")
st.caption("ข้อมูลอ้างอิงฐานข้อมูลใบสอบเทียบ: Certificate 516-702-10 และ 516-938-10")
