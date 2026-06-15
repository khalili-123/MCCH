import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from io import BytesIO

# تنظیمات صفحه
st.set_page_config(page_title="ارزیابی اعضای انجمن", layout="wide")

# --- بخش هدر: لوگو و عناوین (وسط‌چین شده) ---
st.markdown("<div style='text-align: center;'>", unsafe_allow_html=True)
try:
    st.image("لوگو با زیر نویس انجمن.jpg", width=180)
except:
    st.warning("فایل لوگو یافت نشد.")

st.markdown("<h1 style='text-align: center;'>سامانه ارزیابی عملکرد هیئت امنا</h1>", unsafe_allow_html=True)
st.markdown("<h3 style='text-align: center;'>انجمن خیریه حمایت از بیماران سرطانی مشهد</h3>", unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)

st.divider()

# شاخص‌ها به فارسی
indicators = {
    "Participation": "مشارکت (P)",
    "Resource": "تأمین منابع (R)",
    "Networking": "شبکه‌سازی (N)",
    "Strategy": "راهبردی (S)",
    "Governance": "حکمرانی (G)"
}

# بخش ورود داده‌ها در سایدبار
st.sidebar.header("📥 ورود اطلاعات اعضا")
num_members = st.sidebar.number_input("تعداد اعضا را وارد کنید", min_value=1, max_value=30, value=3)

data = []
for i in range(num_members):
    with st.sidebar.expander(f"👤 اطلاعات عضو شماره {i+1}"):
        name = st.text_input(f"نام عضو {i+1}", value=f"عضو {i+1}", key=f"member_name_{i}")
        p = st.slider(indicators["Participation"], 0, 20, 15, key=f"score_p_{i}")
        r = st.slider(indicators["Resource"], 0, 20, 15, key=f"score_r_{i}")
        n = st.slider(indicators["Networking"], 0, 20, 15, key=f"score_n_{i}")
        s = st.slider(indicators["Strategy"], 0, 20, 15, key=f"score_s_{i}")
        g = st.slider(indicators["Governance"], 0, 20, 15, key=f"score_g_{i}")
        
        total = p + r + n + s + g
        status = "بسیار فعال" if total >= 85 else "فعال" if total >= 70 else "متوسط" if total >= 50 else "غیرفعال"
        data.append([name, p, r, n, s, g, total, status])

# ساخت دیتافریم
df = pd.DataFrame(data, columns=["نام", "مشارکت", "منابع", "شبکه", "راهبرد", "نظارت", "امتیاز کل", "وضعیت"])

# مرتب‌سازی و اصلاح ایندکس برای شروع از ۱
df_sorted = df.sort_values(by="امتیاز کل", ascending=False).reset_index(drop=True)
df_sorted.index += 1 

# ۱. نمایش لیست رتبه‌بندی
st.subheader("🏆 رتبه‌بندی سطح پویایی اعضا (بیشترین به کمترین)")
st.table(df_sorted[["نام", "امتیاز کل", "وضعیت"]])

# ۲. نمودار ستونی با اعداد و رنگ‌های شاد
st.subheader("📊 مقایسه عملکرد کلی")
fig_bar = px.bar(df_sorted, x="نام", y="امتیاز کل", text="امتیاز کل",
             color="امتیاز کل", color_continuous_scale="Viridis",
             labels={"امتیاز کل": "امتیاز نهایی", "نام": "نام عضو"})
fig_bar.update_traces(textposition='outside', textfont_size=14)
fig_bar.update_layout(xaxis_title="نام اعضا", yaxis_title="امتیاز (از ۱۰۰)")
st.plotly_chart(fig_bar, use_container_width=True)

# ۳. نقشه حرارتی (Heatmap)
st.subheader("🌡️ نقشه حرارتی عملکرد (تحلیل تفکیکی شاخص‌ها)")
df_heat = df.set_index("نام")[["مشارکت", "منابع", "شبکه", "راهبرد", "نظارت"]]

fig_heat = px.imshow(df_heat,
                labels=dict(x="شاخص‌های ارزیابی", y="نام اعضا", color="امتیاز"),
                x=["مشارکت", "منابع", "شبکه", "راهبرد", "نظارت"],
                text_auto=True, 
                color_continuous_scale="RdYlGn")

fig_heat.update_layout(height=500)
st.plotly_chart(fig_heat, use_container_width=True)

# ۴. خروجی اکسل
st.divider()
def to_excel(df_to_save):
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df_to_save.to_excel(writer, index=False, sheet_name='Evaluation_Report')
    return output.getvalue()

st.download_button(
    label="📥 دانلود گزارش نهایی (Excel)",
    data=to_excel(df_sorted),
    file_name="PRNSG_Report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)

st.caption("سیستم ارزیابی پویای هیئت امنا - نسخه ۱.۳")

