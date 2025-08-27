
import streamlit as st
import tensorflow as tf
from tensorflow.keras.utils import img_to_array
import numpy as np
from PIL import Image
import datetime

# 🎨 پیکربندی صفحه و استایل
st.set_page_config(page_title="سامانه هوشمند سیب", page_icon="🍎", layout="wide")

st.markdown("""
<style>
body {
    direction: rtl;
    font-family: 'Vazirmatn', sans-serif;
    background: linear-gradient(135deg, #e6f4ea, #cce3d1);
}
.stApp {
    background: transparent;
}
h1, h2, h3, h4, h5 {
    text-align: center;
    font-family: 'Vazirmatn', sans-serif;
}
.card {
    background-color: white;
    padding: 20px;
    border-radius: 15px;
    box-shadow: 0px 4px 12px rgba(0,0,0,0.1);
    margin: 10px 0;
}
.stButton>button {
    background-color: #38a169;
    color: white;
    border-radius: 10px;
    padding: 0.5em 1em;
    font-size: 16px;
}
.sidebar .sidebar-content {
    padding-top: 10px;
}
</style>
""", unsafe_allow_html=True)

# 📌 منوی کناری
menu = st.sidebar.radio("📌 منو", ["📷 تشخیص برگ", "🌱 پایش نهال", "📊 گزارش‌ها", "⚙️ تنظیمات"])

# 🟢 بارگذاری مدل
@st.cache_resource
def load_model():
    # فایل مدل را کنار app.py با نام leaf_model.h5 قرار دهید
    return tf.keras.models.load_model("leaf_model.h5")

model = None
try:
    model = load_model()
    model_input_shape = model.input_shape
except Exception:
    model_input_shape = None

class_labels = ["سیب سالم", "سیب بیمار"]

# 📷 تشخیص برگ
if menu == "📷 تشخیص برگ":
    st.title("🍃 تشخیص بیماری برگ سیب")
    uploaded_file = st.file_uploader("📤 تصویر برگ سیب را بارگذاری کنید:", type=["jpg","jpeg","png"])
    if uploaded_file:
        st.image(uploaded_file, caption="📸 تصویر آپلود شده", use_column_width=True)
        with st.spinner("⏳ در حال پردازش تصویر..."):
            try:
                img = Image.open(uploaded_file).convert("RGB")
                if model_input_shape is not None:
                    target_size = model_input_shape[1:3]
                    img = img.resize(target_size)
                    img_array = img_to_array(img) / 255.0
                    img_array = np.expand_dims(img_array, axis=0)
                    prediction = model.predict(img_array)
                    label = class_labels[np.argmax(prediction)]
                else:
                    label = "مدل یافت نشد - نمونه پیش‌فرض: سیب سالم"
            except Exception as e:
                label = "خطا در پردازش تصویر"
        st.markdown(f"""
        <div class="card">
        <h3>🔎 نتیجه: {label}</h3>
        <p>توضیحات و راهکارهای درمانی بسته به نوع بیماری نمایش داده می‌شود.</p>
        </div>
        """, unsafe_allow_html=True)

# 🌱 پایش نهال
elif menu == "🌱 پایش نهال":
    st.title("🌱 مدیریت و پایش نهال سیب")
    st.write("در این بخش می‌توانید روند رشد نهال خود را ثبت و پیگیری کنید.")

    if 'tree_data' not in st.session_state:
        st.session_state['tree_data'] = []

    with st.form("sapling_form"):
        date = st.date_input("📅 تاریخ", datetime.date.today())
        height = st.number_input("📏 ارتفاع نهال (سانتی‌متر)", min_value=0, max_value=500, value=30)
        watering = st.slider("💧 میزان آبیاری (لیتر)", 0.5, 20.0, 2.0)
        notes = st.text_area("📝 توضیحات")
        submitted = st.form_submit_button("ثبت اطلاعات")

    if submitted:
        st.session_state['tree_data'].append({'تاریخ': str(date), 'ارتفاع(cm)': float(height), 'آبیاری(لیتر)': float(watering), 'توضیحات': notes})
        st.success("✅ اطلاعات با موفقیت ثبت شد.")

    if st.session_state['tree_data']:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("روند ثبت‌ها")
        st.table(st.session_state['tree_data'])
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.info("هیچ داده‌ای ثبت نشده است.")

# 📊 گزارش‌ها
elif menu == "📊 گزارش‌ها":
    st.title("📊 گزارش‌ها و تحلیل‌ها")
    st.info("در این بخش نمودارها و تحلیل رشد نهال در آینده نمایش داده خواهند شد.")
    if st.button("ساخت گزارش خلاصه (Excel)"):
        import pandas as pd, io, base64
        df = pd.DataFrame(st.session_state.get('tree_data', []))
        if not df.empty:
            df.to_excel("sapling_report.xlsx", index=False)
            with open("sapling_report.xlsx", "rb") as f:
                data = f.read()
            b64 = base64.b64encode(data).decode()
            href = f'<a href="data:application/octet-stream;base64,{b64}" download="sapling_report.xlsx">⬇️ دانلود گزارش</a>'
            st.markdown(href, unsafe_allow_html=True)
        else:
            st.info("داده‌ای برای گزارش وجود ندارد.")

# ⚙️ تنظیمات
elif menu == "⚙️ تنظیمات":
    st.title("⚙️ تنظیمات")
    st.info("تنظیمات پایه اپ در اینجا قرار می‌گیرد.")
