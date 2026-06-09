import streamlit as st
import pandas as pd
import plotly.express as px
import os

# 1. Konfigurasi Tampilan Utama (Tanpa Sidebar)
st.set_page_config(page_title="Dashboard PBJ Poltekkes Bandung", layout="wide")

# 2. REPLIKA LOGO DAN JUDUL UTAMA (Persis format gambar 2 Anda)
# Menggunakan kolom tengah agar logo dan tulisan berada di posisi tengah halaman
col_logo_kiri, col_logo_tengah, col_logo_kanan = st.columns([2, 3, 2])

with col_logo_tengah:
    # Menampilkan Logo Poltekkes Bandung langsung dari internet
    st.image(
        "logo_poltekkes.png", 
        width=120
    )
    
    # Judul Kustom Menggunakan HTML agar teks rapi di tengah dan berwarna hitam tebal
    st.markdown(
        """
        <div style='text-align: center;'>
            <h2 style='color: black; font-weight: bold; margin-top: 10px; margin-bottom: 0px; font-family: sans-serif;'>
                Dashboard Realisasi Pengadaan
            </h2>
            <h4 style='color: #4a5568; margin-top: 5px; margin-bottom: 5px; font-family: sans-serif;'>
                Poltekkes Kemenkes Bandung
            </h4>
        </div>
        """, 
        unsafe_allow_html=True
    )

st.markdown("<br>", unsafe_allow_html=True) # Jarak pembatas

# 3. Membaca Data Excel (Langsung memproses data tanpa filter)
nama_file = "data_pengadaan.xlsx"

if not os.path.exists(nama_file):
    st.error(f"❌ File '{nama_file}' tidak ditemukan di folder Downloads! Silakan siapkan file Excel Anda.")
else:
    # Membaca data langsung dari Excel (Otomatis menampilkan semua isi data)
    df_f = pd.read_excel(nama_file)
    
    # 4. Menu Tab Navigasi Horizontal
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📊 Rekap", "🛒 E-Katalog 6.0", "⚡ Non Tender", "📝 Pencatatan", "🛠️ Swakelola", "⚖️ Tender"
    ])
    
    # Fungsi pembantu untuk membuat tabel kustom dengan Search & Show Entries
    def buat_tabel_kustom(data_tabel, nama_tab):
        if data_tabel.empty:
            st.info("ℹ️ Tidak ada data yang sesuai untuk kategori ini.")
            return

        st.markdown("<h3 style='color: black; font-weight: bold; margin-top: 20px; margin-bottom: 0px;'>Detail Semua Paket</h3>", unsafe_allow_html=True)
        
        col_show, col_spacer, col_search = st.columns([2, 4, 3])
        
        with col_show:
            jumlah_entri = st.selectbox(
                "Show entries:",
                options=[10, 25, 50, 100],
                index=0,
                key=f"show_{nama_tab}"
            )
        
        with col_search:
            kata_kunci = st.text_input(
                "Search:", 
                placeholder="Ketik kata kunci...",
                key=f"search_{nama_tab}"
            )
        
        if kata_kunci:
            mask = data_tabel.astype(str).apply(lambda x: x.str.contains(kata_kunci, case=False)).any(axis=1)
            data_tabel = data_tabel[mask]
        
        data_tampil = data_tabel.head(jumlah_entri)
        
        st.dataframe(data_tampil, use_container_width=True, hide_index=True)
        st.caption(f"Menampilkan {len(data_tampil)} dari {len(data_tabel)} total baris data.")

    # ==================== TAB 1: REKAP ====================
    with tab1:
        st.subheader("Ringkasan Data Seluruh Pengadaan")
        k1, k2 = st.columns(2)
        k1.metric("Total Pagu", f"Rp {df_f['Pagu'].sum():,.0f}")
        k2.metric("Total Kontrak", f"Rp {df_f['Nilai_Kontrak'].sum():,.0f}")
        
        st.subheader("Grafik Anggaran per Satker / Unit Kerja")
        df_grafik = df_f.groupby('Nama_Satker')['Nilai_Kontrak'].sum().reset_index()
        fig = px.bar(df_grafik, x='Nama_Satker', y='Nilai_Kontrak', labels={'Nilai_Kontrak':'Nilai Kontrak (Rp)'})
        st.plotly_chart(fig, use_container_width=True)
        
        buat_tabel_kustom(df_f, "rekap")

    # ==================== TAB-TAB LAINNYA ====================
    with tab2:
        df_katalog = df_f[df_f['Metode'].str.contains('E-Purchasing|Katalog', case=False, na=False)]
        buat_tabel_kustom(df_katalog, "katalog")
        
    with tab3:
        df_nontender = df_f[df_f['Metode'].str.contains('Langsung', case=False, na=False)]
        buat_tabel_kustom(df_nontender, "nontender")
        
    with tab4:
        df_catat = df_f[df_f['Metode'].str.contains('Pencatatan', case=False, na=False)]
        buat_tabel_kustom(df_catat, "pencatatan")
        
    with tab5:
        df_swakelola = df_f[df_f['Metode'].str.contains('Swakelola', case=False, na=False)]
        buat_tabel_kustom(df_swakelola, "swakelola")
        
    with tab6:
        df_tender = df_f[df_f['Metode'].str.contains('Tender|Seleksi', case=False, na=False)]
        buat_tabel_kustom(df_tender, "tender")
