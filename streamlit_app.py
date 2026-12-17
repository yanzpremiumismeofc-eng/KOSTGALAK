
import streamlit as st
import requests

st.set_page_config(
    page_title="KOST GALAK LIVE",
    page_icon="🏠",
    layout="wide"
)

st.title("🏠 KOST GALAK 3D LIVE")
st.caption("Dashboard kontrol dan monitoring TikTok LIVE")

backend = st.secrets.get("BACKEND_URL", "").rstrip("/")

if not backend:
    st.warning("Backend URL belum dikonfigurasi.")
    st.stop()

st.subheader("Status koneksi")

try:
    response = requests.get(
        f"{backend}/health",
        timeout=10
    )
    if response.ok:
        st.success("Backend terhubung")
    else:
        st.error("Backend mengalami masalah")
except requests.RequestException:
    st.error("Backend tidak dapat dihubungi")

st.divider()

st.subheader("Overlay OBS")

st.link_button(
    "BUKA OVERLAY KOST GALAK",
    backend
)

st.caption(
    "Gunakan URL backend tersebut sebagai Browser Source di OBS."
)

st.divider()
st.info(
    "Pastikan TikTok LIVE aktif dan backend relay berjalan "
    "sebelum memulai siaran."
)
