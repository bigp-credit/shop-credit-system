import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="ระบบร้านชำ - คนเซ็นต์", layout="wide")

# ส่วนหัวของแอป
st.title("🏪 ระบบบันทึกคนเซ็นต์ & ดอกเบี้ย 10%")
st.write("จัดการยอดค้างชำระพนักงานโรงงาน")

# เชื่อมต่อกับ Google Sheets
conn = st.connection("gsheets", type=GSheetsConnection)

# --- เมนูซ้ายมือ: บันทึกยอดใหม่ ---
with st.sidebar:
    st.header("➕ บันทึกยอดใหม่")
    with st.form("add_form", clear_on_submit=True):
        name = st.text_input("ชื่อ-นามสกุล")
        factory = st.selectbox("โรงงาน", ["โรงงาน A", "โรงงาน B", "โรงงาน C", "อื่นๆ"])
        amount = st.number_input("เงินต้น (บาท)", min_value=0, step=10)
        submit = st.form_submit_button("บันทึก")

    if submit:
        if name and amount > 0:
            interest = amount * 0.10
            total = amount + interest
            date_now = datetime.now().strftime("%d/%m/%Y %H:%M")
            
            new_row = pd.DataFrame([{
                "ชื่อ-นามสกุล": name, "โรงงาน": factory, 
                "เงินต้น": amount, "ดอกเบี้ย10%": interest, 
                "รวมสุทธิ": total, "วันที่": date_now
            }])
            
            df = conn.read()
            updated_df = pd.concat([df, new_row], ignore_index=True)
            conn.update(data=updated_df)
            st.success(f"บันทึกยอดคุณ {name} แล้ว!")
        else:
            st.error("กรุณากรอกข้อมูลให้ครบ")

# --- หน้าจอหลัก: แสดงผลและสรุป ---
try:
    df = conn.read()
except:
    df = pd.DataFrame()

if not df.empty:
    # แสดงสรุปแยกโรงงาน
    st.subheader("📊 จำนวนคนเซ็นต์แยกตามโรงงาน")
    summary = df.groupby("โรงงาน").size().reset_index(name='จำนวนคน (ราย)')
    total_debt = df.groupby("โรงงาน")['รวมสุทธิ'].sum().reset_index(name='ยอดหนี้รวม (บาท)')
    final_summary = pd.merge(summary, total_debt, on='โรงงาน')
    st.table(final_summary)

    # ตารางค้นหาข้อมูล
    st.subheader("📋 รายการทั้งหมด")
    search = st.text_input("ค้นหาชื่อ...")
    if search:
        df = df[df['ชื่อ-นามสกุล'].str.contains(search, na=False)]
    st.dataframe(df, use_container_width=True)
else:
    st.info("ยังไม่มีข้อมูล กรุณาบันทึกรายการแรกที่แถบเมนูด้านซ้าย")
